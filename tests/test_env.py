"""Smoke tests. Run:  python -m pytest -q"""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from atsc.config import apply_overrides, load_config  # noqa: E402
from atsc.env.sumo_env import SumoEnv  # noqa: E402
from atsc.networks.build import build_routes, build_single_intersection  # noqa: E402


@pytest.fixture(scope="module")
def cfg(tmp_path_factory):
    out = tmp_path_factory.mktemp("net")
    c = load_config(ROOT / "configs/single_intersection.yaml")
    build_single_intersection(out, c.network)
    rou = build_routes(out, {"arm_vph": c.demand.arm_vph, "turn_probs": c.demand.turn_probs,
                             "profile": [[0, 300, 1.0]]}, "test")
    return apply_overrides(c, [f"env.net_file={out / 'single.net.xml'}",
                               f"env.route_file={rou}", "env.episode_seconds=300"])


def test_overrides():
    c = load_config(ROOT / "configs/single_intersection.yaml", ["signal.min_green=12", "env.gui=true"])
    assert c.signal.min_green == 12 and c.env.gui is True


def test_spaces(cfg):
    env = SumoEnv(cfg)
    assert env.possible_agents == ["C"]
    assert env.n_actions["C"] >= 2
    obs, _ = env.reset(seed=0)
    assert obs["C"].shape == (env.obs_dims["C"],)
    assert np.all(obs["C"] >= 0) and np.all(obs["C"] <= 1)
    env.close()


def test_episode_runs_and_respects_min_green(cfg):
    env = SumoEnv(cfg)
    obs, _ = env.reset(seed=1)
    sig = env.signals["C"]
    rng = np.random.default_rng(0)
    switches, last_green, last_switch_t = 0, sig.green_idx, 0.0
    while env.agents:
        obs, rew, term, trunc, info = env.step({a: int(rng.integers(env.n_actions[a])) for a in obs})
        if sig.green_idx != last_green:
            t = env.sim_time
            # green duration between switches >= min_green (+ yellow before it)
            if switches > 0:
                assert t - last_switch_t >= cfg.signal.min_green + cfg.signal.yellow_time
            switches += 1
            last_green, last_switch_t = sig.green_idx, t
    m = info["C"]["episode"]
    assert m["throughput"] > 0 and switches > 0
    env.close()


def test_same_seed_same_result(cfg):
    def run():
        env = SumoEnv(cfg)
        obs, _ = env.reset(seed=5)
        while env.agents:
            obs, _, _, _, info = env.step({a: 0 for a in obs})
        env.close()
        return info["C"]["episode"]
    assert run() == run()
