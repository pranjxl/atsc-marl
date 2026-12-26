"""Phase 2 tests: the hand-written agents learn on toy problems and plug into the env/harness."""
import sys
from pathlib import Path

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from atsc.agents.common import RunningMeanStd, load_agent  # noqa: E402
from atsc.agents.dqn import DQNAgent  # noqa: E402
from atsc.agents.ppo import PPOAgent  # noqa: E402
from atsc.config import apply_overrides, load_config  # noqa: E402
from atsc.controllers.baselines import make_controller  # noqa: E402
from atsc.env.sumo_env import SumoEnv  # noqa: E402
from atsc.evaluation import run_episode  # noqa: E402
from atsc.networks.build import build_routes, build_single_intersection  # noqa: E402
from atsc.training import run_training_episode  # noqa: E402

torch.set_num_threads(1)


def contextual_bandit(agent, steps, rng):
    """Obs is a one-hot of the correct action; reward 1 if matched. Any working agent solves it."""
    for _ in range(steps):
        k = int(rng.integers(3))
        o = np.eye(3, dtype=np.float32)[k]
        a = agent.act(o)
        agent.observe(o, a, float(a == k), o, done=True, truncated=False)
    return np.mean([agent.act(np.eye(3, dtype=np.float32)[k], greedy=True) == k for k in range(3)])


def test_dqn_learns_bandit():
    agent = DQNAgent(3, 3, dict(learning_starts=64, eps_decay_steps=500, buffer_size=2000), seed=0)
    assert contextual_bandit(agent, 1500, np.random.default_rng(0)) == 1.0


def test_ppo_learns_bandit():
    agent = PPOAgent(3, 3, dict(rollout_steps=256, minibatch=64, total_steps=3000), seed=0)
    assert contextual_bandit(agent, 3000, np.random.default_rng(0)) == 1.0


def test_gae_bootstraps_on_truncation():
    """A truncated step's target must include gamma * V(s'), a terminal one must not."""
    agent = PPOAgent(2, 2, dict(scale_rewards=False, rollout_steps=10_000), seed=0)
    o = np.zeros(2, np.float32)
    agent.act(o)
    agent.observe(o, 0, 1.0, o, done=False, truncated=True)
    with torch.no_grad():
        v = float(agent.critic(torch.as_tensor(o).unsqueeze(0)).item())
    r_stored = agent.streams["C"][0][4]
    assert np.isclose(r_stored, 1.0 + 0.99 * v)


def test_running_mean_std():
    rms, x = RunningMeanStd(), np.random.default_rng(0).normal(3, 2, 10_000)
    for chunk in np.split(x, 100):
        rms.update(chunk)
    assert abs(rms.mean - 3) < 0.1 and abs(rms.std - 2) < 0.1


@pytest.fixture(scope="module")
def cfg(tmp_path_factory):
    out = tmp_path_factory.mktemp("net")
    c = load_config(ROOT / "configs/single_intersection.yaml")
    build_single_intersection(out, c.network)
    rou = build_routes(out, {"arm_vph": c.demand.arm_vph, "turn_probs": c.demand.turn_probs,
                             "profile": [[0, 300, 1.0]]}, "test")
    return apply_overrides(c, [f"env.net_file={out / 'single.net.xml'}",
                               f"env.route_file={rou}", "env.episode_seconds=300"])


@pytest.mark.parametrize("algo", ["dqn", "ppo"])
def test_train_save_load_evaluate(cfg, algo, tmp_path):
    env = SumoEnv(cfg)
    a0 = env.possible_agents[0]
    cls = DQNAgent if algo == "dqn" else PPOAgent
    hp = dict(learning_starts=10) if algo == "dqn" else dict(rollout_steps=32, minibatch=16)
    agent = cls(env.obs_dims[a0], env.n_actions[a0], hp)
    m, _, logs = run_training_episode(env, agent, seed=0)
    assert m["throughput"] > 0 and agent.steps > 30 and logs
    path = tmp_path / "a.pt"
    agent.save(path)
    restored = load_agent(path)
    o = np.random.default_rng(0).random(env.obs_dims[a0]).astype(np.float32)
    assert restored.act(o, greedy=True) == agent.act(o, greedy=True)
    ctrl = make_controller(f"{algo}={path}", cfg)
    m2, _ = run_episode(env, ctrl, seed=1)
    assert m2["throughput"] > 0
    env.close()
