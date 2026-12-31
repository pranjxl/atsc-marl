"""Classic (non-learning) signal controllers. Every RL agent in later phases must beat these.

All controllers share one interface so the evaluation harness treats them identically to RL agents:

    ctrl.reset(env)                      # once per episode, after env.reset()
    actions = ctrl.act(env, obs)         # obs: {agent_id: np.ndarray} for agents that must act

They act through the same env as RL agents (same 5 s decision interval, same automatic yellow,
same min-green), so the comparison is fair. Baselines read raw sensors from env.signals instead of
the normalised observation vector.
"""
from __future__ import annotations

import numpy as np


class Controller:
    name = "base"

    def reset(self, env) -> None:
        pass

    def act(self, env, obs: dict) -> dict:
        raise NotImplementedError


# --------------------------------------------------------------------------- random
class RandomController(Controller):
    name = "random"

    def __init__(self, cfg: dict | None = None, seed: int = 0):
        self.rng = np.random.default_rng(seed)

    def act(self, env, obs):
        return {a: int(self.rng.integers(env.n_actions[a])) for a in obs}


# ----------------------------------------------------------------------- fixed time
class FixedTimeController(Controller):
    """Cycle through the green phases in order with fixed green durations (seconds)."""

    name = "fixed_time"

    def __init__(self, cfg: dict):
        g = cfg.get("greens", [30, 10, 30, 10])
        self.native = g == "native"          # use each signal's own deployed plan (real networks)
        self.greens = [] if self.native else list(g)

    def green_for(self, sig, i: int) -> float:
        if self.native:
            return sig.native_greens[i]
        return self.greens[i % len(self.greens)]

    def act(self, env, obs):
        actions = {}
        for a in obs:
            sig = env.signals[a]
            i = sig.green_idx
            done = sig.time_since_change >= self.green_for(sig, i)
            actions[a] = (i + 1) % sig.n_actions if done else i
        return actions


class WebsterController(FixedTimeController):
    """Fixed-time plan optimised with Webster's formula from the *known* demand.

        y_i  = critical flow ratio of phase i = max over its key lanes of q_lane / s
        Y    = sum y_i,  L = total lost time per cycle
        C0   = (1.5 L + 5) / (1 - Y)          optimal cycle length
        g_i  = (C0 - L) * y_i / Y             effective green split

    This is the strongest fair fixed-time baseline: a traffic engineer's plan for this demand.
    It needs the demand table and the dedicated-lane layout (lane 0 right, 1 straight, 2 left).
    """

    name = "webster"
    TURN_OF_LANE = {0: "right", 1: "straight", 2: "left"}

    def __init__(self, cfg: dict, demand_cfg: dict, profile: list, signal_cfg: dict):
        super().__init__(cfg)
        self.sat_flow = float(cfg.get("saturation_flow", 1800))  # veh/h/lane
        self.startup_lost = float(cfg.get("startup_lost_time", 2))
        self.min_green = float(signal_cfg["min_green"])
        self.max_cycle = float(cfg.get("max_cycle", 150))
        self.yellow = float(signal_cfg["yellow_time"])
        self.arm_vph = demand_cfg["arm_vph"]
        self.turns = demand_cfg["turn_probs"]
        # demand-weighted average multiplier over the episode
        dur = sum(e - b for b, e, _ in profile)
        self.mult = sum((e - b) * m for b, e, m in profile) / dur
        self.plan: dict[str, list[float]] = {}

    def _lane_flow(self, lane: str) -> float:
        edge, idx = lane.rsplit("_", 1)
        arm = edge.split("2")[0]
        turn = self.TURN_OF_LANE.get(int(idx))
        if arm not in self.arm_vph or turn is None:
            raise ValueError(f"Webster needs the dedicated-lane layout; can't map lane {lane}")
        return float(self.arm_vph[arm]) * float(self.turns[turn]) * self.mult

    def reset(self, env):
        for a, sig in env.signals.items():
            y = [max(self._lane_flow(ln) / self.sat_flow for ln in sig.key_lanes[i])
                 for i in range(sig.n_actions)]
            Y = sum(y)
            L = sig.n_actions * (self.yellow + self.startup_lost)
            C = self.max_cycle if Y >= 0.95 else min((1.5 * L + 5) / (1 - Y), self.max_cycle)
            g = [max((C - L) * yi / Y, self.min_green) for yi in y]
            self.plan[a] = g
            self.cycle = C

    def green_for(self, sig, i):
        return self.plan[sig.id][i]


