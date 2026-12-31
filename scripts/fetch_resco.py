"""Download real-world RESCO benchmark networks (Cologne / Ingolstadt corridors with real demand)
from the sumo-rl repository into nets/real/<name>/.

    python scripts/fetch_resco.py                  # cologne8 + ingolstadt7
    python scripts/fetch_resco.py cologne3 ingolstadt21

Licences: Cologne (TAPASCologne) is Creative Commons, Ingolstadt (InTAS) is GPL-3.0 - see the
files in the source repository. They are downloaded, not bundled with this project.
Source: https://github.com/LucasAlegre/sumo-rl/tree/main/sumo_rl/nets/RESCO
"""
import sys
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/LucasAlegre/sumo-rl/main/sumo_rl/nets/RESCO"


def fetch(name: str, out_root: Path = Path("nets/real")) -> Path:
    out = out_root / name
    out.mkdir(parents=True, exist_ok=True)
    for ext in ("net.xml", "rou.xml", "sumocfg"):
        dst = out / f"{name}.{ext}"
        if not dst.exists():
            urllib.request.urlretrieve(f"{BASE}/{name}/{name}.{ext}", dst)
        print(f"{dst}  ({dst.stat().st_size // 1024} KB)")
    return out


if __name__ == "__main__":
    for n in sys.argv[1:] or ["cologne8", "ingolstadt7"]:
        fetch(n)
