"""PPO (clipped surrogate) with GAE, written from scratch.

    ratio      = pi_new(a|s) / pi_old(a|s)
    L_clip     = E[ min(ratio * A, clip(ratio, 1-eps, 1+eps) * A) ]
    loss       = -L_clip + c_v * (V(s) - R)^2 - c_e * entropy
    A (GAE)    = sum_k (gamma*lambda)^k * delta_{t+k},  delta_t = r_t + gamma V(s_{t+1}) - V(s_t)

Rollouts are collected across episode boundaries. Episode ends are time limits, so at a
truncation we bootstrap: r_T <- r_T + gamma * V(s_final), then treat it as a boundary for GAE.
Rewards are scaled by a running std of discounted returns (no mean shift), which keeps the value
targets O(1) whatever reward function is used - important for the reward ablation.

The rollout buffer stores transitions from any number of agents (parameter sharing in Phase 3):
each agent's stream keeps its own GAE chain.
"""
from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn

from atsc.agents.common import RunningMeanStd, mlp, save_agent

DEFAULTS = dict(
    lr=3e-4, gamma=0.99, gae_lambda=0.95, clip=0.2, epochs=10, minibatch=256,
    rollout_steps=2048, ent_coef=0.01, vf_coef=0.5, grad_clip=0.5,
    hidden=[128, 128], scale_rewards=True, lr_anneal=True, total_steps=150_000,
    critic_dim=None,   # None -> critic sees the actor's obs (PPO / IPPO); int -> separate input (MAPPO)
)


