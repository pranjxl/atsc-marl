"""Run (and optionally watch) one controller for one episode.

    python scripts/run_controller.py --controller max_pressure env.gui=true
    python scripts/run_controller.py --controller webster --scenario rush
    python scripts/run_controller.py --controller random --episodes 3
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from atsc.config import load_config  # noqa: E402
from atsc.controllers.baselines import CONTROLLERS, make_controller  # noqa: E402
from atsc.env.sumo_env import SumoEnv  # noqa: E402
from atsc.evaluation import run_episode, scenario_cfg  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/single_intersection.yaml")
    ap.add_argument("--controller", default="max_pressure", choices=CONTROLLERS)
    ap.add_argument("--scenario", default="peak")
    ap.add_argument("--episodes", type=int, default=1)
    ap.add_argument("overrides", nargs="*")
    args = ap.parse_args()
    cfg = scenario_cfg(load_config(args.config), args.scenario)
    from atsc.config import apply_overrides
    cfg = apply_overrides(cfg, args.overrides)  # CLI wins over scenario route file

    env = SumoEnv(cfg)
    for ep in range(args.episodes):
        seed = cfg.seed + ep
        ctrl = make_controller(args.controller, cfg, scenario=args.scenario, seed=seed)
        m, _ = run_episode(env, ctrl, seed)
        print(f"{args.controller} | {args.scenario} | seed {seed} | " +
              " | ".join(f"{k}={v:.1f}" if isinstance(v, float) else f"{k}={v}" for k, v in m.items()))
        if hasattr(ctrl, "plan"):
            print("  webster greens (s):", [round(g, 1) for g in ctrl.plan["C"]], " cycle:", round(ctrl.cycle, 1))
    env.close()


if __name__ == "__main__":
    main()
