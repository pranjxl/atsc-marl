"""Phase 4 tests: neighbour topology, centralised-critic input, cooperative reward, MAPPO round trip."""
import sys
from pathlib import Path

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from atsc.agents.common import load_agent  # noqa: E402
from atsc.agents.ppo import PPOAgent  # noqa: E402
from atsc.config import apply_overrides, load_config  # noqa: E402
from atsc.controllers.baselines import make_controller  # noqa: E402
from atsc.env.sumo_env import SumoEnv  # noqa: E402
from atsc.evaluation import paired_comparison, run_episode  # noqa: E402
from atsc.networks.grid import build_grid, build_grid_routes  # noqa: E402
from atsc.training import run_training_episode  # noqa: E402

torch.set_num_threads(1)


@pytest.fixture(scope="module")
def cfg(tmp_path_factory):
    out = tmp_path_factory.mktemp("grid")
    c = load_config(ROOT / "configs/grid2x2.yaml")
    build_grid(out, c.network)
    rou = build_grid_routes(out, c.network, {"ns_vph": 450, "ew_vph": 300, "profile": [[0, 300, 1.0]]}, "t")
    return apply_overrides(c, [f"env.net_file={out / 'grid.net.xml'}", f"env.route_file={rou}",
                               "env.episode_seconds=300", "env.critic_obs=true"])


def test_neighbour_topology(cfg):
    env = SumoEnv(cfg)
    env.reset(seed=0)
    nb = env.neighbours
    # rows run south -> north, so J1_0 is north of J0_0
    assert nb["J0_0"] == {"N": "J1_0", "E": "J0_1", "S": None, "W": None}
    assert nb["J1_1"] == {"N": None, "E": None, "S": "J0_1", "W": "J1_0"}
    env.close()


def test_critic_obs_layout(cfg):
    env = SumoEnv(cfg)
    obs, info = env.reset(seed=0)
    c = info["J0_0"]["critic_obs"]
    d = env.obs_dims["J0_0"]
    assert c.shape == (env.critic_dim,) == (5 * d + 4,)
    assert np.allclose(c[:d], obs["J0_0"])                       # own obs first
    assert list(c[-4:]) == [1.0, 1.0, 0.0, 0.0]                  # N, E present; S, W absent
    assert np.allclose(c[3 * d:5 * d], 0)                        # absent slots zero-filled
    env.close()


def test_cooperative_reward_changes_reward(cfg):
    def rewards(w):
        c = apply_overrides(cfg.copy(), [f"signal.neighbor_reward_weight={w}"])
        env = SumoEnv(c)
        obs, _ = env.reset(seed=2)
        total = {}
        while env.agents:
            obs, r, *_ = env.step({a: 0 for a in obs})
            for a, x in r.items():
                total[a] = total.get(a, 0.0) + x
        env.close()
        return total
    r0, r1 = rewards(0.0), rewards(0.5)
    assert any(abs(r0[a] - r1[a]) > 1e-6 for a in r0)


def test_mappo_train_save_load(cfg, tmp_path):
    env = SumoEnv(cfg)
    agent = PPOAgent(30, 4, dict(critic_dim=env.critic_dim, rollout_steps=128, minibatch=32), seed=0)
    assert agent.algo == "mappo" and agent.critic[0].in_features == env.critic_dim
    m, _, logs = run_training_episode(env, agent, seed=0)
    assert m["throughput"] > 0 and "v_loss" in logs        # at least one update ran with critic inputs
    path = tmp_path / "m.pt"
    agent.save(path)
    restored = load_agent(path)
    assert restored.algo == "mappo" and restored.critic_dim == env.critic_dim
    m2, _ = run_episode(env, make_controller(f"mappo={path}", cfg), seed=1)   # actor-only at test time
    assert m2["throughput"] > 0
    env.close()


def test_paired_reference():
    rows = [{"scenario": "s", "controller": c, "seed": k, "avg_wait": v + k, "p95_wait": v}
            for c, v in (("a", 10.0), ("b", 8.0)) for k in range(5)]
    txt = paired_comparison(rows, reference="a")
    assert "reference `a`" in txt and "| b | -2.0" in txt and "better" in txt