# ------------------------------------------------------------------------- actuated
class ActuatedController(Controller):
    """Gap-out actuated control (what most real 'smart' signals do).

    Each green phase runs at least min_green. It is extended while vehicles are present in a
    detection zone near the stop line on its key lanes, up to max_green. When the zone empties
    (gap-out) or max_green is hit, it moves to the next phase in the cycle that has a waiting
    vehicle; phases with no demand are skipped.
    """

    name = "actuated"

    def __init__(self, cfg: dict, signal_cfg: dict):
        self.detect = float(cfg.get("detector_distance", 30))  # m
        self.max_green = list(cfg.get("max_green", [50, 20, 40, 20]))
        self.min_green = float(signal_cfg["min_green"])

    def _demand(self, sig, i) -> bool:
        return any(sig.lane_count(ln) > 0 for ln in sig.key_lanes[i])

    def act(self, env, obs):
        actions = {}
        for a in obs:
            sig = env.signals[a]
            i, t = sig.green_idx, sig.time_since_change
            max_g = self.max_green[i % len(self.max_green)]
            if t < self.min_green:
                actions[a] = i
                continue
            calling = any(sig.vehicles_near_stopline(ln, self.detect) > 0 for ln in sig.key_lanes[i])
            if calling and t < max_g:
                actions[a] = i  # extend
                continue
            # gap-out / max-out: next phase in cycle order that has demand
            nxt = i
            for k in range(1, sig.n_actions):
                j = (i + k) % sig.n_actions
                if self._demand(sig, j):
                    nxt = j
                    break
            actions[a] = nxt
        return actions


# --------------------------------------------------------------------- max pressure
class MaxPressureController(Controller):
    """Max-pressure (Varaiya 2013): after min_green, pick the phase with the largest pressure,
    pressure = sum over its movements of (upstream count - downstream count).
    Throughput-optimal in theory and the standard 'smart' baseline in ATSC papers.

    mode (see TrafficSignal.phase_pressure):
      queue    - stopped vehicles per lane (default; best average delay here)
      lane     - all vehicles per lane
      movement - all vehicles per (in_edge, out_edge) from routes (textbook form)
    Known weakness, visible in the results: no cycle and no max-red, so light movements can starve.
    """

    name = "max_pressure"

    def __init__(self, cfg: dict, signal_cfg: dict):
        self.min_green = float(signal_cfg["min_green"])
        self.mode = cfg.get("mode", "queue")

    def act(self, env, obs):
        actions = {}
        for a in obs:
            sig = env.signals[a]
            if sig.time_since_change < self.min_green:
                actions[a] = sig.green_idx
                continue
            p = [sig.phase_pressure(i, self.mode) for i in range(sig.n_actions)]
            best = int(np.argmax(p))
            # ties -> keep current phase (avoids paying a needless yellow)
            actions[a] = sig.green_idx if p[sig.green_idx] >= p[best] else best
        return actions


# -------------------------------------------------------------------------- factory
def make_controller(name: str, cfg: dict, scenario: str | None = None, seed: int = 0) -> Controller:
    """name is a baseline name, or "label=path/to/checkpoint.pt" for a trained agent."""
    if "=" in name or name.endswith(".pt"):
        from atsc.controllers.rl import RLController
        label, _, path = name.rpartition("=")
        return RLController.from_checkpoint(path, label or path)
    b = cfg.get("baselines", {})
    if name == "random":
        return RandomController(seed=seed)
    if name == "fixed_time":
        return FixedTimeController(b.get("fixed_time", {}))
    if name == "native":
        ft = FixedTimeController({"greens": "native"})
        ft.name = "native"
        return ft
    if name == "webster":
        sc = scenario or "peak"
        scen = cfg["demand"]["scenarios"][sc]
        demand = dict(cfg["demand"], arm_vph=scen.get("arm_vph", cfg["demand"]["arm_vph"]))
        return WebsterController(b.get("webster", {}), demand, scen["profile"], cfg["signal"])
    if name == "actuated":
        return ActuatedController(b.get("actuated", {}), cfg["signal"])
    if name == "max_pressure":
        return MaxPressureController(b.get("max_pressure", {}), cfg["signal"])
    if name in ("max_pressure_lane", "max_pressure_movement"):  # ablation variants
        mode = name.split("_")[-1]
        mp = MaxPressureController({**b.get("max_pressure", {}), "mode": mode}, cfg["signal"])
        mp.name = name
        return mp
    raise ValueError(f"unknown controller '{name}'")


CONTROLLERS = ["random", "fixed_time", "native", "webster", "actuated", "max_pressure",
               "max_pressure_lane", "max_pressure_movement"]
