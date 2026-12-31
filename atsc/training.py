"""Training loop shared by DQN and PPO.

Written against the multi-agent env API, so Phase 3 (parameter sharing) reuses it as is:
every signal's transitions go into the same agent, keyed by agent id.

Seeds: training episodes use seeds 0, 1, 2, ...; validation uses 900+; final evaluation 1000+.
"""
from __future__ import annotations

import csv
import time
from pathlib import Path

import numpy as np
import torch

from atsc.agents.common import set_seed
from atsc.config import Config, apply_overrides, save_config
from atsc.controllers.rl import RLController
from atsc.env.sumo_env import SumoEnv
from atsc.evaluation import run_episode, scenario_cfg


def make_agent(algo: str, obs_dim: int, n_actions: int, hp: dict, seed: int):
    if algo == "dqn":
        from atsc.agents.dqn import DQNAgent
        return DQNAgent(obs_dim, n_actions, hp, seed)
    if algo in ("ppo", "mappo"):
        from atsc.agents.ppo import PPOAgent
        return PPOAgent(obs_dim, n_actions, hp, seed)
    raise ValueError(algo)


def run_training_episode(env, agent, seed: int) -> tuple[dict, float, dict]:
    obs, info = env.reset(seed=seed)
    central = getattr(agent, "critic_dim", None) not in (None, getattr(agent, "obs_dim", None))
    pending = {}  # agent_id -> (obs, critic_obs, action) waiting for its outcome
    ep_return, logs = 0.0, {}
    while env.agents:
        cobs = {a: info[a]["critic_obs"] for a in obs} if central else None
        masks = {a: info[a]["action_mask"] for a in obs} if obs and "action_mask" in info[next(iter(obs))] else None
        kw = {}
        if central:
            kw["critic_obs"] = cobs
        if masks:
            kw["masks"] = masks
        actions = agent.act_batch(obs, **kw)
        for a, o in obs.items():
            pending[a] = (o, cobs[a] if central else None, actions[a], masks[a] if masks else None)
        obs, rew, term, trunc, info = env.step(actions)
        for a, o2 in obs.items():
            if a in pending:
                o, c, act, mk = pending.pop(a)
                extra = {"c": c, "c2": info[a]["critic_obs"]} if central else {}
                if mk is not None:
                    extra["mask"] = mk
                if "cost" in info[a]:
                    extra["cost"] = info[a]["cost"]
                out = agent.observe(o, act, rew[a], o2, done=term[a], agent_id=a, truncated=trunc[a], **extra)
                if out:
                    logs = out
                ep_return += rew[a]
                # an agent that is asked to act again gets a fresh pending entry next loop
    return next(iter(info.values()))["episode"], ep_return, logs


def validate(cfg: Config, agent, scenarios, seed: int) -> dict:
    ctrl = RLController(agent)
    res = {}
    for sc in scenarios:
        env = SumoEnv(scenario_cfg(cfg, sc))
        m, _ = run_episode(env, ctrl, seed)
        env.close()
        res[sc] = m
    return res


