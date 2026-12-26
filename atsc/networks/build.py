"""Generate SUMO networks and demand from scratch (no downloaded scenario files).

Phase 0/1 network: a single 4-way signalised intersection.

        N
        |
   W ---C--- E        every arm: `lanes` lanes each way, `arm_length` metres
        |
        S

Edge ids are "<from>2<to>", e.g. N2C (incoming from north), C2E (outgoing to east).
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from xml.sax.saxutils import quoteattr

from atsc.utils.sumo_utils import binary

ARMS = {"N": (0, 1), "E": (1, 0), "S": (0, -1), "W": (-1, 0)}
# turn targets for a vehicle arriving from arm X: (straight, left, right)
# (right-hand traffic: coming from N heading south; left turn goes to E, right turn to W)
TURNS = {
    "N": {"straight": "S", "left": "E", "right": "W"},
    "S": {"straight": "N", "left": "W", "right": "E"},
    "E": {"straight": "W", "left": "S", "right": "N"},
    "W": {"straight": "E", "left": "N", "right": "S"},
}


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build_single_intersection(out_dir: str | Path, net_cfg: dict) -> Path:
    """Write plain-XML nodes/edges and run netconvert. Returns path to the .net.xml."""
    out = Path(out_dir)
    L = float(net_cfg.get("arm_length", 300))
    lanes = int(net_cfg.get("lanes", 2))
    speed = float(net_cfg.get("speed", 13.89))  # m/s (50 km/h)

    nodes = ['<nodes>', '  <node id="C" x="0" y="0" type="traffic_light"/>']
    for arm, (dx, dy) in ARMS.items():
        nodes.append(f'  <node id="{arm}" x="{dx * L}" y="{dy * L}" type="priority"/>')
    nodes.append("</nodes>")

    edges = ["<edges>"]
    for arm in ARMS:
        for a, b in ((arm, "C"), ("C", arm)):
            edges.append(f'  <edge id="{a}2{b}" from="{a}" to="{b}" numLanes="{lanes}" speed="{speed}"/>')
    edges.append("</edges>")

    _write(out / "single.nod.xml", "\n".join(nodes))
    _write(out / "single.edg.xml", "\n".join(edges))

    extra = []
    if lanes == 3 and net_cfg.get("dedicated_turn_lanes", True):
        # lane 0 = right only, lane 1 = straight only, lane 2 = left only.
        # Exclusive left lanes make netconvert generate *protected* left-turn phases (4 greens).
        cons = ["<connections>"]
        for o in ARMS:
            for lane, turn in ((0, "right"), (1, "straight"), (2, "left")):
                d = TURNS[o][turn]
                cons.append(f'  <connection from="{o}2C" to="C2{d}" fromLane="{lane}" toLane="{lane}"/>')
        cons.append("</connections>")
        _write(out / "single.con.xml", "\n".join(cons))
        extra = ["--connection-files", str(out / "single.con.xml")]

    net_file = out / "single.net.xml"
    cmd = [
        binary("netconvert"),
        "--node-files", str(out / "single.nod.xml"),
        "--edge-files", str(out / "single.edg.xml"),
        *extra,
        "--output-file", str(net_file),
        "--no-turnarounds", "true",
        "--tls.default-type", "static",
        "--tls.yellow.time", str(net_cfg.get("yellow_time", 3)),
        "--tls.green.time", str(net_cfg.get("default_green", 30)),
        "--tls.left-green.time", str(net_cfg.get("left_green", 10)),
        "--no-warnings", "true",
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return net_file


def build_routes(out_dir: str | Path, demand_cfg: dict, name: str) -> Path:
    """Write a .rou.xml with random (Bernoulli) arrivals per origin-destination pair.

    demand_cfg:
      arm_vph:   {N: 600, S: 600, E: 300, W: 300}     base vehicles/hour entering on each arm
      turn_probs:{straight: 0.6, left: 0.2, right: 0.2}
      profile:   [[begin, end, multiplier], ...]       time-varying scale (peak / off-peak)
    """
    out = Path(out_dir)
    arm_vph = demand_cfg["arm_vph"]
    turns = demand_cfg.get("turn_probs", {"straight": 0.6, "left": 0.2, "right": 0.2})
    profile = demand_cfg.get("profile", [[0, 3600, 1.0]])

    lines = [
        "<routes>",
        '  <vType id="car" accel="2.6" decel="4.5" sigma="0.5" length="5" minGap="2.5" maxSpeed="13.89" guiShape="passenger"/>',
    ]
    flows = []
    for k, (begin, end, mult) in enumerate(profile):
        for origin, vph in arm_vph.items():
            for turn, p in turns.items():
                rate = float(vph) * float(p) * float(mult)  # veh/h for this OD pair in this period
                if rate <= 0:
                    continue
                dest = TURNS[origin][turn]
                prob = min(rate / 3600.0, 1.0)  # per-second insertion probability
                flows.append((float(begin), (
                    f'  <flow id={quoteattr(f"{origin}{dest}_{k}")} type="car" begin="{begin}" end="{end}" '
                    f'probability="{prob:.5f}" from="{origin}2C" to="C2{dest}" '
                    f'departLane="best" departSpeed="max"/>'
                )))
    flows.sort(key=lambda t: t[0])  # SUMO wants flows sorted by begin time
    lines += [f for _, f in flows]
    lines.append("</routes>")

    rou = out / f"{name}.rou.xml"
    _write(rou, "\n".join(lines))
    return rou
