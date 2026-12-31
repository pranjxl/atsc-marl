"""Phase 6 tests: junction-agnostic observation + network, sensor faults, real-network plumbing."""
import sys
from pathlib import Path

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from atsc.agents.common import load_agent  # noqa: E402
from atsc.agents.phase_net import PhaseActor, PhaseCritic  # noqa: E402
from atsc.agents.ppo import PPOAgent  # noqa: E402
from atsc.config import _deep_merge, apply_overrides, load_config  # noqa: E402
from atsc.controllers.baselines import make_controller  # noqa: E402
from atsc.env.sumo_env import SumoEnv  # noqa: E402
from atsc.evaluation import run_episode, scenario_cfg  # noqa: E402
from atsc.networks.build import build_routes, build_single_intersection  # noqa: E402
from atsc.networks.grid import build_grid, build_grid_routes  # noqa: E402
from atsc.networks.osm import _merge_routes  # noqa: E402
from atsc.training import run_training_episode  # noqa: E402

torch.set_num_threads(1)
PHASE = ["signal.obs_mode=phase", "signal.max_phases=8"]


@pytest.fixture(scope="module")
def nets(tmp_path_factory):
    out = tmp_path_factory.mktemp("p6")
    s = load_config(ROOT / "configs/single_intersection.yaml")
    build_single_intersection(out / "s", s.network)
    rs = build_routes(out / "s", {"arm_vph": s.demand.arm_vph, "turn_probs": s.demand.turn_probs,
                                  "profile": [[0, 300, 1.0]]}, "t")
    single = apply_overrides(s, [f"env.net_file={out / 's' / 'single.net.xml'}", f"env.route_file={rs}",
                                 "env.episode_seconds=300", *PHASE])
    g = load_config(ROOT / "configs/grid2x2.yaml")
    build_grid(out / "g", g.network)
    rg = build_grid_routes(out / "g", g.network, {"ns_vph": 450, "ew_vph": 300, "profile": [[0, 300, 1.0]]}, "t")
    grid = apply_overrides(g, [f"env.net_file={out / 'g' / 'grid.net.xml'}", f"env.route_file={rg}",
                               "env.episode_seconds=300", *PHASE])
    return single, grid


def test_phase_obs_same_size_everywhere(nets):
    dims = set()
    for cfg in nets:
        env = SumoEnv(cfg)
        obs, info = env.reset(seed=0)
        dims |= set(env.obs_dims.values())
        for a, o in obs.items():
            assert o.shape == (8 * 7 + 2,)
            m = info[a]["action_mask"]
            assert m.shape == (8,) and m[:env.signals[a].n_actions].all() and not m[env.signals[a].n_actions:].any()
        env.close()
    assert dims == {58}


def test_phase_actor_is_permutation_equivariant():
    P, F, G = 8, 7, 2
    actor, critic = PhaseActor(P, F, G), PhaseCritic(P, F, G)
    x = torch.rand(1, P * F + G)
    x[0, 0:P * F:F] = 1.0                                 # all phases valid
    perm = torch.randperm(P)
    xp = x.clone()
    xp[0, :P * F] = x[0, :P * F].reshape(P, F)[perm].reshape(-1)
    assert torch.allclose(actor(xp)[0], actor(x)[0][perm], atol=1e-6)    # scores follow the phases
    assert torch.allclose(critic(xp), critic(x), atol=1e-6)              # value doesn't care about order


def test_one_policy_runs_on_different_junctions(nets, tmp_path):
    single, grid = nets
    agent = PPOAgent(58, 8, dict(phase_net={"P": 8, "F": 7, "G": 2}, hidden=[32, 32], rollout_steps=64,
                                 minibatch=32), seed=0)
    env = SumoEnv(grid)
    _, _, logs = run_training_episode(env, agent, seed=0)
    env.close()
    assert logs
    path = tmp_path / "p.pt"
    agent.save(path)
    assert load_agent(path).hp["phase_net"]["P"] == 8
    env = SumoEnv(single)                                # never seen in training: 1 junction, 4 phases
    m, _ = run_episode(env, make_controller(f"p={path}", single), seed=1)
    env.close()
    assert m["throughput"] > 0


def test_dead_detectors_read_zero(nets):
    _, grid = nets
    env = SumoEnv(apply_overrides(grid.copy(), ["signal.sensors.fail=1.0"]))
    obs, _ = env.reset(seed=0)
    for _ in range(30):
        obs, *_ = env.step({a: 0 for a in obs})
    for s in env.signals.values():
        assert s.dead_lanes == set(s.lanes)
        assert all(s.halting(l) == 0 for l in s.lanes)
        assert s.total_queue() >= 0          # ground truth still available to metrics
    env.close()


def test_sensor_noise_is_seeded(nets):
    _, grid = nets
    c = apply_overrides(grid.copy(), ["signal.sensors.noise=0.3"])

    def run():
        env = SumoEnv(c)
        m, _ = run_episode(env, make_controller("max_pressure", c), seed=3)
        env.close()
        return m["avg_wait"]
    assert run() == run()


def test_config_replace_and_scale():
    merged = _deep_merge({"a": {"x": 1, "y": 2}}, {"a": {"_replace": True, "z": 3}})
    assert merged == {"a": {"z": 3}}
    c = load_config(ROOT / "configs/real_cologne8.yaml")
    assert set(c.demand.scenarios) == {"real", "real_heavy"} and c.network.type == "external"
    sc = scenario_cfg(c, "real_heavy")
    assert sc.env.scale == 1.3 and sc.env.route_file.endswith("cologne8.rou.xml") and sc.env.begin == 25200


def test_merge_routes_sorted(tmp_path):
    a, b = tmp_path / "a.xml", tmp_path / "b.xml"
    a.write_text('<routes><vType id="t"/><vehicle id="x" depart="50"/></routes>')
    b.write_text('<routes><vType id="t"/><vehicle id="y" depart="10"/></routes>')
    out = _merge_routes([a, b], tmp_path / "m.xml").read_text()
    assert out.count("<vType") == 1 and out.index('id="y"') < out.index('id="x"')


@pytest.mark.skipif(not (ROOT / "nets/real/cologne8/cologne8.net.xml").exists(),
                    reason="run scripts/fetch_resco.py first")
def test_real_network_keeps_unprotected_turns():
    c = scenario_cfg(load_config(ROOT / "configs/real_cologne8.yaml"), "real")
    env = SumoEnv(apply_overrides(c, ["env.episode_seconds=60"]))
    env.reset(seed=0)
    for s in env.signals.values():
        n = len(s.green_states[0])
        served = {k for st in s.green_states for k in range(n) if st[k] in "Gg"}
        linked = {k for k in range(n) if s.links[k]}
        assert linked <= served            # every movement gets a green in some phase
        assert s.native_greens and min(s.native_greens) > 0
    env.close()
