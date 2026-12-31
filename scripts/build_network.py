"""Generate the network and all demand scenarios from the config.

    python scripts/build_network.py
    python scripts/build_network.py --config configs/single_intersection.yaml network.lanes=3
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from atsc.config import load_config  # noqa: E402
from atsc.networks.build import build_routes, build_single_intersection  # noqa: E402
from atsc.networks.grid import build_grid, build_grid_routes  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/single_intersection.yaml")
    ap.add_argument("overrides", nargs="*", help="key.sub=value overrides")
    args = ap.parse_args()
    cfg = load_config(args.config, args.overrides)

    out = Path(cfg.network.out_dir)
    if cfg.network.type == "grid":
        net = build_grid(out, cfg.network)
        print(f"network  -> {net}")
        for name, sc in cfg.demand.scenarios.items():
            demand = {**{k: v for k, v in cfg.demand.items() if k != "scenarios"}, **sc}
            print(f"routes   -> {build_grid_routes(out, cfg.network, demand, name)}")
        return
    if cfg.network.type == "external":   # a ready-made .net.xml (real network): nothing to generate
        for f in (cfg.env.net_file, *[sc.get("route_file", "") for sc in cfg.demand.scenarios.values()]):
            if f and not Path(f).exists():
                raise SystemExit(f"missing {f} - run `python scripts/fetch_resco.py` (or fetch_osm.py) first")
        print(f"external network ok -> {cfg.env.net_file}")
        return
    if cfg.network.type == "osm":
        from atsc.networks.osm import build_osm
        build_osm(cfg)
        return
    if cfg.network.type != "single_intersection":
        raise SystemExit(f"unknown network type '{cfg.network.type}'")
    net = build_single_intersection(out, cfg.network)
    print(f"network  -> {net}")

    for name, sc in cfg.demand.scenarios.items():
        demand = {"arm_vph": sc.get("arm_vph", cfg.demand.arm_vph), "turn_probs": cfg.demand.turn_probs, "profile": sc.profile}
        rou = build_routes(out, demand, name)
        print(f"routes   -> {rou}")


if __name__ == "__main__":
    main()
