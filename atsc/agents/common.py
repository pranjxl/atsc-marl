"""Shared building blocks for the hand-written RL agents."""
from __future__ import annotations

import random

import numpy as np
import torch
import torch.nn as nn


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def mlp(in_dim: int, out_dim: int, hidden=(128, 128), act=nn.ReLU, out_gain: float | None = None) -> nn.Sequential:
    layers, d = [], in_dim
    for h in hidden:
        lin = nn.Linear(d, h)
        nn.init.orthogonal_(lin.weight, gain=np.sqrt(2))
        nn.init.zeros_(lin.bias)
        layers += [lin, act()]
        d = h
    head = nn.Linear(d, out_dim)
    nn.init.orthogonal_(head.weight, gain=1.0 if out_gain is None else out_gain)
    nn.init.zeros_(head.bias)
    layers.append(head)
    return nn.Sequential(*layers)


class RunningMeanStd:
    """Welford running statistics (used to scale PPO rewards)."""

    def __init__(self, eps: float = 1e-4):
        self.mean, self.var, self.count = 0.0, 1.0, eps

    def update(self, x: np.ndarray) -> None:
        x = np.asarray(x, dtype=np.float64)
        b_mean, b_var, b_n = x.mean(), x.var(), x.size
        delta, tot = b_mean - self.mean, self.count + b_n
        self.mean += delta * b_n / tot
        m2 = self.var * self.count + b_var * b_n + delta ** 2 * self.count * b_n / tot
        self.var, self.count = m2 / tot, tot

    @property
    def std(self) -> float:
        return float(np.sqrt(self.var) + 1e-8)


def save_agent(path, algo: str, obs_dim: int, n_actions: int, hparams: dict, state: dict) -> None:
    torch.save({"algo": algo, "obs_dim": obs_dim, "n_actions": n_actions,
                "hparams": hparams, "state": state}, path)


def load_agent(path):
    """Rebuild any saved agent from its checkpoint."""
    ck = torch.load(path, map_location="cpu", weights_only=False)
    if ck["algo"] == "dqn":
        from atsc.agents.dqn import DQNAgent
        agent = DQNAgent(ck["obs_dim"], ck["n_actions"], ck["hparams"])
    elif ck["algo"] in ("ppo", "mappo"):
        from atsc.agents.ppo import PPOAgent
        agent = PPOAgent(ck["obs_dim"], ck["n_actions"], ck["hparams"])
    else:
        raise ValueError(f"unknown algo {ck['algo']}")
    agent.load_state(ck["state"])
    return agent
