"""Record episodes for the replay dashboard (dashboard/index.html).

    python scripts/record_trace.py                        # the default scenes below
    python scripts/record_trace.py --scene grid4x4_peak   # one scene

Each scene runs several controllers on the SAME seed and writes dashboard/data/<scene>.json with:
  * the road network (edge shapes and widths) and the stop line of every signalised lane
  * a replay window: every vehicle's position, heading and current stop time, and every signal
    lane's colour, once per simulated second
  * whole-episode time series (vehicles in network, queue, mean wait, arrivals) and final metrics
The dashboard fetches these files, so serve the folder:  python -m http.server -d dashboard 8000
"""
import argparse
import base64
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from atsc.config import apply_overrides, load_config  # noqa: E402
from atsc.controllers.baselines import make_controller  # noqa: E402
from atsc.env.sumo_env import SumoEnv  # noqa: E402
from atsc.evaluation import split_shield, scenario_cfg  # noqa: E402
from atsc.utils.sumo_utils import ensure_tools_on_path  # noqa: E402

ensure_tools_on_path()
import sumolib  # noqa: E402

SCENES = {
    "grid4x4_peak": dict(
        title="4×4 grid, peak hour", config="configs/safety4x4.yaml", scenario="peak", seed=1000,
        window=[1200, 1650],
        controllers=[("actuated+shield", "Actuated"), ("max_pressure+shield", "Max-pressure"),
                     ("rl=checkpoints/phase5/s_shield_lag.pt+shield", "RL (shield + Lagrangian)")]),
    "cologne8_real": dict(
        title="Cologne corridor, recorded demand", config="configs/real_cologne8.yaml", scenario="real",
        seed=1000, window=[1200, 1650],
        controllers=[("native", "Deployed plan"), ("actuated+shield", "Actuated"),
                     ("rl=checkpoints/phase6/p6_cologne8.pt+shield", "RL (trained here)")]),
}
SERIES_EVERY = 5   # s between points of the whole-episode time series


def b64(arr: np.ndarray) -> str:
    return base64.b64encode(arr.astype("<i2").tobytes()).decode()


def network_geometry(net_file: str):
    net = sumolib.net.readNet(net_file, withInternal=False)
    (x0, y0, x1, y1) = net.getBoundary()
    edges = []
    for e in net.getEdges():
        if e.getFunction() == "internal" or not e.allows("passenger"):
            continue
        shape = e.getShape()
        width = sum(l.getWidth() for l in e.getLanes())
        edges.append({"w": round(width, 1), "p": [round(v, 1) for xy in shape for v in xy]})
    return [x0, y0, x1, y1], edges, net


def signal_lanes(env, net):
    """Stop-line point of every signalised approach lane, grouped per signal (stable order)."""
    out = []
    for tid, sig in env.signals.items():
        for ln in sig.lanes:
            shape = net.getLane(ln).getShape()
            (ax, ay), (bx, by) = shape[-2], shape[-1]
            idx = [k for k, l in enumerate(sig.links) if l and l[0] == ln]
            out.append({"tls": tid, "lane": ln, "x": round(bx, 1), "y": round(by, 1),
                        "dx": round(bx - ax, 2), "dy": round(by - ay, 2), "links": idx})
    return out


def lane_colour(state: str, idx) -> str:
    cs = [state[k] for k in idx if k < len(state)]
    if any(c in "Gg" for c in cs):
        return "G"
    if any(c in "yY" for c in cs):
        return "y"
    return "r"


def record(scene: str, spec: dict) -> Path:
    cfg = scenario_cfg(load_config(ROOT / spec["config"]), spec["scenario"])
    bounds, edges, net = network_geometry(cfg.env.net_file)
    x0, y0 = bounds[0], bounds[1]
    data = {"id": scene, "title": spec["title"], "bounds": bounds, "edges": edges,
            "window": spec["window"], "series_every": SERIES_EVERY, "controllers": []}
    for cspec, label in spec["controllers"]:
        name, shield = split_shield(cspec)
        c = cfg.copy()
        if shield:
            c = apply_overrides(c, ["signal.shield.enabled=true"])
            if isinstance(shield, list):
                c = apply_overrides(c, [f"signal.shield.rules=[{','.join(shield)}]"])
        env = SumoEnv(c)
        ctrl = make_controller(name, c, scenario=spec["scenario"], seed=spec["seed"])
        obs, _ = env.reset(seed=spec["seed"])
        ctrl.reset(env)
        if "stops" not in data:
            data["stops"] = signal_lanes(env, net)
        stops = data["stops"]
        begin = env.begin
        w0, w1 = spec["window"]
        frames, sig_frames, series = [], [], {"t": [], "veh": [], "queue": [], "wait": [], "arrived": []}
        arrived = [0]

        def tick(e, t):
            rel = int(round(t - begin))
            arrived[0] += len(e.conn.simulation.getArrivedIDList())
            v = e.conn.vehicle
            if rel % SERIES_EVERY == 0:
                ids = v.getIDList()
                series["t"].append(rel)
                series["veh"].append(len(ids))
                series["queue"].append(int(sum(s.total_queue() for s in e.signals.values())))
                series["wait"].append(round(float(np.mean([e._wait.get(i, 0.0) for i in ids])) if ids else 0.0, 1))
                series["arrived"].append(arrived[0])
            if w0 <= rel < w1:
                ids = v.getIDList()
                rec = [len(ids)]
                for i in ids:
                    x, y = v.getPosition(i)
                    rec += [int((x - x0) * 2), int((y - y0) * 2), int(v.getAngle(i)) % 360,
                            int(min(v.getWaitingTime(i), 999))]
                frames.append(np.array(rec))
                states = {tid: e.conn.trafficlight.getRedYellowGreenState(tid) for tid in e.signals}
                sig_frames.append("".join(lane_colour(states[s["tls"]], s["links"]) for s in stops))

        env.on_tick = tick
        info = {}
        while env.agents:
            obs, _, _, _, info = env.step(ctrl.act(env, obs))
        m = next(iter(info.values()))["episode"]
        env.close()
        keep = ["avg_wait", "p95_wait", "max_wait", "avg_travel_time", "throughput", "teleports",
                "v_all_red", "v_ped", "v_max_red", "ev_avg_wait"]
        data["controllers"].append({
            "label": label, "spec": cspec,
            "metrics": {k: round(float(m[k]), 1) for k in keep if k in m},
            "series": series,
            "frames": b64(np.concatenate(frames)) if frames else "",
            "signals": sig_frames,
        })
        print(f"  {scene:15} {label:26} avg_wait={m['avg_wait']:.1f}s  frames={len(frames)}")
    out = ROOT / "dashboard" / "data" / f"{scene}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"  -> {out} ({out.stat().st_size // 1024} KB)")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scene", choices=list(SCENES), action="append")
    args = ap.parse_args()
    for s in args.scene or list(SCENES):
        record(s, SCENES[s])


if __name__ == "__main__":
    main()
