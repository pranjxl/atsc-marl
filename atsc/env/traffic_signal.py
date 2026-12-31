"""One signalised intersection = one agent.

Control model (same idea used in most ATSC papers):
  * The agent picks one of the intersection's GREEN phases every `delta_time` seconds.
  * Switching to a different green automatically inserts a YELLOW phase of `yellow_time` s.
  * A switch is only allowed after `min_green` s in the current green (otherwise "keep").
  yellow + min-green are here from day one because without them the simulation is unrealistic.

Phase 5 adds a safety *spec* (cfg["safety"]) that is measured for every controller, and a *shield*
(cfg["shield"]) that enforces it through an action mask:
  all_red        clearance after every yellow                      (hard, timing)
  ped_min_green  through phases stay green long enough to cross     (hard, timing)
  max_red        no waiting movement is held red longer than this   (hard, forced switch)
  spillback      never start a green that feeds a full downstream link (hard, mask)
  preempt        an approaching ambulance gets its green           (hard, forced switch)
"""
from __future__ import annotations

import numpy as np

VEH_SPACE = 7.5  # metres one queued car occupies (length 5 + minGap 2.5)


class TrafficSignal:
    def __init__(self, conn, tls_id: str, cfg: dict):
        self.conn = conn  # traci connection (or libsumo module)
        self.id = tls_id
        self.delta_time = int(cfg["delta_time"])
        self.yellow_time = int(cfg["yellow_time"])
        self.min_green = int(cfg["min_green"])
        self.reward_fn = cfg.get("reward", "diff_waiting_time")
        self.protected_only = bool(cfg.get("protected_turns_only", True))
        self.obs_wait = bool(cfg.get("obs_wait", False))
        # Phase 6: "lane" = per-lane features (size depends on the junction); "phase" = per-phase
        # features padded to max_phases, identical size at every junction -> one policy for any network
        self.obs_mode = cfg.get("obs_mode", "lane")
        self.max_phases = int(cfg.get("max_phases", 8))
        # sensor faults (stress tests): the CONTROLLER's detectors are perturbed; the shield and the
        # metrics read ground truth (an independent safety-rated detection layer)
        sens = cfg.get("sensors", {}) or {}
        self.noise = 0.0   # set per episode by the env (signal.sensors.noise may be a range)
        self.dead_lanes: set = set()
        self.rng = np.random.default_rng(0)
        self.wait_norm = float(cfg.get("obs_wait_norm", 120.0))

        spec = cfg.get("safety", {}) or {}
        self.spec_all_red = float(spec.get("all_red", 2))
        self.spec_ped_green = float(spec.get("ped_min_green", 15))
        self.spec_max_red = float(spec.get("max_red", 90))
        self.spec_spill_occ = float(spec.get("spill_occupancy", 0.85))
        sh = cfg.get("shield", {}) or {}
        on = bool(sh.get("enabled", False))
        rules = set(sh.get("rules", ["all_red", "ped", "max_red", "spillback", "preempt"])) if on else set()
        self.rules = rules
        self.all_red_time = int(self.spec_all_red) if "all_red" in rules else 0

        self._build_phases()

        # incoming lanes, de-duplicated, order preserved
        self.lanes = list(dict.fromkeys(conn.trafficlight.getControlledLanes(tls_id)))
        links = conn.trafficlight.getControlledLinks(tls_id)
        self.out_lanes = list(dict.fromkeys(l[0][1] for l in links if l))
        self.lane_capacity = {ln: max(conn.lane.getLength(ln) / VEH_SPACE, 1.0)
                              for ln in self.lanes + self.out_lanes}
        self.lane_length = {ln: conn.lane.getLength(ln) for ln in self.lanes}

        # link k <-> character k of a phase state string
        self.links = [(l[0][0], l[0][1]) if l else None for l in links]
        # movements (in_lane, out_lane) released in each green phase (protected 'G', or a permissive
        # 'g' kept because nothing protects it)
        self.phase_movements = [
            [self.links[k] for k, ch in enumerate(s) if ch in "Gg" and self.links[k]]
            for s in self.green_states
        ]
        # fixed-time plan "as deployed": the network's own green durations (real networks)
        self.native_greens = [self.program_greens.get(st, 30.0) for st in self.green_states]
        self.phase_lanes = [list(dict.fromkeys(m[0] for m in mv)) for mv in self.phase_movements]
        # "key" lanes of a phase: protected in that phase only (drops right-turn lanes that are
        # green in several phases). Used by actuated control and Webster timing.
        count = {}
        for lanes_i in self.phase_lanes:
            for ln in lanes_i:
                count[ln] = count.get(ln, 0) + 1
        self.key_lanes = [[ln for ln in lanes_i if count[ln] == 1] or lanes_i
                          for lanes_i in self.phase_lanes]
        # the same movements at edge level: (in_edge, out_edge)
        edge = lambda lane: lane.rsplit("_", 1)[0]  # noqa: E731
        self.phase_edge_moves = [list(dict.fromkeys((edge(a), edge(b)) for a, b in mv))
                                 for mv in self.phase_movements]
        self.in_edges = list(dict.fromkeys(edge(ln) for ln in self.lanes))
        # pedestrians cross alongside the through movement: phases that release a straight ('s') movement
        direction = {}
        for ln in self.lanes:
            for link in conn.lane.getLinks(ln):
                direction[(ln, link[0])] = link[6]
        self.through_phases = {i for i, mv in enumerate(self.phase_movements)
                               if any(direction.get(m) == "s" for m in mv)}
        self.phase_in_lanes = [list(dict.fromkeys(a for a, _ in mv)) for mv in self.phase_movements]
        self.phase_out_lanes = [list(dict.fromkeys(b for _, b in mv)) for mv in self.phase_movements]
        self.internal_out = []   # outgoing lanes that are another signal's approach (set by the env)
        self.preempt_target = None   # phase an approaching ambulance needs (set by the env each second)

        self.green_idx = 0
        self.is_yellow = False
        self.time_since_change = 0          # seconds in the current green (or yellow)
        self.next_action_time = 0
        self.last_wait = 0.0
        self._target_green = 0
        self._yellow_started = 0
        self.green_log: list[tuple[float, int]] = [(0.0, 0)]  # (time a green phase started, phase index)
        self.in_all_red = False
        self._starving = [False] * self.n_actions
        self.violations = {"all_red": 0, "ped": 0, "max_red": 0}
        self.interventions = 0
        conn.trafficlight.setRedYellowGreenState(tls_id, self.green_states[0])

    # ------------------------------------------------------------------ phases
    def _build_phases(self) -> None:
        logic = self.conn.trafficlight.getAllProgramLogics(self.id)[0]
        self.program_greens = {p.state: p.duration for p in logic.phases}
        greens = []
        for p in logic.phases:
            s = p.state
            if "y" in s or not ("G" in s or "g" in s):
                continue
            if "G" in s and s not in greens or ("g" in s and s not in greens):
                greens.append(s)
        if self.protected_only:
            # 'g' = permissive (yield to oncoming). Permissive left-turners can enter the box, get
            # stuck waiting for a gap and deadlock the junction, so drop them - but only for links
            # that some phase protects. On real junctions a turn may exist only as permissive; that
            # one is kept, or it would never get a green at all.
            n = len(greens[0])
            protected = {k for st in greens for k in range(n) if st[k] == "G"}
            greens = ["".join("r" if (c == "g" and k in protected) else c for k, c in enumerate(st))
                      for st in greens]
            greens = list(dict.fromkeys(st for st in greens if "G" in st or "g" in st))
        if not greens:
            raise ValueError(f"TLS {self.id} has no green phases")
        self.green_states = greens
        # yellow transition i -> j: every link green in i but red in j turns yellow
        self.yellow_states = {}
        for i, a in enumerate(greens):
            for j, b in enumerate(greens):
                if i == j:
                    continue
                self.yellow_states[(i, j)] = "".join(
                    "y" if ca in "Gg" and cb in "rs" else ca for ca, cb in zip(a, b)
                )

    @property
    def n_actions(self) -> int:
        return len(self.green_states)

    PHASE_FEATS = 7   # valid, current, queue, density, head wait, downstream occupancy, #lanes

    @property
    def obs_dim(self) -> int:
        if self.obs_mode == "phase":
            return self.max_phases * self.PHASE_FEATS + 2
        return self.n_actions + 2 + (3 if self.obs_wait else 2) * len(self.lanes)

    @property
    def agent_actions(self) -> int:
        """Action-space size the agent sees: padded to max_phases in phase mode."""
        return self.max_phases if self.obs_mode == "phase" else self.n_actions

    # ----------------------------------------------------------------- control
    def time_to_act(self, sim_time: float) -> bool:
        return sim_time >= self.next_action_time

    def set_action(self, action: int, sim_time: float, force: bool = False) -> None:
        """force=True (ambulance pre-emption only) may cut the vehicle min-green short."""
        action = int(action)
        if action < 0 or action >= self.n_actions:
            raise ValueError(f"{self.id}: action {action} outside [0, {self.n_actions})")
        if self.is_yellow or action == self.green_idx or (self.time_since_change < self.min_green and not force):
            # keep current green (also forced while min_green has not elapsed)
            self.next_action_time = sim_time + self.delta_time
            return
        if self.green_idx in self.through_phases and self.time_since_change < self.spec_ped_green:
            self.violations["ped"] += 1     # pedestrians could still be on the crossing
        self.conn.trafficlight.setRedYellowGreenState(self.id, self.yellow_states[(self.green_idx, action)])
        self.is_yellow = True
        self._target_green = action
        self._yellow_started = sim_time
        self.time_since_change = 0
        self.next_action_time = sim_time + self.yellow_time + self.all_red_time + self.delta_time

    def tick(self, sim_time: float) -> None:
        """Call once per simulated second: yellow -> (all-red) -> green, and violation counting."""
        self.time_since_change += 1
        if self.is_yellow:
            since = sim_time - self._yellow_started
            if self.all_red_time and not self.in_all_red and since >= self.yellow_time:
                self.conn.trafficlight.setRedYellowGreenState(self.id, "r" * len(self.green_states[0]))
                self.in_all_red = True
            elif since >= self.yellow_time + self.all_red_time:
                if self.all_red_time < self.spec_all_red:
                    self.violations["all_red"] += 1   # conflicting stream released with no clearance
                self.green_idx = self._target_green
                self.conn.trafficlight.setRedYellowGreenState(self.id, self.green_states[self.green_idx])
                self.green_log.append((sim_time, self.green_idx))
                self.is_yellow = self.in_all_red = False
                self.time_since_change = 0
                self._starving[self.green_idx] = False
        self._count_max_red()

    # ------------------------------------------------------------ safety
    def head_wait(self, lanes) -> float:
        """Longest *continuous* stop among vehicles on `lanes` (resets whenever a car moves), i.e. how
        long the movement has been held at red with someone waiting."""
        v, best = self.conn.vehicle, 0.0
        for ln in lanes:
            if self.conn.lane.getLastStepHaltingNumber(ln):
                for x in self.conn.lane.getLastStepVehicleIDs(ln):
                    best = max(best, v.getWaitingTime(x))
        return best

    def _count_max_red(self) -> None:
        for i in range(self.n_actions):
            if i == self.green_idx and not self.is_yellow:
                continue
            if not self._starving[i] and self.head_wait(self.key_lanes[i]) > self.spec_max_red:
                self._starving[i] = True
                self.violations["max_red"] += 1

    def out_occupancy(self, lane: str) -> float:
        return self.conn.lane.getLastStepVehicleNumber(lane) * VEH_SPACE / max(self.conn.lane.getLength(lane), 1.0)

    def phase_blocked(self, i: int) -> bool:
        """Green for phase i would feed a downstream link that is already (almost) full."""
        internal = set(self.internal_out)
        return any(b in internal and self.out_occupancy(b) >= self.spec_spill_occ for _, b in self.phase_movements[i])

    def action_mask(self) -> tuple[np.ndarray, bool]:
        """Allowed green phases at this decision, and whether the choice is forced by pre-emption.

        Order of precedence: holds (min-green, pedestrians) > ambulance pre-emption > max-red > spillback.
        The mask is never empty: holding the current phase is always possible.
        """
        n, cur = self.n_actions, self.green_idx
        only = lambda j: np.eye(n, dtype=bool)[j]  # noqa: E731
        ped_hold = "ped" in self.rules and cur in self.through_phases and self.time_since_change < self.spec_ped_green
        if "preempt" in self.rules and self.preempt_target is not None:
            if self.preempt_target == cur or ped_hold:
                return only(cur), False
            return only(self.preempt_target), True
        if self.time_since_change < self.min_green or ped_hold:
            return only(cur), False
        if "max_red" in self.rules:
            # act early enough to get there in the worst case: one more decision interval, a hold of
            # the current phase (min-green or pedestrian), then yellow + all-red
            hold = max(self.min_green, self.spec_ped_green if "ped" in self.rules else 0)
            margin = self.delta_time + hold + self.yellow_time + self.all_red_time + 2
            waits = [(self.head_wait(self.key_lanes[i]), i) for i in range(n) if i != cur]
            starving = [(w, i) for w, i in waits if w >= self.spec_max_red - margin
                        and not ("spillback" in self.rules and self.phase_blocked(i))]
            if starving:
                return only(max(starving)[1]), False
        mask = np.ones(n, dtype=bool)
        if "spillback" in self.rules:
            for i in range(n):
                if i != cur and self.phase_blocked(i):
                    mask[i] = False
        return mask, False

    def costs(self, long_wait: float) -> np.ndarray:
        """Per-decision constraint costs for Lagrangian RL: [vehicles stopped > long_wait on my approaches,
        my downstream links that are full]."""
        v = self.conn.vehicle
        starve = sum(1 for ln in self.lanes if self.conn.lane.getLastStepHaltingNumber(ln)
                     for x in self.conn.lane.getLastStepVehicleIDs(ln) if v.getWaitingTime(x) > long_wait)
        spill = sum(1 for b in self.internal_out if self.out_occupancy(b) >= self.spec_spill_occ)
        return np.array([starve, spill], dtype=np.float32)

    # ------------------------------------------------------------- observation
    def sense(self, lane: str, value: float) -> float:
        """What the controller's detector reports: 0 if the lane's detector is dead, else the true
        value with multiplicative Gaussian noise."""
        if lane in self.dead_lanes:
            return 0.0
        if self.noise:
            return max(0.0, value * (1.0 + self.noise * float(self.rng.standard_normal())))
        return value

    def halting(self, lane: str) -> float:
        return self.sense(lane, self.conn.lane.getLastStepHaltingNumber(lane))

    def lane_queue(self) -> np.ndarray:
        return np.array([self.halting(l) for l in self.lanes], dtype=np.float32)

    def lane_density(self) -> np.ndarray:
        return np.array([self.sense(l, self.conn.lane.getLastStepVehicleNumber(l)) / self.lane_capacity[l]
                         for l in self.lanes], dtype=np.float32)

    def observe(self) -> np.ndarray:
        if self.obs_mode == "phase":
            return self.observe_phases()
        phase = np.zeros(self.n_actions, dtype=np.float32)
        phase[self.green_idx] = 1.0
        can_switch = np.array([float(self.time_since_change >= self.min_green and not self.is_yellow),
                               min(self.time_since_change / 60.0, 1.0)],  # time in phase, capped at 60 s
                              dtype=np.float32)
        cap = np.array([self.lane_capacity[l] for l in self.lanes], dtype=np.float32)
        queue = np.clip(self.lane_queue() / cap, 0, 1)
        density = np.clip(self.lane_density(), 0, 1)
        parts = [phase, can_switch, density, queue]
        if self.obs_wait:
            # longest accumulated wait on each lane (the head of the queue), so the agent can
            # see what its waiting-time reward is about and spot a starving lane.
            # Appended last so checkpoints trained without it still work (RLController trims).
            parts.append(np.clip(self.lane_max_wait() / self.wait_norm, 0, 1))
        return np.concatenate(parts)

    def observe_phases(self) -> np.ndarray:
        """Per-phase features, padded to max_phases (phases beyond that are dropped - none of the
        networks used here has more than 4)."""
        F, P = self.PHASE_FEATS, self.max_phases
        out = np.zeros((P, F), dtype=np.float32)
        lane_n = self.conn.lane.getLastStepVehicleNumber
        for i in range(min(self.n_actions, P)):
            ins, outs = self.phase_in_lanes[i], self.phase_out_lanes[i]
            cap = sum(self.lane_capacity[l] for l in ins) or 1.0
            q = sum(self.halting(l) for l in ins) / cap
            d = sum(self.sense(l, lane_n(l)) for l in ins) / cap
            w = max((self.sense(l, self.head_wait([l])) for l in ins), default=0.0) / self.wait_norm
            occ = (np.mean([self.out_occupancy(b) for b in outs]) if outs else 0.0)
            out[i] = [1.0, float(i == self.green_idx), min(q, 1), min(d, 1), min(w, 1), min(occ, 1),
                      min(len(ins) / 6.0, 1)]
        glob = [float(self.time_since_change >= self.min_green and not self.is_yellow),
                min(self.time_since_change / 60.0, 1.0)]
        return np.concatenate([out.ravel(), np.array(glob, dtype=np.float32)])

    def padding_mask(self) -> np.ndarray:
        m = np.zeros(self.agent_actions, dtype=bool)
        m[:min(self.n_actions, self.agent_actions)] = True
        return m

    def lane_max_wait(self) -> np.ndarray:
        v = self.conn.vehicle
        return np.array([max((v.getAccumulatedWaitingTime(x) for x in self.conn.lane.getLastStepVehicleIDs(l)),
                             default=0.0) for l in self.lanes], dtype=np.float32)

    # ------------------------------------------------- raw sensors (baselines)
    def lane_count(self, lane: str) -> float:
        return self.sense(lane, self.conn.lane.getLastStepVehicleNumber(lane))

    def vehicles_near_stopline(self, lane: str, dist: float) -> float:
        """Vehicles within `dist` m of the stop line - a virtual induction-loop zone."""
        L = self.lane_length[lane]
        return self.sense(lane, sum(1 for v in self.conn.lane.getLastStepVehicleIDs(lane)
                                    if L - self.conn.vehicle.getLanePosition(v) <= dist))

    def phase_pressure(self, i: int, mode: str = "movement") -> float:
        """Max-pressure weight of green phase i: sum over its movements of (#upstream - #downstream).

        mode="lane":     upstream = vehicles on the incoming *lane*. Simple, but a left-turner stuck
                         in a through lane is counted as through traffic -> can deadlock (see README).
        mode="movement": upstream = vehicles on the incoming *edge* whose next edge is this
                         movement's exit (read from each vehicle's route). This is the textbook
                         definition and is robust to lane blocking.
        """
        if mode == "lane":
            return float(sum(self.lane_count(a) - self.lane_count(b) for a, b in self.phase_movements[i]))
        if mode == "queue":
            # lane-level, but only *stopped* vehicles (what a queue detector actually measures)
            h = self.halting
            return float(sum(h(a) - h(b) for a, b in self.phase_movements[i]))
        counts = self.movement_counts()
        e = self.conn.edge
        return float(sum(counts.get((a, b), 0) - e.getLastStepVehicleNumber(b)
                         for a, b in self.phase_edge_moves[i]))

    def movement_counts(self) -> dict:
        """{(in_edge, out_edge): vehicles on in_edge heading to out_edge}"""
        v = self.conn.vehicle
        counts: dict = {}
        for ie in self.in_edges:
            for veh in self.conn.edge.getLastStepVehicleIDs(ie):
                route, k = v.getRoute(veh), v.getRouteIndex(veh)
                if 0 <= k < len(route) - 1:
                    key = (ie, route[k + 1])
                    counts[key] = counts.get(key, 0) + 1
        return counts

    # ---------------------------------------------------------------- metrics
    def total_waiting(self) -> float:
        """Sum of accumulated waiting time of vehicles currently on incoming lanes (s)."""
        total = 0.0
        for lane in self.lanes:
            for veh in self.conn.lane.getLastStepVehicleIDs(lane):
                total += self.conn.vehicle.getAccumulatedWaitingTime(veh)
        return total

    def total_queue(self) -> float:
        """Ground truth (metrics and rewards never see sensor faults)."""
        return float(sum(self.conn.lane.getLastStepHaltingNumber(l) for l in self.lanes))

    def pressure(self) -> float:
        inc = sum(self.conn.lane.getLastStepVehicleNumber(l) for l in self.lanes)
        out = sum(self.conn.lane.getLastStepVehicleNumber(l) for l in self.out_lanes)
        return float(out - inc)

    def reward(self) -> float:
        if self.reward_fn == "diff_waiting_time":
            w = self.total_waiting() / 100.0
            r = self.last_wait - w
            self.last_wait = w
            return r
        if self.reward_fn == "queue":
            return -self.total_queue()
        if self.reward_fn == "pressure":
            return self.pressure()
        raise ValueError(f"unknown reward '{self.reward_fn}'")
