"""N x M grid of signalised intersections, generated from scratch.

    N0    N1          rows r = 0..R-1 (south -> north), cols c = 0..C-1 (west -> east)
    |     |           internal junctions  J{r}_{c}  (traffic lights)
W1-J1_0--J1_1-E1      boundary nodes      W{r} E{r} S{c} N{c}  (entries / exits)
    |     |
W0-J0_0--J0_1-E0      edge ids "<from>--<to>", lane ids "<edge>_<idx>"
    |     |
    S0    S1

Every junction gets 3 lanes per approach: 0 = right only, 1 = straight only, 2 = left only, so every
signal has the same 4 protected phases and the same 30-dim observation -> one shared network can
control all of them (parameter sharing).
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from xml.sax.saxutils import quoteattr

from atsc.utils.sumo_utils import binary


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def grid_layout(rows: int, cols: int, spacing: float, arm: float):
    nodes = {}
    for r in range(rows):
        for c in range(cols):
            nodes[f"J{r}_{c}"] = (c * spacing, r * spacing)
    for r in range(rows):
        nodes[f"W{r}"] = (-arm, r * spacing)
        nodes[f"E{r}"] = ((cols - 1) * spacing + arm, r * spacing)
    for c in range(cols):
        nodes[f"S{c}"] = (c * spacing, -arm)
        nodes[f"N{c}"] = (c * spacing, (rows - 1) * spacing + arm)

    links = []  # undirected neighbour pairs
    for r in range(rows):
        row = [f"W{r}"] + [f"J{r}_{c}" for c in range(cols)] + [f"E{r}"]
        links += list(zip(row, row[1:]))
    for c in range(cols):
        col = [f"S{c}"] + [f"J{r}_{c}" for r in range(rows)] + [f"N{c}"]
        links += list(zip(col, col[1:]))
    edges = [(a, b) for a, b in links] + [(b, a) for a, b in links]
    return nodes, edges


def _unit(nodes, a, b):
    (x1, y1), (x2, y2) = nodes[a], nodes[b]
    dx, dy = x2 - x1, y2 - y1
    n = max(abs(dx), abs(dy))
    return (round(dx / n), round(dy / n))


def build_grid(out_dir: str | Path, net_cfg: dict) -> Path:
    out = Path(out_dir)
    R, C = int(net_cfg["rows"]), int(net_cfg["cols"])
    S, A = float(net_cfg.get("spacing", 250)), float(net_cfg.get("arm_length", 250))
    speed = float(net_cfg.get("speed", 13.89))
    nodes, edges = grid_layout(R, C, S, A)

    nod = ["<nodes>"] + [
        f'  <node id="{n}" x="{x}" y="{y}" type="{"traffic_light" if n.startswith("J") else "priority"}"/>'
        for n, (x, y) in nodes.items()] + ["</nodes>"]
    edg = ["<edges>"] + [f'  <edge id="{a}--{b}" from="{a}" to="{b}" numLanes="3" speed="{speed}"/>'
                         for a, b in edges] + ["</edges>"]

    # dedicated turn lanes at every junction: lane0 right, lane1 straight, lane2 left
    cons = ["<connections>"]
    for j in (n for n in nodes if n.startswith("J")):
        ins = [a for a, b in edges if b == j]
        outs = [b for a, b in edges if a == j]
        for u in ins:
            dx, dy = _unit(nodes, u, j)
            target = {"straight": (dx, dy), "left": (-dy, dx), "right": (dy, -dx)}
            for lane, turn in ((0, "right"), (1, "straight"), (2, "left")):
                for v in outs:
                    if _unit(nodes, j, v) == target[turn]:
                        cons.append(f'  <connection from="{u}--{j}" to="{j}--{v}" fromLane="{lane}" toLane="{lane}"/>')
    cons.append("</connections>")

    _write(out / "grid.nod.xml", "\n".join(nod))
    _write(out / "grid.edg.xml", "\n".join(edg))
    _write(out / "grid.con.xml", "\n".join(cons))
    net = out / "grid.net.xml"
    subprocess.run([
        binary("netconvert"),
        "--node-files", str(out / "grid.nod.xml"), "--edge-files", str(out / "grid.edg.xml"),
        "--connection-files", str(out / "grid.con.xml"), "--output-file", str(net),
        "--no-turnarounds", "true", "--tls.default-type", "static",
        "--tls.yellow.time", str(net_cfg.get("yellow_time", 3)),
        "--tls.green.time", str(net_cfg.get("default_green", 30)),
        "--tls.left-green.time", str(net_cfg.get("left_green", 10)),
        "--no-warnings", "true",
    ], check=True, capture_output=True, text=True)
    return net


def build_grid_routes(out_dir: str | Path, net_cfg: dict, demand_cfg: dict, name: str) -> Path:
    """Random arrivals from every boundary entry to boundary exits.

    demand_cfg:
      ns_vph / ew_vph : vehicles/hour entering on each N/S (resp. W/E) boundary road
      side_scale      : optional {N: 1.5, ...} multiplier per entry side (directional peaks)
      p_straight      : share going straight through the grid; the rest spread over the exits on the
                        other two sides (never back out the side they came in)
      profile         : [[begin, end, multiplier], ...]
      emergency_per_hour : ambulances per hour over the whole grid (Phase 5), random entry -> straight exit.
                           They obey signals (no blue-light device), so they only get through faster
                           if the controller pre-empts for them.
    SUMO routes each flow along the fastest path at insertion.
    """
    out = Path(out_dir)
    R, C = int(net_cfg["rows"]), int(net_cfg["cols"])
    entries = ([(f"W{r}", f"W{r}--J{r}_0", "W", f"J{r}_{C - 1}--E{r}") for r in range(R)] +
               [(f"E{r}", f"E{r}--J{r}_{C - 1}", "E", f"J{r}_0--W{r}") for r in range(R)] +
               [(f"S{c}", f"S{c}--J0_{c}", "S", f"J{R - 1}_{c}--N{c}") for c in range(C)] +
               [(f"N{c}", f"N{c}--J{R - 1}_{c}", "N", f"J0_{c}--S{c}") for c in range(C)])
    exits = {"W": [f"J{r}_0--W{r}" for r in range(R)], "E": [f"J{r}_{C - 1}--E{r}" for r in range(R)],
             "S": [f"J0_{c}--S{c}" for c in range(C)], "N": [f"J{R - 1}_{c}--N{c}" for c in range(C)]}
    p_straight = float(demand_cfg.get("p_straight", 0.6))
    side_scale = demand_cfg.get("side_scale", {}) or {}
    profile = demand_cfg.get("profile", [[0, 3600, 1.0]])

    flows = []
    for k, (begin, end, mult) in enumerate(profile):
        for node, entry, side, straight_exit in entries:
            base = float(demand_cfg["ns_vph"] if side in "NS" else demand_cfg["ew_vph"])
            vph = base * float(side_scale.get(side, 1.0)) * float(mult)
            others = [e for s, es in exits.items() if s != side for e in es if e != straight_exit]
            ods = [(straight_exit, p_straight)] + [(e, (1 - p_straight) / len(others)) for e in others]
            for dest, p in ods:
                prob = min(vph * p / 3600.0, 1.0)
                if prob <= 0:
                    continue
                fid = f"{node}_{dest.split('--')[1]}_{k}"
                flows.append((float(begin), f'  <flow id={quoteattr(fid)} type="car" begin="{begin}" end="{end}" '
                                            f'probability="{prob:.5f}" from="{entry}" to="{dest}" '
                                            f'departLane="best" departSpeed="max"/>'))
    ev = float(demand_cfg.get("emergency_per_hour", 0) or 0)
    if ev > 0:
        prob = ev / 3600.0 / len(entries)
        for node, entry, side, straight_exit in entries:
            flows.append((0.0, f'  <flow id="EV_{node}" type="ambulance" begin="0" end="3600" '
                               f'probability="{prob:.6f}" from="{entry}" to="{straight_exit}" '
                               f'departLane="best" departSpeed="max"/>'))
    flows.sort(key=lambda t: t[0])
    lines = ["<routes>",
             '  <vType id="car" accel="2.6" decel="4.5" sigma="0.5" length="5" minGap="2.5" maxSpeed="13.89"/>',
             '  <vType id="ambulance" vClass="emergency" accel="3.0" decel="5.0" sigma="0.2" length="6.5" '
             'minGap="2.5" maxSpeed="16.7" guiShape="emergency" color="1,0,0"/>']
    lines += [f for _, f in flows] + ["</routes>"]
    rou = out / f"{name}.rou.xml"
    _write(rou, "\n".join(lines))
    return rou
