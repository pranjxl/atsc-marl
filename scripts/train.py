"""Train an RL signal controller (Phase 2: single intersection).

    python scripts/train.py --algo dqn
    python scripts/train.py --algo ppo train.episodes=200
    python scripts/train.py --algo ppo signal.reward=queue           # reward ablation
    python scripts/train.py --config configs/grid4x4.yaml --algo mappo signal.neighbor_reward_weight=0.5
    python scripts/train.py --algo dqn train.tensorboard=true        # then: tensorboard --logdir runs

Writes runs/<algo>_<reward>_<time>/: best.pt (best validation score), last.pt, train_log.csv,
val_log.csv, config.yaml. Evaluate afterwards with:
    python scripts/evaluate.py --controllers actuated max_pressure dqn=runs/<dir>/best.pt
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from atsc.config import load_config  # noqa: E402
from atsc.training import train  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/single_intersection.yaml")
    ap.add_argument("--algo", choices=["dqn", "ppo", "mappo"], required=True)
    ap.add_argument("--name", default=None, help="run folder name (default: algo_reward_time)")
    ap.add_argument("overrides", nargs="*")
    args = ap.parse_intermixed_args()  # overrides may sit before or after --name / --algo
    cfg = load_config(args.config, args.overrides)
    name = args.name or f"{args.algo}_{cfg.signal.reward}_{time.strftime('%Y%m%d_%H%M%S')}"
    best = train(cfg, args.algo, Path(cfg.run_dir) / name)
    print(f"best checkpoint -> {best}")


if __name__ == "__main__":
    main()
