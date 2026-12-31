"""Evaluation harness: run any controller on any scenario over many seeds, in parallel.

The same `run_episode` will evaluate RL agents from Phase 2 onwards (anything with reset/act).
"""
from __future__ import annotations

import multiprocessing as mp
import time
from pathlib import Path

import numpy as np

from atsc.config import Config, apply_overrides

METRICS = ["avg_wait", "p95_wait", "max_wait", "avg_travel_time", "avg_queue",
           "throughput", "teleports", "backlog"]
SAFETY = ["v_all_red", "v_ped", "v_max_red", "spill_lanes", "long_wait_pct", "teleports",
          "interventions", "ev_avg_wait"]
LOWER_IS_BETTER = {"avg_wait", "p95_wait", "max_wait", "avg_travel_time", "avg_queue",
                   "teleports", "backlog", *SAFETY}


SHIELD_SUFFIXES = {"+shield": None,                              # every rule in the config
                   "+timing": ["all_red", "ped", "preempt"]}      # timing rules only (soft ones left to RL)


def split_shield(spec: str):
    """'x+shield' -> ('x', 'full'); 'x+timing' -> ('x', [rules]); 'x' -> ('x', False)."""
    for suf, rules in SHIELD_SUFFIXES.items():
        if spec.endswith(suf):
            return spec[:-len(suf)], (rules if rules is not None else True)
    return spec, False


def label_of(spec: str) -> str:
    """'ppo=runs/x/best.pt' -> 'ppo'; 'ppo=x.pt+shield' -> 'ppo+shield'; baseline names unchanged."""
    base, _ = split_shield(spec)
    suffix = spec[len(base):]
    return (base.split("=", 1)[0] if "=" in base else base) + suffix


def scenario_cfg(cfg: Config, scenario: str) -> Config:
    """Point the env at a scenario: by default <network.out_dir>/<scenario>.rou.xml; a scenario entry
    may instead give its own `route_file` and/or a demand `scale` (real networks)."""
    c = cfg.copy()
    sc = (cfg.get("demand", {}).get("scenarios", {}) or {}).get(scenario, {}) or {}
    route = Path(sc.get("route_file") or Path(cfg.network.out_dir) / f"{scenario}.rou.xml")
    ov = [f"env.route_file={route.as_posix()}"]
    if "scale" in sc:
        ov.append(f"env.scale={sc['scale']}")
    return apply_overrides(c, ov)


def run_episode(env, controller, seed: int) -> tuple[dict, list[float]]:
    obs, _ = env.reset(seed=seed)
    controller.reset(env)
    info = {}
    while env.agents:
        obs, _, _, _, info = env.step(controller.act(env, obs))
    return next(iter(info.values()))["episode"], env.queue_timeseries()


def _worker(job):
    # imported here so each process gets its own libsumo instance
    import torch

    from atsc.controllers.baselines import make_controller
    from atsc.env.sumo_env import SumoEnv

    torch.set_num_threads(1)

    cfg_dict, spec, scenario, seed = job
    name, shield = split_shield(spec)
    cfg = scenario_cfg(Config(cfg_dict), scenario)
    if shield:
        cfg = apply_overrides(cfg, ["signal.shield.enabled=true"])
        if isinstance(shield, list):
            cfg = apply_overrides(cfg, [f"signal.shield.rules=[{','.join(shield)}]"])
    env = SumoEnv(cfg)
    ctrl = make_controller(name, cfg, scenario=scenario, seed=seed)
    t0 = time.time()
    m, ts = run_episode(env, ctrl, seed)
    env.close()
    m.update(controller=label_of(spec), scenario=scenario, seed=seed, wall_s=round(time.time() - t0, 2))
    return m, ts


def evaluate(cfg: Config, controllers, scenarios, seeds, workers: int = 1, progress=print):
    jobs = [(cfg.to_dict(), c, s, sd) for s in scenarios for c in controllers for sd in seeds]
    rows, series = [], {}
    if workers > 1:
        ctx = mp.get_context("spawn")  # spawn: safe on Windows and with libsumo
        with ctx.Pool(workers) as pool:
            results = pool.imap_unordered(_worker, jobs)
            for k, (m, ts) in enumerate(results, 1):
                rows.append(m)
                series[(m["controller"], m["scenario"], m["seed"])] = ts
                progress(f"[{k}/{len(jobs)}] {m['scenario']:>9} {m['controller']:<13} seed={m['seed']} "
                         f"avg_wait={m['avg_wait']:.1f}")
    else:
        for k, job in enumerate(jobs, 1):
            m, ts = _worker(job)
            rows.append(m)
            series[(m["controller"], m["scenario"], m["seed"])] = ts
            progress(f"[{k}/{len(jobs)}] {m['scenario']:>9} {m['controller']:<13} seed={m['seed']} "
                     f"avg_wait={m['avg_wait']:.1f}")
    return rows, series


def summarize(rows: list[dict]) -> list[dict]:
    out = []
    keys = sorted({(r["scenario"], r["controller"]) for r in rows},
                  key=lambda k: (k[0], [r["controller"] for r in rows].index(k[1])))
    for sc, ctl in keys:
        sel = [r for r in rows if r["scenario"] == sc and r["controller"] == ctl]
        row = {"scenario": sc, "controller": ctl, "episodes": len(sel)}
        for m in METRICS + [k for k in SAFETY if k in sel[0] and k not in METRICS]:
            v = np.array([r[m] for r in sel], dtype=float)
            row[m] = float(v.mean())
            row[m + "_std"] = float(v.std(ddof=1)) if len(v) > 1 else 0.0
        out.append(row)
    return out


