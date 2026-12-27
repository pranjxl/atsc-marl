"""Phase 3 tests: grid generator, config inheritance, multi-agent env, shared-policy training."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from atsc.agents.ppo import PPOAgent  # noqa: E402
from atsc.config import apply_overrides, load_config  # noqa: E402
from atsc.controllers.baselines import make_controller  # noqa: E402
from atsc.env.sumo_env import SumoEnv  # noqa: E402
from atsc.evaluation import run_episode  # noqa: E402
from atsc.networks.grid import build_grid, build_grid_routes, grid_layout  # noqa: E402
from atsc.training import run_training_episode  # noqa: E402


def test_config_inheritance():
    c = load_config(ROOT / "configs/grid2x2.yaml")
    assert c.network.type == "grid" and c.network.rows == 2
    assert c.signal.min_green == 10                 # inherited from single_intersection.yaml
    assert c.agents.ppo.rollout_steps == 8192       # overridden
    assert c.agents.ppo.lr == 0.0003                # sibling key kept by the deep merge


def test_grid_layout_counts():
    nodes, edges = grid_layout(3, 4, 250, 250)
    assert sum(n.startswith("J") for n in nodes) == 12
    # each junction has 4 neighbours -> 4 in + 4 out; total directed edges = 2 * undirected
    assert len(edges) == 2 * (3 * (4 + 1) + 4 * (3 + 1))


@pytest.fixture(scope="module")
def cfg(tmp_path_factory):
    out = tmp_path_factory.mktemp("grid")
    c = load_config(ROOT / "configs/grid2x2.yaml")
    build_grid(out, c.network)
    rou = build_grid_routes(out, c.network, {"ns_vph": 450, "ew_vph": 300, "profile": [[0, 300, 1.0]]}, "t")
    return apply_overrides(c, [f"env.net_file={out / 'grid.net.xml'}", f"env.route_file={rou}",
                               "env.episode_seconds=300"])


def test_all_signals_identical_interface(cfg):
    env = SumoEnv(cfg)
    obs, _ = env.reset(seed=0)
    assert sorted(env.possible_agents) == ["J0_0", "J0_1", "J1_0", "J1_1"]
    assert set(env.obs_dims.values()) == {30} and set(env.n_actions.values()) == {4}
    for s in env.signals.values():
        assert all("g" not in st for st in s.green_states)
        assert all(len(k) == 2 for k in s.key_lanes)
    assert set(obs) == set(env.possible_agents)
    env.close()


@pytest.mark.parametrize("name", ["fixed_time", "actuated", "max_pressure"])
def test_baselines_on_grid(cfg, name):
    env = SumoEnv(cfg)
    m, _ = run_episode(env, make_controller(name, cfg), seed=1)
    env.close()
    assert m["throughput"] > 0 and m["teleports"] == 0


def test_shared_ppo_collects_every_agent(cfg):
    env = SumoEnv(cfg)
    agent = PPOAgent(30, 4, dict(rollout_steps=10_000), seed=0)
    run_training_episode(env, agent, seed=0)
    env.close()
    assert set(agent.streams) == set(env.possible_agents)        # one GAE stream per signal
    lens = [len(v) for v in agent.streams.values()]
    assert min(lens) > 20 and agent.n_buffered == sum(lens)


def test_batched_act_matches_single(cfg):
    agent = PPOAgent(30, 4, seed=0)
    obs = {f"a{i}": np.random.default_rng(i).random(30).astype(np.float32) for i in range(5)}
    batch = agent.act_batch(obs, greedy=True)
    assert batch == {a: agent.act(o, greedy=True) for a, o in obs.items()}
