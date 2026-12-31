"""Download an OpenStreetMap extract (road network only) for the bounding box in a config.

    python scripts/fetch_osm.py --config configs/vijayawada.yaml
    python scripts/fetch_osm.py --config configs/vijayawada.yaml --bbox 16.495 80.625 16.515 80.665

Uses the public Overpass API (https://overpass-api.de), so run it on a machine with internet access.
Map data (c) OpenStreetMap contributors, ODbL. Then build: python scripts/build_network.py --config ...
"""
import argparse
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from atsc.config import load_config  # noqa: E402

ROADS = ("motorway|trunk|primary|secondary|tertiary|unclassified|residential|"
         "motorway_link|trunk_link|primary_link|secondary_link|tertiary_link|living_street")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--bbox", nargs=4, type=float, metavar=("SOUTH", "WEST", "NORTH", "EAST"))
    ap.add_argument("--endpoint", default="https://overpass-api.de/api/interpreter")
    args = ap.parse_args()
    cfg = load_config(args.config)
    s, w, n, e = args.bbox or cfg.network.bbox
    query = (f'[out:xml][timeout:120];(way["highway"~"^({ROADS})$"]({s},{w},{n},{e});'
             f'node["highway"="traffic_signals"]({s},{w},{n},{e}););(._;>;);out body;')
    out = Path(cfg.network.osm_file)
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"querying Overpass for bbox S{s} W{w} N{n} E{e} ...")
    data = urllib.parse.urlencode({"data": query}).encode()
    req = urllib.request.Request(args.endpoint, data=data, headers={"User-Agent": "atsc-marl/1.0"})
    with urllib.request.urlopen(req, timeout=180) as r, open(out, "wb") as f:
        f.write(r.read())
    signals = out.read_text(encoding="utf-8", errors="ignore").count('"traffic_signals"')
    print(f"saved {out} ({out.stat().st_size // 1024} KB, {signals} traffic-signal nodes)")
    if signals == 0:
        print("warning: no traffic signals tagged in this box - widen it or pick another area")


if __name__ == "__main__":
    main()