def train(cfg: Config, algo: str, out_dir: Path, log=None) -> Path:
    log = log or (lambda m: print(m, flush=True))
    t = cfg.train
    set_seed(int(t.seed))
    torch.set_num_threads(1)  # tiny networks: threading overhead costs more than it saves
    out_dir.mkdir(parents=True, exist_ok=True)
    save_config(cfg, out_dir / "config.yaml")

    scenarios = list(t.scenarios)
    train_cfg = apply_overrides(cfg.copy(), ["env.critic_obs=true"]) if algo == "mappo" else cfg
    if cfg.agents.get(algo, {}).get("lagrangian", False):
        train_cfg = apply_overrides(train_cfg.copy(), ["env.costs=true"])
    envs = {sc: SumoEnv(scenario_cfg(train_cfg, sc)) for sc in scenarios}
    probe = envs[scenarios[0]]
    a0 = probe.possible_agents[0]
    hp = dict(cfg.agents[algo])
    if algo == "mappo":
        hp["critic_dim"] = probe.critic_dim
    sig0 = probe.signals[a0] if probe.signals else None
    if sig0 is None:
        probe.reset(seed=0)
        sig0 = probe.signals[a0]
    if sig0.obs_mode == "phase":
        hp["phase_net"] = {"P": sig0.max_phases, "F": sig0.PHASE_FEATS, "G": 2}
    # Agents count transitions, and one decision of N signals = N transitions. Scale the schedules
    # that are meant per *decision* so they mean the same thing on 1 or 16 intersections.
    n = len(probe.possible_agents)
    if algo in ("ppo", "mappo"):
        hp["total_steps"] = int(t.episodes) * 720 * n  # ~720 decisions per 1 h episode, for lr annealing
    else:
        for k in ("eps_decay_steps", "learning_starts", "train_freq"):
            hp[k] = int(hp[k]) * n
    log(f"{algo} | {n} agent(s) sharing one network | obs {probe.obs_dims[a0]} | actions {probe.n_actions[a0]}")
    agent = make_agent(algo, probe.obs_dims[a0], probe.n_actions[a0], hp, int(t.seed))

    rng = np.random.default_rng(int(t.seed))
    fields = ["episode", "scenario", "return", "avg_wait", "p95_wait", "max_wait", "throughput",
              "teleports", "v_max_red", "spill_lanes", "interventions", "steps", "epsilon", "wall_s"]
    log_f = open(out_dir / "train_log.csv", "w", newline="")
    writer = csv.DictWriter(log_f, fieldnames=fields + ["loss", "q_mean", "pg_loss", "v_loss",
                                                        "entropy", "kl", "clipfrac", "lambda0", "lambda1", "cost0", "cost1"],
                            extrasaction="ignore")
    writer.writeheader()
    val_f = open(out_dir / "val_log.csv", "w", newline="")
    val_w = csv.writer(val_f)
    val_w.writerow(["episode", "score"] + [f"{sc}_avg_wait" for sc in scenarios] +
                   [f"{sc}_p95_wait" for sc in scenarios])

    tb = None
    if t.get("tensorboard", False):
        try:
            from torch.utils.tensorboard import SummaryWriter
            tb = SummaryWriter(str(out_dir / "tb"))
        except ImportError:
            log("tensorboard not installed - skipping (pip install tensorboard)")

    best, t_start = float("inf"), time.time()
    for ep in range(int(t.episodes)):
        sc = scenarios[int(rng.integers(len(scenarios)))]
        t0 = time.time()
        m, ret, logs = run_training_episode(envs[sc], agent, seed=ep)
        row = {"episode": ep, "scenario": sc, "return": round(ret, 3), "steps": agent.steps,
               "epsilon": round(getattr(agent, "epsilon", 0.0), 3), "wall_s": round(time.time() - t0, 2),
               **{k: round(m[k], 2) for k in ("avg_wait", "p95_wait", "max_wait", "throughput", "teleports",
                                              "v_max_red", "spill_lanes", "interventions") if k in m},
               **{k: round(v, 4) for k, v in logs.items()}}
        writer.writerow(row)
        log_f.flush()
        if tb:
            tb.add_scalar(f"train/avg_wait_{sc}", m["avg_wait"], ep)
            tb.add_scalar("train/return", ret, ep)
            for k, v in logs.items():
                tb.add_scalar(f"loss/{k}", v, ep)

        if (ep + 1) % int(t.val_every) == 0 or ep + 1 == int(t.episodes):
            val = validate(cfg, agent, scenarios, seed=int(t.val_seed))
            # score = mean over scenarios of avg_wait relative to the scenario's own scale
            score = float(np.mean([val[s]["avg_wait"] for s in scenarios]))
            val_w.writerow([ep + 1, round(score, 2)] + [round(val[s]["avg_wait"], 2) for s in scenarios] +
                           [round(val[s]["p95_wait"], 2) for s in scenarios])
            val_f.flush()
            tag = ""
            if score < best:
                best, tag = score, "  <- best"
                agent.save(out_dir / "best.pt")
            if tb:
                for s in scenarios:
                    tb.add_scalar(f"val/avg_wait_{s}", val[s]["avg_wait"], ep)
            log(f"ep {ep + 1:4d} | {time.time() - t_start:6.0f}s | val avg_wait " +
                " ".join(f"{s}={val[s]['avg_wait']:.1f}" for s in scenarios) + tag)
    agent.save(out_dir / "last.pt")
    for e in envs.values():
        e.close()
    log_f.close()
    val_f.close()
    if tb:
        tb.close()
    return out_dir / "best.pt"
