"""Wrap a trained agent as a Controller so the Phase 1 harness evaluates it like any baseline."""
from __future__ import annotations

from atsc.agents.common import load_agent
from atsc.controllers.baselines import Controller


class RLController(Controller):
    def __init__(self, agent, name: str = "rl"):
        self.agent, self.name = agent, name

    @classmethod
    def from_checkpoint(cls, path, name: str | None = None):
        return cls(load_agent(path), name or str(path))

    def act(self, env, obs):
        d = self.agent.obs_dim
        for a, o in obs.items():
            if len(o) < d:
                raise ValueError(f"{self.name}: checkpoint expects obs_dim={d}, env gives {len(o)} "
                                 "(trained with signal.obs_wait=true? evaluate with the same setting)")
        # optional features are appended at the end, so an agent trained without them sees a prefix
        if not obs:
            return {}
        return self.agent.act_batch({a: o[:d] for a, o in obs.items()}, greedy=True)
