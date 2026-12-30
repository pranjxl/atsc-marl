"""Multi-agent SUMO environment written directly on TraCI (no sumo-rl).

API mirrors PettingZoo's *parallel* API so Phase 3+ multi-agent code can use it unchanged:

    env = SumoEnv(cfg)
    obs, infos = env.reset(seed=0)                 # obs: {tls_id: np.ndarray}
    while env.agents:
        actions = {a: policy(obs[a]) for a in obs}  # only agents present in obs must act
        obs, rewards, terms, truncs, infos = env.step(actions)
    env.close()

Agents act asynchronously: each signal decides every `delta_time` s (plus yellow when it switches).
`step` advances the simulation until at least one agent needs a new decision, and returns
observations only for those agents.
"""
from __future__ import annotations

import itertools
from pathlib import Path

import numpy as np

from atsc.env.traffic_signal import TrafficSignal
from atsc.utils.sumo_utils import binary, ensure_tools_on_path

ensure_tools_on_path()

_label_counter = itertools.count()


class SumoEnv:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        e = cfg["env"]
        self.net_file = str(e["net_file"])
        self.route_file = str(e["route_file"])
        self.gui = bool(e.get("gui", False))
        self.use_libsumo = bool(e.get("use_libsumo", False)) and not self.gui
        self.episode_seconds = int(e["episode_seconds"])
        self.signal_cfg = cfg["signal"]
        # Phase 4 options
        self.critic_obs = bool(e.get("critic_obs", False))
        self.track_stops = bool(e.get("track_stops", False))  # count stops per vehicle (analysis only)
        self.nbr_weight = float(cfg["signal"].get("neighbor_reward_weight", 0.0))
        self.label = f"sim{next(_label_counter)}"
        self.conn = None
        self.signals: dict[str, TrafficSignal] = {}
        self.agents: list[str] = []
        self._seed = int(cfg.get("seed", 0))
        self._episode = 0

        # Start once to discover agents / spaces, then close.
        self._start(self._seed)
        self._make_signals()
        self.possible_agents = list(self.signals)
        self.obs_dims = {a: s.obs_dim for a, s in self.signals.items()}
        self.n_actions = {a: s.n_actions for a, s in self.signals.items()}
        self._close_sim()

    # ---------------------------------------------------------------- lifecycle
    def _sumo_cmd(self, seed: int) -> list[str]:
        e = self.cfg["env"]
        cmd = [
            binary("sumo-gui" if self.gui else "sumo"),
            "-n", self.net_file,
            "-r", self.route_file,
            "--seed", str(seed),
            "--time-to-teleport", str(e.get("time_to_teleport", 300)),
            "--waiting-time-memory", str(self.episode_seconds),  # keep full waiting history per vehicle
            "--no-step-log", "true",
            "--no-warnings", "true",
            "--duration-log.disable", "true",
        ]
        if self.gui:
            cmd += ["--start", "true", "--quit-on-end", "true",
                    "--delay", str(e.get("gui_delay_ms", 50))]
        return cmd

    def _start(self, seed: int) -> None:
        cmd = self._sumo_cmd(seed)
        if self.use_libsumo:
            try:
                import libsumo
            except ImportError:
                print("[SumoEnv] libsumo not installed - falling back to traci (pip install libsumo)")
                self.use_libsumo = False
        if self.use_libsumo:
            libsumo.start(cmd)
            self.conn = libsumo
        else:
            import traci

            traci.start(cmd, label=self.label)
            self.conn = traci.getConnection(self.label)

    def _make_signals(self) -> None:
        self.signals = {
            tid: TrafficSignal(self.conn, tid, self.signal_cfg)
            for tid in self.conn.trafficlight.getIDList()
        }
        self._find_neighbours()

    # -------------------------------------------------------------- topology
    SLOTS = ("N", "E", "S", "W")

    def _find_neighbours(self) -> None:
        """neighbours[a] = {"N": id|None, "E": ..., "S": ..., "W": ...}: signalised junctions that feed
        an incoming edge of `a`, placed in the slot matching their compass direction."""
        c = self.conn
        self.neighbours = {}
        for a, sig in self.signals.items():
            ax, ay = c.junction.getPosition(a)
            slots = dict.fromkeys(self.SLOTS)
            for e in sig.in_edges:
                u = c.edge.getFromJunction(e)
                if u in self.signals and u != a:
                    ux, uy = c.junction.getPosition(u)
                    dx, dy = ux - ax, uy - ay
                    key = ("E" if dx > 0 else "W") if abs(dx) > abs(dy) else ("N" if dy > 0 else "S")
                    slots[key] = u
            self.neighbours[a] = slots
        self._nbr_last = {(a, j): 0.0 for a, sl in self.neighbours.items() for j in sl.values() if j}

    @property
    def critic_dim(self) -> int:
        d = next(iter(self.obs_dims.values())) if hasattr(self, "obs_dims") else \
            next(iter(self.signals.values())).obs_dim
        return d * (1 + len(self.SLOTS)) + len(self.SLOTS)

    def critic_observation(self, a: str, cache: dict) -> np.ndarray:
        """MAPPO critic input: own obs + each neighbour's obs (zeros if none) + a presence mask.
        Used only in training: the actor still sees only its own junction."""
        own = cache[a]
        parts, mask = [own], []
        for k in self.SLOTS:
            j = self.neighbours[a][k]
            parts.append(cache[j] if j else np.zeros_like(own))
            mask.append(1.0 if j else 0.0)
        return np.concatenate(parts + [np.array(mask, dtype=np.float32)])

    def _neighbour_term(self, a: str) -> float:
        """Neighbours' reward over a's own decision interval (same units as a's reward)."""
        js = [j for j in self.neighbours[a].values() if j]
        if not js:
            return 0.0
        fn = self.signal_cfg.get("reward", "diff_waiting_time")
        vals = []
        for j in js:
            if fn == "diff_waiting_time":
                w = self.signals[j].total_waiting() / 100.0
                vals.append(self._nbr_last[(a, j)] - w)
                self._nbr_last[(a, j)] = w
            elif fn == "queue":
                vals.append(-self.signals[j].total_queue())
            else:
                vals.append(self.signals[j].pressure())
        return float(np.mean(vals))

    def _infos(self, acting, extra=None) -> dict:
        infos = {a: dict(extra or {}) for a in acting}
        if self.critic_obs:
            cache = {a: s.observe() for a, s in self.signals.items()}
            for a in acting:
                infos[a]["critic_obs"] = self.critic_observation(a, cache)
        return infos

    def _close_sim(self) -> None:
        if self.conn is not None:
            try:
                self.conn.close()
            except Exception:
                pass
        self.conn = None

    def close(self) -> None:
        self._close_sim()

    # --------------------------------------------------------------------- API
    def reset(self, seed: int | None = None):
        self._close_sim()
        if seed is None:
            seed = self._seed + self._episode
        self._episode += 1
        self._start(seed)
        self._make_signals()
        self.agents = list(self.possible_agents)
        self._reset_metrics()
        obs = {a: s.observe() for a, s in self.signals.items()}
        return obs, self._infos(self.agents)

    def step(self, actions: dict[str, int]):
        t = self.sim_time
        for a, act in actions.items():
            sig = self.signals[a]
            if sig.time_to_act(t):
                sig.set_action(act, t)

        # advance 1 s at a time until some agent must act again (or episode ends)
        while True:
            self.conn.simulationStep()
            t = self.sim_time
            for s in self.signals.values():
                s.tick(t)
            self._update_metrics()
            if t >= self.episode_seconds or any(s.time_to_act(t) for s in self.signals.values()):
                break

        done = t >= self.episode_seconds
        acting = [a for a, s in self.signals.items() if s.time_to_act(t) or done]
        obs = {a: self.signals[a].observe() for a in acting}
        rewards = {a: self.signals[a].reward() for a in acting}
        if self.nbr_weight:
            # cooperative reward: own + w * mean(neighbours) - helping the next junction now pays
            rewards = {a: r + self.nbr_weight * self._neighbour_term(a) for a, r in rewards.items()}
        terms = {a: False for a in acting}
        truncs = {a: done for a in acting}
        infos = self._infos(acting, {"sim_time": t})
        if done:
            for a in acting:
                infos[a]["episode"] = self.episode_metrics()
            self.agents = []
        return obs, rewards, terms, truncs, infos

    @property
    def sim_time(self) -> float:
        return self.conn.simulation.getTime()

    # ----------------------------------------------------------------- metrics
    def _reset_metrics(self) -> None:
        self._depart: dict[str, float] = {}      # vehicles currently in the network
        self._wait: dict[str, float] = {}        # accumulated waiting time per vehicle
        self._done_travel: list[float] = []      # finished vehicles
        self._done_wait: list[float] = []
        self._queue_hist: list[float] = []
        self._arrived = 0
        self._teleports = 0
        self._halted: dict[str, bool] = {}
        self._stops: dict[str, int] = {}
        self._done_stops: list[int] = []

    def _update_metrics(self) -> None:
        c, t = self.conn, self.sim_time
        for v in c.simulation.getDepartedIDList():
            self._depart[v] = t
        for v in c.simulation.getArrivedIDList():
            if v in self._depart:
                self._done_travel.append(t - self._depart.pop(v))
                self._done_wait.append(self._wait.pop(v, 0.0))
                if self.track_stops:
                    self._done_stops.append(self._stops.pop(v, 0))
                    self._halted.pop(v, None)
            self._arrived += 1
        self._teleports += c.simulation.getStartingTeleportNumber()

        for v in c.vehicle.getIDList():
            # waiting-time-memory = episode length, so this is the vehicle's total waiting so far
            self._wait[v] = c.vehicle.getAccumulatedWaitingTime(v)
            if self.track_stops:
                h = c.vehicle.getSpeed(v) < 0.1
                if h and not self._halted.get(v, False):
                    self._stops[v] = self._stops.get(v, 0) + 1
                self._halted[v] = h
        self._queue_hist.append(sum(s.total_queue() for s in self.signals.values()))

    def episode_metrics(self) -> dict:
        """Per-vehicle metrics.

        Vehicles still in the network at the end are included with the time spent so far
        (a lower bound), so a controller cannot look good by trapping cars. `backlog` counts
        vehicles that could not even enter because the entry lane was full.
        """
        t = self.sim_time
        travel = self._done_travel + [t - d for d in self._depart.values()]
        wait = self._done_wait + [self._wait.get(v, 0.0) for v in self._depart]
        return {
            "throughput": self._arrived,
            "avg_travel_time": float(np.mean(travel)) if travel else 0.0,
            "avg_wait": float(np.mean(wait)) if wait else 0.0,
            "p95_wait": float(np.percentile(wait, 95)) if wait else 0.0,
            "max_wait": float(max(wait)) if wait else 0.0,
            "avg_queue": float(np.mean(self._queue_hist)) if self._queue_hist else 0.0,
            "teleports": self._teleports,
            "in_network": len(self._depart),
            "backlog": len(self.conn.simulation.getPendingVehicles()),
            **({"stops_per_veh": float(np.mean(self._done_stops)) if self._done_stops else 0.0}
               if self.track_stops else {}),
        }

    def queue_timeseries(self) -> list[float]:
        """Total halting vehicles at each simulated second (for plots / dashboard)."""
        return list(self._queue_hist)
