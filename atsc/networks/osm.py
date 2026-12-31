"""OpenStreetMap -> SUMO network + demand, for any city.

    1. python scripts/fetch_osm.py --config configs/vijayawada.yaml     (needs internet: Overpass API)
    2. python scripts/build_network.py --config configs/vijayawada.yaml (this module)

netconvert does the heavy lifting; the options below are SUMO's recommended OSM import cleanup:
join clustered junctions, guess ramps / roundabouts, keep car roads only, use the OSM traffic-signal
tags and merge signals that belong to one junction. Demand comes from SUMO's randomTrips.py
(trips between the network's edges, weighted towards the fringe so most traffic passes through),
routed with duarouter, one run per demand-profile segment.
"""
from __future__ import annotations

import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from atsc.utils.sumo_utils import binary, sumo_home


def build_osm(cfg) -> Path:
    n = cfg.network
    out = Path(n.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    osm = Path(n.osm_file)
    if not osm.exists():
        raise SystemExit(f"{osm} not found - run `python scripts/fetch_osm.py --config <this config>` first")
    net = Path(cfg.env.net_file)
    cmd = [
        binary("netconvert"), "--osm-files", str(osm), "--output-file", str(net),
        "--geometry.remove", "--ramps.guess", "--roundabouts.guess",
        "--junctions.join", "--junctions.corner-detail", "5",
        "--tls.guess-signals", "--tls.join",
        "--tls.default-type", "static", "--tls.yellow.time", str(n.get("yellow_time", 3)),
        "--keep-edges.by-vclass", "passenger", "--remove-edges.isolated",
        "--no-turnarounds", "--edges.join", "--output.street-names",
        "--lefthand", "true" if n.get("lefthand", False) else "false",
        "--no-warnings",
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    print(f"network  -> {net}")

    for name, sc in cfg.demand.scenarios.items():
        if sc.get("route_file") is None and "profile" not in sc and "period" not in sc:
            continue
        print(f"routes   -> {build_random_routes(net, out, name, sc, cfg)}")
    return net


def build_random_routes(net: Path, out: Path, name: str, sc: dict, cfg) -> Path:
    """sc: {period: s between departures} or {profile: [[begin, end, period], ...]}."""
    profile = sc.get("profile") or [[0, int(cfg.env.episode_seconds), sc["period"]]]
    tool = sumo_home() / "tools" / "randomTrips.py"
    parts = []
    for k, (b, e, period) in enumerate(profile):
        part = out / f"{name}_{k}.rou.xml"
        subprocess.run([
            sys.executable, str(tool), "-n", str(net), "-o", str(out / f"{name}_{k}.trips.xml"),
            "-r", str(part), "-b", str(b), "-e", str(e), "-p", str(period),
            "--fringe-factor", str(cfg.demand.get("fringe_factor", 10)),
            "--min-distance", str(cfg.demand.get("min_distance", 300)),
            "--seed", str(int(cfg.get("seed", 0)) + k), "--prefix", f"{name}{k}_", "--validate",
            "--trip-attributes", 'departLane="best" departSpeed="max"',
        ], check=True, capture_output=True, text=True)
        parts.append(part)
    return _merge_routes(parts, out / f"{name}.rou.xml")


def _merge_routes(parts, dst: Path) -> Path:
    root = ET.Element("routes")
    vehicles, other = [], []
    for p in parts:
        for el in ET.parse(p).getroot():
            (vehicles if el.tag in ("vehicle", "trip", "flow") else other).append(el)
    seen = set()
    for el in other:                       # vTypes etc. once
        key = (el.tag, el.get("id"))
        if key not in seen:
            seen.add(key)
            root.append(el)
    for el in sorted(vehicles, key=lambda e: float(e.get("depart", e.get("begin", 0)))):
        root.append(el)
    ET.ElementTree(root).write(dst, encoding="utf-8", xml_declaration=True)
    return dst
