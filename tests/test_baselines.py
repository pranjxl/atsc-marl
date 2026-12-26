"""Phase 1 tests: every controller runs, phases are conflict-free, the harness aggregates."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from atsc.config import apply_overrides, load_config  # noqa: E402
from atsc.controllers.baselines import CONTROLLERS, make_controller  # noqa: E402
from atsc.env.sumo_env import SumoEnv  # noqa: E402
from atsc.evaluation import run_episode, summarize  # noqa: E402
from atsc.networks.build import build_routes, build_single_intersection  # noqa: E402


@pytest.fixture(scope="module")
def cfg(tmp_path_factory):
    out = tmp_path_factory.mktemp("net")
    c = load_config(ROOT / "configs/single_intersection.yaml")
    build_single_intersection(out, c.network)
    rush = c.demand.scenarios.rush
    rou = build_routes(out, {"arm_vph": rush.arm_vph, "turn_probs": c.demand.turn_probs,
                             "profile": [[0, 600, 1.6]]}, "test")
    return apply_overrides(c, [f"env.net_file={out / 'single.net.xml'}",
                               f"env.route_file={rou}", "env.episode_seconds=600"])


def test_four_conflict_free_phases(cfg):
    env = SumoEnv(cfg)
    env.reset(seed=0)
    sig = env.signals["C"]
    assert sig.n_actions == 4
    assert all("g" not in s for s in sig.green_states)  # no permissive movements
    assert all(len(k) == 2 for k in sig.key_lanes)       # each phase serves 2 opposing key lanes
    env.close()


@pytest.mark.parametrize("name", CONTROLLERS)
def test_controller_runs(cfg, name):
    env = SumoEnv(cfg)
    m, ts = run_episode(env, make_controller(name, cfg, scenario="rush", seed=0), seed=3)
    env.close()
    assert m["throughput"] > 0 and len(ts) == 600


def test_max_pressure_no_box_deadlock(cfg):
    """Regression: with permissive lefts, max-pressure locked the junction under heavy demand."""
    env = SumoEnv(cfg)
    m, _ = run_episode(env, make_controller("max_pressure", cfg, scenario="rush"), seed=1004)
    env.close()
    assert m["teleports"] == 0


def test_webster_plan(cfg):
    env = SumoEnv(cfg)
    env.reset(seed=0)
    w = make_controller("webster", cfg, scenario="rush")
    w.reset(env)
    g = w.plan["C"]
    assert len(g) == 4 and min(g) >= cfg.signal.min_green
    assert g[0] > g[2]  # the major N-S through phase gets the longest green
    env.close()


def test_summarize():
    rows = [{"scenario": "s", "controller": "a", **{m: v for m in
             ["avg_wait", "p95_wait", "max_wait", "avg_travel_time", "avg_queue",
              "throughput", "teleports", "backlog"]}} for v in (1.0, 3.0)]
    s = summarize(rows)[0]
    assert s["avg_wait"] == 2.0 and s["episodes"] == 2