class PPOAgent:
    """PPO / IPPO, and MAPPO when hparams["critic_dim"] is set.

    MAPPO = centralised training, decentralised execution: the actor (used at test time) sees only
    its own junction; the critic (used only to compute advantages in training) also sees the
    neighbours. A better value estimate means lower-variance advantages in a world where the
    neighbours keep changing - the non-stationarity seen in Phase 3.
    """

    algo = "ppo"

    def __init__(self, obs_dim: int, n_actions: int, hparams: dict | None = None, seed: int = 0):
        self.hp = {**DEFAULTS, **(hparams or {})}
        h = self.hp
        self.obs_dim, self.n_actions = obs_dim, n_actions
        self.critic_dim = int(h["critic_dim"] or obs_dim)
        if h["critic_dim"]:
            self.algo = "mappo"
        self.actor = mlp(obs_dim, n_actions, h["hidden"], act=nn.Tanh, out_gain=0.01)
        self.critic = mlp(self.critic_dim, 1, h["hidden"], act=nn.Tanh, out_gain=1.0)
        self.opt = torch.optim.Adam(list(self.actor.parameters()) + list(self.critic.parameters()),
                                    lr=h["lr"], eps=1e-5)
        self.rng = np.random.default_rng(seed)
        torch.manual_seed(seed)
        self.ret_rms = RunningMeanStd()
        self._disc_ret: dict = {}          # per-agent running discounted return, for reward scaling
        self.streams: dict = {}            # agent_id -> list of transitions
        self.n_buffered = 0
        self.steps = 0
        self._last = {}                    # agent_id -> (logp, value) of its pending action

    # ------------------------------------------------------------------ acting
    def _dist(self, obs_t):
        return torch.distributions.Categorical(logits=self.actor(obs_t))

    def act(self, obs: np.ndarray, greedy: bool = False, agent_id="C") -> int:
        with torch.no_grad():
            o = torch.as_tensor(obs).unsqueeze(0)
            dist = self._dist(o)
            if greedy:
                return int(dist.probs.argmax(1).item())
            a = dist.sample()
            self._last[agent_id] = (float(dist.log_prob(a).item()), float(self.critic(o).item()))
            return int(a.item())

    def act_batch(self, obs: dict, greedy: bool = False, critic_obs: dict | None = None) -> dict:
        """One forward pass for every agent that must act (parameter sharing)."""
        ids = list(obs)
        with torch.no_grad():
            o = torch.as_tensor(np.stack([obs[a] for a in ids]))
            dist = self._dist(o)
            if greedy:
                return {a: int(x) for a, x in zip(ids, dist.probs.argmax(1).tolist())}
            acts = dist.sample()
            logp = dist.log_prob(acts).tolist()
            c = o if critic_obs is None else torch.as_tensor(np.stack([critic_obs[a] for a in ids]))
            vals = self.critic(c).squeeze(1).tolist()
        for a, lp, v in zip(ids, logp, vals):
            self._last[a] = (lp, v)
        return {a: int(x) for a, x in zip(ids, acts.tolist())}

    # ---------------------------------------------------------------- learning
    def observe(self, o, a, r, o2, done: bool = False, agent_id="C", truncated: bool = False,
                c=None, c2=None) -> dict:
        """c / c2: critic inputs for o / o2 (MAPPO). Default: the observations themselves."""
        c = o if c is None else c
        c2 = o2 if c2 is None else c2
        h = self.hp
        if h["scale_rewards"]:
            g = self._disc_ret.get(agent_id, 0.0) * h["gamma"] + r
            self._disc_ret[agent_id] = 0.0 if (done or truncated) else g
            self.ret_rms.update(np.array([g]))
            r = r / self.ret_rms.std
        logp, v = self._last.pop(agent_id)
        if truncated:  # time limit: bootstrap from the final state's value
            with torch.no_grad():
                r += h["gamma"] * float(self.critic(torch.as_tensor(c2).unsqueeze(0)).item())
        self.streams.setdefault(agent_id, []).append(
            (o, a, logp, v, r, float(done or truncated), c, c2))
        self.n_buffered += 1
        self.steps += 1
        if self.n_buffered >= h["rollout_steps"]:
            return self.update()
        return {}

    def end_episode(self, last_obs: dict) -> dict:
        return {}

    def _build_batch(self):
        h = self.hp
        O, A, LP, ADV, RET, CO = [], [], [], [], [], []
        for stream in self.streams.values():
            if not stream:
                continue
            o, a, lp, v, r, d, c, c2 = map(np.array, zip(*stream))
            with torch.no_grad():
                v_last = float(self.critic(torch.as_tensor(c2[-1:], dtype=torch.float32)).item())
            adv = np.zeros(len(r), np.float32)
            gae, next_v = 0.0, v_last
            for t in reversed(range(len(r))):
                nonterm = 1.0 - d[t]
                delta = r[t] + h["gamma"] * next_v * nonterm - v[t]
                gae = delta + h["gamma"] * h["gae_lambda"] * nonterm * gae
                adv[t] = gae
                next_v = v[t]
            O.append(o); A.append(a); LP.append(lp); ADV.append(adv); RET.append(adv + v); CO.append(c)
        cat = lambda xs, dt: torch.as_tensor(np.concatenate(xs), dtype=dt)  # noqa: E731
        return (cat(O, torch.float32), cat(A, torch.int64), cat(LP, torch.float32),
                cat(ADV, torch.float32), cat(RET, torch.float32), cat(CO, torch.float32))

    def update(self) -> dict:
        h = self.hp
        obs, act, old_logp, adv, ret, cobs = self._build_batch()
        self.streams = {k: [] for k in self.streams}
        self.n_buffered = 0
        if h["lr_anneal"]:
            frac = max(1.0 - self.steps / h["total_steps"], 0.05)
            for g in self.opt.param_groups:
                g["lr"] = h["lr"] * frac

        n, stats = len(obs), {"pg_loss": [], "v_loss": [], "entropy": [], "kl": [], "clipfrac": []}
        for _ in range(h["epochs"]):
            perm = torch.as_tensor(self.rng.permutation(n))
            for s in range(0, n, h["minibatch"]):
                idx = perm[s:s + h["minibatch"]]
                b_adv = adv[idx]
                b_adv = (b_adv - b_adv.mean()) / (b_adv.std() + 1e-8)
                dist = self._dist(obs[idx])
                logp = dist.log_prob(act[idx])
                ratio = torch.exp(logp - old_logp[idx])
                pg = -torch.min(ratio * b_adv, torch.clamp(ratio, 1 - h["clip"], 1 + h["clip"]) * b_adv).mean()
                v_loss = ((self.critic(cobs[idx]).squeeze(1) - ret[idx]) ** 2).mean()
                ent = dist.entropy().mean()
                loss = pg + h["vf_coef"] * v_loss - h["ent_coef"] * ent
                self.opt.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(list(self.actor.parameters()) + list(self.critic.parameters()),
                                         h["grad_clip"])
                self.opt.step()
                with torch.no_grad():
                    stats["pg_loss"].append(pg.item())
                    stats["v_loss"].append(v_loss.item())
                    stats["entropy"].append(ent.item())
                    stats["kl"].append((old_logp[idx] - logp).mean().item())
                    stats["clipfrac"].append(((ratio - 1).abs() > h["clip"]).float().mean().item())
        return {k: float(np.mean(v)) for k, v in stats.items()}

    # ------------------------------------------------------------- persistence
    def state(self) -> dict:
        return {"actor": self.actor.state_dict(), "critic": self.critic.state_dict()}

    def load_state(self, state: dict) -> None:
        self.actor.load_state_dict(state["actor"])
        self.critic.load_state_dict(state["critic"])

    def save(self, path) -> None:
        save_agent(path, self.algo, self.obs_dim, self.n_actions, self.hp, self.state())
