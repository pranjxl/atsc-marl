"""Phase 1 deliverable: the baseline results table.

    python scripts/evaluate.py                                    # everything in cfg.eval
    python scripts/evaluate.py --controllers fixed_time max_pressure --scenarios rush --seeds 5
    python scripts/evaluate.py eval.workers=8                     # use more CPU cores
    python scripts/evaluate.py --controllers actuated max_pressure ppo=runs/ppo_x/best.pt

Writes runs/eval_<time>/: episodes.csv (one row per episode), summary.csv, results.md,
queue_timeseries.csv (first seed of each controller/scenario) and the config used.
"""
import argparse
import csv
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from atsc.config import load_config, save_config  # noqa: E402
from atsc.evaluation import (evaluate, label_of, markdown_table, paired_comparison, safety_table,  # noqa: E402
                             scenario_cfg, summarize)


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/single_intersection.yaml")
    ap.add_argument("--controllers", nargs="*")
    ap.add_argument("--scenarios", nargs="*")
    ap.add_argument("--seeds", type=int)
    ap.add_argument("--reference", default=None, help="label to compare against (default: best baseline)")
    ap.add_argument("overrides", nargs="*")
    args = ap.parse_args()
    # `--controllers a b key.sub=v` would swallow the override: move config-looking tokens back
    raw = load_config(args.config)
    is_override = lambda t: "=" in t and ("." in t.split("=")[0] or t.split("=")[0] in raw)  # noqa: E731
    for name in ("controllers", "scenarios"):
        vals = getattr(args, name) or []
        args.overrides += [t for t in vals if is_override(t)]
        setattr(args, name, [t for t in vals if not is_override(t)] or None)
    cfg = load_config(args.config, args.overrides)

    controllers = args.controllers or cfg.eval.controllers
    scenarios = args.scenarios or cfg.eval.scenarios
    n = args.seeds or cfg.eval.seeds
    seeds = [cfg.eval.seed_offset + i for i in range(n)]
    for sc in scenarios:
        if not Path(scenario_cfg(cfg, sc).env.route_file).exists():
            raise SystemExit(f"Missing routes for '{sc}' - run `python scripts/build_network.py` first "
                             "(real networks: scripts/fetch_resco.py / fetch_osm.py).")

    out = Path(cfg.run_dir) / f"eval_{time.strftime('%Y%m%d_%H%M%S')}"
    out.mkdir(parents=True, exist_ok=True)
    save_config(cfg, out / "config.yaml")

    t0 = time.time()
    rows, series = evaluate(cfg, controllers, scenarios, seeds, workers=int(cfg.eval.workers))
    print(f"\n{len(rows)} episodes in {time.time() - t0:.0f} s\n")

    summary = summarize(rows)
    write_csv(out / "episodes.csv", rows)
    write_csv(out / "summary.csv", summary)
    labels = [label_of(c) for c in controllers]
    table = markdown_table(summary, labels)
    paired = paired_comparison(rows, reference=args.reference)
    safety = safety_table(summary, labels)
    (out / "results.md").write_text(table + "\n\n## Paired comparison (same seeds)\n\n" + paired +
                                    ("\n\n## Safety\n\n" + safety if safety else ""), encoding="utf-8")

    # queue time series for the first seed (used later by plots / dashboard)
    keys = [(c, s, seeds[0]) for s in scenarios for c in labels]
    length = max(len(series[k]) for k in keys)
    ts_rows = [{"t": t, **{f"{s}/{c}": (series[(c, s, sd)][t] if t < len(series[(c, s, sd)]) else "")
                           for c, s, sd in keys}} for t in range(length)]
    write_csv(out / "queue_timeseries.csv", ts_rows)

    print(table)
    print("Paired comparison (same seeds)\n")
    print(paired)
    if safety:
        print("Safety\n")
        print(safety)
    print(f"saved -> {out}")


if __name__ == "__main__":
    main()
