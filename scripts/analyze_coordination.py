"""Do neighbouring signals coordinate? Measures green-wave behaviour on a grid.

    python scripts/analyze_coordination.py --config configs/grid4x4.yaml --scenario peak \
        --controllers actuated max_pressure ippo=checkpoints/phase3/g4_ppo.pt mappo=runs/g4_mappo/best.pt

For every pair of adjacent signals (upstream u -> downstream d along the direction of travel), and every
time d starts the through-green that serves traffic coming from u, we take the offset since u last
started its through-green in the same direction. In a green wave that offset sits near the link
travel time (spacing / speed ~ 18 s here): the platoon released by u arrives at d just as it turns
green. We report:
  wave_share  - share of downstream through-greens starting within +-window s of the travel time
  shuffled    - the same share after shifting each upstream timeline by a random 0-120 s (keeps every
                signal's own rhythm, destroys alignment). lift = wave_share / shuffled; > 1 = coordination
  stops/veh   - average number of times a vehicle comes to a stop (green waves reduce this)
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from atsc.config import apply_overrides, load_config  # noqa: E402
from atsc.controllers.baselines import make_controller  # noqa: E402
from atsc.env.sumo_env import SumoEnv  # noqa: E402
from atsc.evaluation import label_of, run_episode, scenario_cfg  # noqa: E402


def through_phase_from(env, d: str, u: str):
    """Index of d's green phase whose protected straight movement comes from neighbour u."""
    sig = env.signals[d]
    for i, moves in enumerate(sig.phase_movements):
        for a, b in moves:
            if a.endswith("_1") and env.conn.edge.getFromJunction(a.rsplit("_", 1)[0]) == u:
                return i
    return None


def offsets(env, shift: float = 0.0) -> list[float]:
    """shift > 0 moves the upstream timeline by `shift` s: the no-coordination null model."""
    out = []
    for d, slots in env.neighbours.items():
        for u in (j for j in slots.values() if j):
            pd = through_phase_from(env, d, u)
            # u's through phase in the same travel direction serves traffic arriving from u's own
            # opposite neighbour, i.e. the phase at u that also sends cars towards d
            pu = next((i for i, moves in enumerate(env.signals[u].phase_movements)
                       for a, b in moves if a.endswith("_1") and b.startswith(f"{u}--{d}")), None)
            if pd is None or pu is None:
                continue
            ups = [t + shift for t, i in env.signals[u].green_log if i == pu]
            for t, i in env.signals[d].green_log:
                if i != pd or t < 300:          # skip warm-up
                    continue
                prev = [x for x in ups if x <= t]
                if prev:
                    out.append(t - prev[-1])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/grid4x4.yaml")
    ap.add_argument("--scenario", default="peak")
    ap.add_argument("--controllers", nargs="+", required=True)
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--window", type=float, default=6.0)
    ap.add_argument("overrides", nargs="*")
    args = ap.parse_args()
    cfg = apply_overrides(scenario_cfg(load_config(args.config, args.overrides), args.scenario),
                          ["env.track_stops=true"])
    tt = float(cfg.network.spacing) / float(cfg.network.speed)

    print(f"{args.scenario}: link travel time ~{tt:.0f} s, window +-{args.window:.0f} s, {args.seeds} seeds\n")
    print(f"{'controller':<16}{'wave_share':>11}{'shuffled':>10}{'lift':>7}{'stops/veh':>11}{'avg_wait':>10}")
    rng = np.random.default_rng(0)
    for spec in args.controllers:
        offs, null, stops, waits = [], [], [], []
        for k in range(args.seeds):
            env = SumoEnv(cfg)
            m, _ = run_episode(env, make_controller(spec, cfg, scenario=args.scenario), seed=1000 + k)
            offs += offsets(env)
            for _ in range(20):
                null += offsets(env, shift=float(rng.uniform(0, 120)))
            stops.append(m["stops_per_veh"])
            waits.append(m["avg_wait"])
            env.close()
        share = float(np.mean(np.abs(np.array(offs) - tt) <= args.window))
        base = float(np.mean(np.abs(np.array(null) - tt) <= args.window))
        print(f"{label_of(spec):<16}{share:>11.2f}{base:>10.2f}{share / max(base, 1e-9):>7.2f}"
              f"{np.mean(stops):>11.2f}{np.mean(waits):>10.1f}")


if __name__ == "__main__":
    main()
