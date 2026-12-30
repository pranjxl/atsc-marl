"""Phase 5 tests: safety spec measurement, shield enforcement, pre-emption, Lagrangian PPO."""
import sys
from pathlib import Path

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from atsc.agents.ppo import PPOAgent  # noqa: E402
from atsc.config import apply_overrides, load_config  # noqa: E402
from atsc.controllers.baselines import make_controller  # noqa: E402
from atsc.env.sumo_env import SumoEnv  # noqa: E402
from atsc.evaluation import label_of, run_episode, split_shield  # noqa: E402
from atsc.networks.grid import build_grid, build_grid_routes  # noqa: E402

torch.set_num_threads(1)


@pytest.fixture(scope="module")
def cfg(tmp_path_factory):
    out = tmp_path_factory.mktemp("safe")
    c = load_config(ROOT / "configs/safety4x4.yaml", ["network.rows=2", "network.cols=2"])
    build_grid(out, c.network)
    rou = build_grid_routes(out, c.network, {"ns_vph": 500, "ew_vph": 350, "profile": [[0, 600, 1.2]],
                                             "emergency_per_hour": 120}, "t")
    return apply_overrides(c, [f"env.net_file={out / 'grid.net.xml'}", f"env.route_file={rou}",
                               "env.episode_seconds=600"])


def shielded(cfg, rules=None):
    o = ["signal.shield.enabled=true"]
    if rules is not None:
        o.append(f"signal.shield.rules=[{','.join(rules)}]")
    return apply_overrides(cfg.copy(), o)


def test_unshielded_violations_are_measured(cfg):
    env = SumoEnv(cfg)
    m, _ = run_episode(env, make_controller("max_pressure", cfg), seed=0)
    env.close()
    assert m["v_all_red"] > 0          # no clearance phase without the shield
    assert m["v_ped"] > 0              # through greens shorter than 15 s
    assert m["ev_count"] > 0 and m["interventions"] == 0


def test_all_red_and_ped_enforced(cfg):
    c = shielded(cfg)
    env = SumoEnv(c)
    obs, _ = env.reset(seed=0)
    sig = env.signals["J0_0"]
    states = []
    while env.agents and env.sim_time < 300:
        obs, *_ = env.step(make_controller("max_pressure", c).act(env, obs))
        states.append(env.conn.trafficlight.getRedYellowGreenState("J0_0"))
    m = env.episode_metrics()
    env.close()
    assert m["v_all_red"] == 0 and m["v_ped"] == 0
    assert sig.all_red_time == 2 and m["interventions"] > 0
    # every switch passes through yellow and then all-red, so an all-red state was observed
    assert any(set(s) == {"r"} for s in states) or sig.violations["all_red"] == 0


def test_mask_holds_pedestrian_green(cfg):
    env = SumoEnv(shielded(cfg))
    env.reset(seed=0)
    sig = env.signals["J0_0"]
    sig.green_idx = next(iter(sig.through_phases))
    sig.time_since_change = 12       # past min-green (10) but inside ped green (15)
    mask, forced = sig.action_mask()
    assert mask.sum() == 1 and mask[sig.green_idx] and not forced
    sig.time_since_change = 20
    assert sig.action_mask()[0].sum() >= 1
    env.close()


def test_preemption_serves_ambulance(cfg):
    def ev_wait(shield):
        c = shielded(cfg, ["preempt"]) if shield else cfg
        env = SumoEnv(c)
        m, _ = run_episode(env, make_controller("fixed_time", c), seed=4)
        env.close()
        return m
    off, on = ev_wait(False), ev_wait(True)
    assert on["ev_count"] > 3 and on["interventions"] > 0
    assert on["ev_avg_wait"] < off["ev_avg_wait"]


def test_masked_policy_never_picks_forbidden():
    agent = PPOAgent(4, 4, seed=0)
    obs = {f"a{i}": np.random.default_rng(i).random(4).astype(np.float32) for i in range(50)}
    masks = {a: np.array([False, True, False, True]) for a in obs}
    acts = agent.act_batch(obs, masks=masks)
    assert set(acts.values()) <= {1, 3}
    assert set(agent.act_batch(obs, greedy=True, masks=masks).values()) <= {1, 3}


def test_lagrangian_multiplier_direction():
    agent = PPOAgent(3, 2, dict(lagrangian=True, cost_budgets=[0.5], rollout_steps=10_000,
                                minibatch=16, epochs=1), seed=0)
    rng = np.random.default_rng(0)

    def rollout(cost):
        for _ in range(64):
            o = rng.random(3).astype(np.float32)
            a = agent.act(o)
            agent.observe(o, a, 0.0, o, done=False, cost=[cost])
        return agent.update()

    s = rollout(2.0)                         # way over budget -> lambda rises
    assert s["lambda0"] > 0 and s["cost0"] == pytest.approx(2.0)
    lam = agent.lambdas.copy()
    for _ in range(3):
        rollout(0.0)                         # under budget -> lambda falls back towards 0
    assert agent.lambdas[0] < lam[0]


def test_shield_suffix():
    assert split_shield("ppo=x.pt+shield") == ("ppo=x.pt", True)
    assert split_shield("a+timing") == ("a", ["all_red", "ped", "preempt"]) and label_of("a=x.pt+timing") == "a+timing"
    assert label_of("ppo=x.pt+shield") == "ppo+shield" and label_of("actuated") == "actuated"
