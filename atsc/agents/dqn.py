"""Double DQN with a dueling head, written from scratch.

Pieces (each one is a standard fix for a known DQN failure):
  * replay buffer         - breaks correlation between consecutive transitions
  * target network        - stops the bootstrap target from chasing itself
  * Double DQN target     - online net picks a', target net scores it -> less over-estimation
  * dueling head          - Q(s,a) = V(s) + A(s,a) - mean_a A(s,a); learns V even when actions barely differ
  * Huber loss + grad clip
  * linear epsilon decay

Episode ends in this env are time limits, not real terminal states, so we always bootstrap.
"""
from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from atsc.agents.common import mlp, save_agent

DEFAULTS = dict(
    lr=5e-4, gamma=0.99, batch_size=64, buffer_size=50_000, learning_starts=1_000,
    train_freq=1, target_update=500, eps_start=1.0, eps_end=0.05, eps_decay_steps=20_000,
    hidden=[128, 128], dueling=True, double=True, grad_clip=10.0,
)


class QNet(nn.Module):
    def __init__(self, obs_dim, n_actions, hidden, dueling):
        super().__init__()
        self.dueling = dueling
        if dueling:
            self.body = mlp(obs_dim, hidden[-1], hidden[:-1])
            self.value = mlp(hidden[-1], 1, [])
            self.adv = mlp(hidden[-1], n_actions, [])
        else:
            self.q = mlp(obs_dim, n_actions, hidden)

    def forward(self, x):
        if not self.dueling:
            return self.q(x)
        h = F.relu(self.body(x))
        a = self.adv(h)
        return self.value(h) + a - a.mean(dim=1, keepdim=True)


class ReplayBuffer:
    def __init__(self, obs_dim, size):
        self.o = np.zeros((size, obs_dim), np.float32)
        self.o2 = np.zeros((size, obs_dim), np.float32)
        self.a = np.zeros(size, np.int64)
        self.r = np.zeros(size, np.float32)
        self.d = np.zeros(size, np.float32)
        self.size, self.ptr, self.full = size, 0, False

    def add(self, o, a, r, o2, d):
        i = self.ptr
        self.o[i], self.a[i], self.r[i], self.o2[i], self.d[i] = o, a, r, o2, d
        self.ptr = (i + 1) % self.size
        self.full = self.full or self.ptr == 0

    def __len__(self):
        return self.size if self.full else self.ptr

    def sample(self, n, rng):
        idx = rng.integers(0, len(self), n)
        t = lambda x: torch.as_tensor(x[idx])  # noqa: E731
        return t(self.o), t(self.a), t(self.r), t(self.o2), t(self.d)


class DQNAgent:
    algo = "dqn"

    def __init__(self, obs_dim: int, n_actions: int, hparams: dict | None = None, seed: int = 0):
        self.hp = {**DEFAULTS, **(hparams or {})}
        self.obs_dim, self.n_actions = obs_dim, n_actions
        self.q = QNet(obs_dim, n_actions, self.hp["hidden"], self.hp["dueling"])
        self.q_target = QNet(obs_dim, n_actions, self.hp["hidden"], self.hp["dueling"])
        self.q_target.load_state_dict(self.q.state_dict())
        self.opt = torch.optim.Adam(self.q.parameters(), lr=self.hp["lr"])
        self.buffer = ReplayBuffer(obs_dim, self.hp["buffer_size"])
        self.rng = np.random.default_rng(seed)
        self.steps = 0          # environment transitions seen
        self.updates = 0

    # ------------------------------------------------------------------ acting
    @property
    def epsilon(self) -> float:
        h = self.hp
        frac = min(self.steps / h["eps_decay_steps"], 1.0)
        return h["eps_start"] + frac * (h["eps_end"] - h["eps_start"])

    def act(self, obs: np.ndarray, greedy: bool = False, agent_id="C") -> int:
        if not greedy and self.rng.random() < self.epsilon:
            return int(self.rng.integers(self.n_actions))
        with torch.no_grad():
            return int(self.q(torch.as_tensor(obs).unsqueeze(0)).argmax(1).item())

    def act_batch(self, obs: dict, greedy: bool = False) -> dict:
        """One forward pass for every agent that must act (parameter sharing)."""
        ids = list(obs)
        with torch.no_grad():
            q = self.q(torch.as_tensor(np.stack([obs[a] for a in ids])))
        best = q.argmax(1).tolist()
        out = {}
        for a, b in zip(ids, best):
            explore = not greedy and self.rng.random() < self.epsilon
            out[a] = int(self.rng.integers(self.n_actions)) if explore else int(b)
        return out

    # ---------------------------------------------------------------- learning
    def observe(self, o, a, r, o2, done: bool = False, agent_id="C", truncated: bool = False) -> dict:
        # truncation (time limit) is NOT terminal: store done=0 so the target bootstraps
        self.buffer.add(o, a, r, o2, float(done))
        self.steps += 1
        h = self.hp
        if len(self.buffer) >= h["learning_starts"] and self.steps % h["train_freq"] == 0:
            return self.update()
        return {}

    def update(self) -> dict:
        h = self.hp
        o, a, r, o2, d = self.buffer.sample(h["batch_size"], self.rng)
        q = self.q(o).gather(1, a.unsqueeze(1)).squeeze(1)
        with torch.no_grad():
            if h["double"]:
                a2 = self.q(o2).argmax(1, keepdim=True)
                q2 = self.q_target(o2).gather(1, a2).squeeze(1)
            else:
                q2 = self.q_target(o2).max(1).values
            target = r + h["gamma"] * (1.0 - d) * q2
        loss = F.smooth_l1_loss(q, target)
        self.opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(self.q.parameters(), h["grad_clip"])
        self.opt.step()
        self.updates += 1
        if self.updates % h["target_update"] == 0:
            self.q_target.load_state_dict(self.q.state_dict())
        return {"loss": float(loss.item()), "q_mean": float(q.mean().item())}

    def end_episode(self, last_obs: dict) -> dict:
        return {}

    # ------------------------------------------------------------- persistence
    def state(self) -> dict:
        return {"q": self.q.state_dict()}

    def load_state(self, state: dict) -> None:
        self.q.load_state_dict(state["q"])
        self.q_target.load_state_dict(state["q"])

    def save(self, path) -> None:
        save_agent(path, self.algo, self.obs_dim, self.n_actions, self.hp, self.state())
