"""Phase 0 deliverable: drive the intersection from Python with a random policy.

    python scripts/run_random.py                      # headless, prints metrics
    python scripts/run_random.py env.gui=true         # watch it in sumo-gui
    python scripts/run_random.py env.route_file=nets/single/off_peak.rou.xml
"""
import argparse
import csv
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from atsc.config import load_config, save_config  # noqa: E402
from atsc.env.sumo_env import SumoEnv  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/single_intersection.yaml")
    ap.add_argument("--episodes", type=int, default=1)
    ap.add_argument("overrides", nargs="*")
    args = ap.parse_args()
    cfg = load_config(args.config, args.overrides)

    if not Path(cfg.env.net_file).exists():
        raise SystemExit("Network not found - run `python scripts/build_network.py` first.")

    run_dir = Path(cfg.run_dir) / f"random_{time.strftime('%Y%m%d_%H%M%S')}"
    save_config(cfg, run_dir / "config.yaml")

    env = SumoEnv(cfg)
    rng = np.random.default_rng(cfg.seed)
    print(f"agents: {env.possible_agents}  obs_dims: {env.obs_dims}  n_actions: {env.n_actions}")

    rows = []
    for ep in range(args.episodes):
        t0 = time.time()
        obs, _ = env.reset(seed=cfg.seed + ep)
        ep_return = {a: 0.0 for a in env.possible_agents}
        decisions = 0
        while env.agents:
            actions = {a: int(rng.integers(env.n_actions[a])) for a in obs}
            obs, rew, term, trunc, info = env.step(actions)
            for a, r in rew.items():
                ep_return[a] += r
            decisions += len(actions)
        m = next(iter(info.values()))["episode"]
        m.update(episode=ep, decisions=decisions, wall_s=round(time.time() - t0, 1),
                 ret=round(sum(ep_return.values()), 2))
        rows.append(m)
        print(" | ".join(f"{k}={v:.2f}" if isinstance(v, float) else f"{k}={v}" for k, v in m.items()))
    env.close()

    with open(run_dir / "metrics.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"saved -> {run_dir}")


if __name__ == "__main__":
    main()
