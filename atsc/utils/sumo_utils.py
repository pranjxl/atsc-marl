"""Locate SUMO and its tools on Windows / Linux / macOS.

Order of preference:
  1. SUMO_HOME environment variable (official installer sets this on Windows)
  2. the `eclipse-sumo` pip package (pip install eclipse-sumo)
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path


def sumo_home() -> Path:
    env = os.environ.get("SUMO_HOME")
    if env and Path(env).exists():
        return Path(env)
    try:
        import sumo  # provided by the eclipse-sumo wheel

        return Path(sumo.SUMO_HOME)
    except ImportError as e:
        raise RuntimeError(
            "SUMO not found. Either `pip install eclipse-sumo` or install SUMO "
            "and set the SUMO_HOME environment variable."
        ) from e


def ensure_tools_on_path() -> None:
    """Make `traci` / `sumolib` importable from SUMO_HOME/tools if not pip-installed."""
    tools = sumo_home() / "tools"
    if tools.exists() and str(tools) not in sys.path:
        sys.path.append(str(tools))


def binary(name: str) -> str:
    """Full path to a SUMO binary, e.g. binary('sumo'), binary('sumo-gui'), binary('netconvert')."""
    exe = name + (".exe" if os.name == "nt" else "")
    candidate = sumo_home() / "bin" / exe
    if candidate.exists():
        return str(candidate)
    found = shutil.which(name)
    if found:
        return found
    raise FileNotFoundError(f"Could not find SUMO binary '{name}' (looked in {candidate} and PATH)")
