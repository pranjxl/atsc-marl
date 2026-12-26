"""Learning curves: validation average wait vs. training episode, one panel per scenario.

    python scripts/plot_training.py ppo=runs/ppo_wait_400 dqn=runs/dqn_wait_400
    python scripts/plot_training.py "PPO queue=runs/ppo_queue_400" --out docs/curves.png

Up to 3 runs per figure. The dashed gray line is the best baseline (actuated or max-pressure),
run on the SAME validation seed, so the comparison is like-for-like.
"""
import argparse
import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from atsc.config import load_config  # noqa: E402
from atsc.controllers.baselines import make_controller  # noqa: E402
from atsc.env.sumo_env import SumoEnv  # noqa: E402
from atsc.evaluation import run_episode, scenario_cfg  # noqa: E402

SERIES = ["#257de0", "#f47230", "#00b894"]  # validated categorical slots 1-3 (light surface)
TEXT, TEXT2, GRID, REF = "#191919", "#666666", "#e6e6e6", "#8c8c8c"


def read_val(run_dir: Path):
    with open(run_dir / "val_log.csv") as f:
        rows = list(csv.DictReader(f))
    return [int(r["episode"]) for r in rows], rows


def best_baseline(cfg, scenario, seed):
    best = None
    for name in ("actuated", "max_pressure"):
        env = SumoEnv(scenario_cfg(cfg, scenario))
        m, _ = run_episode(env, make_controller(name, cfg, scenario=scenario), seed)
        env.close()
        if best is None or m["avg_wait"] < best[1]:
            best = (name, m["avg_wait"])
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+", help="label=run_dir (max 3)")
    ap.add_argument("--config", default="configs/single_intersection.yaml")
    ap.add_argument("--out", default="docs/learning_curves.png")
    args = ap.parse_args()
    if len(args.runs) > 3:
        raise SystemExit("max 3 runs per figure (colour-blind-safe limit) - make two figures")
    runs = [r.split("=", 1) for r in args.runs]

    cfg = load_config(Path(runs[0][1]) / "config.yaml") if (Path(runs[0][1]) / "config.yaml").exists() \
        else load_config(args.config)
    scenarios, val_seed = list(cfg.train.scenarios), int(cfg.train.val_seed)

    plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2,
                         "xtick.color": TEXT2, "ytick.color": TEXT2})
    fig, axes = plt.subplots(1, len(scenarios), figsize=(4.2 * len(scenarios), 3.6), sharex=True)
    for ax, sc in zip(axes, scenarios):
        top = 0
        for (label, d), color in zip(runs, SERIES):
            eps, rows = read_val(Path(d))
            ys = [float(r[f"{sc}_avg_wait"]) for r in rows]
            ax.plot(eps, ys, color=color, lw=2, label=label, solid_capstyle="round")
            top = max(top, sorted(ys)[int(len(ys) * 0.8)])  # clip early random-policy spikes
        name, ref = best_baseline(cfg, sc, val_seed)
        ax.axhline(ref, color=REF, lw=1.5, ls=(0, (4, 3)))
        ax.annotate(f"best baseline ({name}) {ref:.1f} s", (0.02, ref), xycoords=("axes fraction", "data"),
                    xytext=(0, -5), textcoords="offset points", color=TEXT2, fontsize=8.5, va="top")
        ax.set_ylim(0, max(top, ref) * 1.25)
        ax.set_title(sc, color=TEXT, fontsize=11, loc="left")
        ax.set_xlabel("training episode")
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.margins(x=0.02)
    axes[0].set_ylabel("avg wait per vehicle (s)")
    fig.suptitle(f"Validation seed {val_seed}, greedy policy", x=0.01, ha="left", color=TEXT2, fontsize=9)
    axes[0].legend(frameon=False, loc="upper right", labelcolor=TEXT)
    fig.tight_layout()
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out, dpi=150)
    print(f"saved -> {args.out}")


if __name__ == "__main__":
    main()