def markdown_table(summary: list[dict], controller_order: list[str]) -> str:
    cols = ["avg_wait", "p95_wait", "max_wait", "avg_travel_time", "avg_queue", "throughput", "teleports"]
    heads = ["Avg wait (s)", "P95 wait (s)", "Max wait (s)", "Avg travel (s)", "Avg queue (veh)",
             "Throughput", "Teleports"]
    lines = []
    for sc in dict.fromkeys(r["scenario"] for r in summary):
        rows = sorted([r for r in summary if r["scenario"] == sc],
                      key=lambda r: controller_order.index(r["controller"]))
        best = {}
        for c in cols:
            vals = [r[c] for r in rows if r["controller"] != "random"]
            best[c] = min(vals) if c in LOWER_IS_BETTER else max(vals)
        lines += [f"**{sc}** ({rows[0]['episodes']} seeds, mean ± std)", "",
                  "| Controller | " + " | ".join(heads) + " |",
                  "|---|" + "---|" * len(cols)]
        for r in rows:
            cells = []
            for c in cols:
                txt = f"{r[c]:.0f}" if c in ("throughput", "teleports") else f"{r[c]:.1f}"
                txt += f" ± {r[c + '_std']:.0f}" if c in ("throughput", "teleports") else f" ± {r[c + '_std']:.1f}"
                if r["controller"] != "random" and np.isclose(r[c], best[c]):
                    txt = f"**{txt}**"
                cells.append(txt)
            lines.append(f"| {r['controller']} | " + " | ".join(cells) + " |")
        lines.append("")
    return "\n".join(lines)


# ------------------------------------------------------------------ paired comparison
# two-sided 95% Student-t critical values by degrees of freedom
_T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262,
        10: 2.228, 12: 2.179, 15: 2.131, 20: 2.086, 25: 2.060, 30: 2.042}


def _t95(df: int) -> float:
    if df in _T95:
        return _T95[df]
    keys = [k for k in _T95 if k <= df]
    return _T95[max(keys)] if keys else _T95[1]


def paired_comparison(rows: list[dict], metrics=("avg_wait", "p95_wait"), baselines=None,
                      reference: str | None = None) -> str:
    """Compare every controller to the best baseline of each scenario on the *same* seeds.

    Same seed = same arrivals, so the per-seed difference removes most of the traffic noise.
    A difference counts only if its 95% confidence interval excludes zero.
    """
    from atsc.controllers.baselines import CONTROLLERS
    baselines = set(baselines or CONTROLLERS) - {"random"}
    lines = []
    for sc in dict.fromkeys(r["scenario"] for r in rows):
        sel = [r for r in rows if r["scenario"] == sc]
        ctrls = list(dict.fromkeys(r["controller"] for r in sel))
        base = [c for c in ctrls if split_shield(c)[0] in baselines]   # 'actuated+shield' counts too
        if reference is None and not base:
            continue
        mean_of = lambda c: np.mean([r["avg_wait"] for r in sel if r["controller"] == c])  # noqa: E731
        ref = reference if reference in ctrls else min(base, key=mean_of)
        ref_by_seed = {r["seed"]: r for r in sel if r["controller"] == ref}
        what = "reference" if reference else "reference: best baseline"
        lines += [f"**{sc}** - {what} `{ref}`; negative = better than reference", "",
                  "| Controller | " + " | ".join(f"Δ {m}{' (s)' if m.endswith('wait') or m.endswith('time') else ''} [95% CI]" for m in metrics) + " | Verdict |",
                  "|---|" + "---|" * (len(metrics) + 1)]
        for c in ctrls:
            if c == ref or c == "random":
                continue
            cells, verdicts = [], []
            for m in metrics:
                d = np.array([r[m] - ref_by_seed[r["seed"]][m] for r in sel
                              if r["controller"] == c and r["seed"] in ref_by_seed])
                mu = d.mean()
                half = _t95(len(d) - 1) * d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else float("inf")
                cells.append(f"{mu:+.1f} [{mu - half:+.1f}, {mu + half:+.1f}]")
                verdicts.append("better" if mu + half < 0 else "worse" if mu - half > 0 else "tie")
            lines.append(f"| {c} | " + " | ".join(cells) + " | " +
                         ", ".join(f"{m}: {v}" for m, v in zip(metrics, verdicts)) + " |")
        lines.append("")
    return "\n".join(lines)


def safety_table(summary: list[dict], controller_order: list[str]) -> str:
    """Constraint violations per episode (mean over seeds) next to the efficiency they cost."""
    cols = [("avg_wait", "Avg wait (s)", 1), ("v_all_red", "No all-red", 0), ("v_ped", "Ped cut short", 0),
            ("v_max_red", "Max-red >90 s", 0), ("spill_lanes", "Spilled links (avg)", 2),
            ("teleports", "Teleports", 1), ("long_wait_pct", "Waits >120 s (%)", 1),
            ("ev_avg_wait", "Ambulance wait (s)", 1), ("interventions", "Shield overrides", 0)]
    lines = []
    for sc in dict.fromkeys(r["scenario"] for r in summary):
        rows = sorted([r for r in summary if r["scenario"] == sc],
                      key=lambda r: controller_order.index(r["controller"]) if r["controller"] in controller_order else 99)
        if "v_max_red" not in rows[0]:
            continue
        lines += [f"**{sc}** - violations per 1 h episode, mean of {rows[0]['episodes']} seeds", "",
                  "| Controller | " + " | ".join(h for _, h, _ in cols) + " |", "|---|" + "---|" * len(cols)]
        for r in rows:
            lines.append(f"| {r['controller']} | " + " | ".join(f"{r[k]:.{d}f}" for k, _, d in cols) + " |")
        lines.append("")
    return "\n".join(lines)
