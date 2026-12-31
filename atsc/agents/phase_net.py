"""Junction-agnostic networks for the per-phase observation (FRAP / MPLight style).

Observation = [P x F phase features (padded), G global features]. Every phase is scored by the SAME
small MLP, so the network has no idea how many phases or lanes a junction has: a policy trained on
the 4x4 grid can run unchanged on a real junction with 2, 3 or 4 phases and any lane layout.
Padded phase slots (feature 0 "valid" = 0) are masked by the environment.
"""
from __future__ import annotations

import torch
import torch.nn as nn

from atsc.agents.common import mlp


class _Split(nn.Module):
    def __init__(self, P: int, F: int, G: int):
        super().__init__()
        self.P, self.F, self.G = P, F, G

    def split(self, x):
        B = x.shape[0]
        ph = x[:, : self.P * self.F].reshape(B, self.P, self.F)
        g = x[:, self.P * self.F:]
        return ph, g


class PhaseActor(_Split):
    """logit_i = f([phase_i features, globals]) - one shared scorer for every phase slot."""

    def __init__(self, P, F, G, hidden=(64, 64)):
        super().__init__(P, F, G)
        self.score = mlp(F + G, 1, hidden, act=nn.Tanh, out_gain=0.01)

    def forward(self, x):
        ph, g = self.split(x)
        inp = torch.cat([ph, g.unsqueeze(1).expand(-1, self.P, -1)], dim=2)
        return self.score(inp).squeeze(2)                       # (B, P)


class PhaseCritic(_Split):
    """V = h(mean over valid phases of e(phase_i), globals): permutation- and size-invariant."""

    def __init__(self, P, F, G, hidden=(64, 64), out=1):
        super().__init__(P, F, G)
        self.embed = mlp(F, hidden[0], hidden[:-1] if len(hidden) > 1 else [], act=nn.Tanh)
        self.head = mlp(hidden[0] + G, out, [hidden[-1]], act=nn.Tanh, out_gain=1.0)

    def forward(self, x):
        ph, g = self.split(x)
        valid = ph[:, :, :1]                                    # feature 0 = phase exists
        e = torch.tanh(self.embed(ph)) * valid
        pooled = e.sum(1) / valid.sum(1).clamp(min=1.0)
        return self.head(torch.cat([pooled, g], dim=1))         # (B, out)
