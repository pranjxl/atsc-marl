"""Phase 2 reward-design ablation: same algorithm, same budget, different rewards.

    python scripts/reward_ablation.py --algo ppo
    python scripts/reward_ablation.py --algo ppo --rewards diff_waiting_time queue --workers 3 train.episodes=100

Trains one agent per reward (in parallel), then evaluates every best checkpoint next to the
baselines on the evaluation seeds. Writes runs/ablation_<algo>_<time>/results.md.
"""
import argparse
import multiprocessing as mp
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from atsc.config import Config, apply_overrides, load_config  # noqa: E402
from atsc.evaluation import evaluate, markdown_table, paired_comparison, summarize  # noqa: E402

REWARDS = ["diff_waiting_time", "queue", "pressure"]


def _train(job):
    cfg_dict, algo, reward, out = job
    from atsc.training import train
    cfg = apply_overrides(Config(cfg_dict), [f"signal.reward={reward}"])
    return reward, str(train(cfg, algo, Path(out), log=lambda m: print(f"[{reward}] {m}", flush=True)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/single_intersection.yaml")
    ap.add_argument("--algo", choices=["dqn", "ppo"], default="ppo")
    ap.add_argument("--rewards", nargs="*", default=REWARDS)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--seeds", type=int, default=None, help="eval seeds (default cfg.eval.seeds)")
    ap.add_argument("overrides", nargs="*")
    args = ap.parse_intermixed_args()
    cfg = load_config(args.config, args.overrides)

    root = Path(cfg.run_dir) / f"ablation_{args.algo}_{time.strftime('%Y%m%d_%H%M%S')}"
    jobs = [(cfg.to_dict(), args.algo, r, str(root / r)) for r in args.rewards]
    with mp.get_context("spawn").Pool(min(args.workers, len(jobs))) as pool:
        ckpts = dict(pool.map(_train, jobs))

    specs = ["fixed_time", "actuated", "max_pressure"] + [f"{args.algo}_{r}={p}" for r, p in ckpts.items()]
    n = args.seeds or cfg.eval.seeds
    seeds = [cfg.eval.seed_offset + i for i in range(n)]
    rows, _ = evaluate(cfg, specs, list(cfg.eval.scenarios), seeds, workers=int(cfg.eval.workers))
    labels = [s.split("=")[0] for s in specs]
    text = (f"# Reward ablation ({args.algo}, {cfg.train.episodes} episodes each)\n\n"
            + markdown_table(summarize(rows), labels)
            + "\n\n## Paired comparison (same seeds)\n\n" + paired_comparison(rows))
    (root / "results.md").write_text(text, encoding="utf-8")
    print(text)
    print(f"saved -> {root}")


if __name__ == "__main__":
    main()
