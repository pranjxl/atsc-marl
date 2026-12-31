"""Tiny config system: YAML file + dotted CLI overrides.

    cfg = load_config("configs/single_intersection.yaml", ["env.gui=true", "seed=7"])
    cfg.env.gui       -> True
    cfg["env"]["gui"] -> True
"""
from __future__ import annotations

import copy
from pathlib import Path
from typing import Any, Iterable

import yaml


class Config(dict):
    """A dict that also allows attribute access, recursively."""

    def __init__(self, data: dict | None = None):
        super().__init__()
        for k, v in (data or {}).items():
            self[k] = Config(v) if isinstance(v, dict) else v

    def __getattr__(self, name: str) -> Any:
        try:
            return self[name]
        except KeyError as e:
            raise AttributeError(f"config has no key '{name}'") from e

    def __setattr__(self, name: str, value: Any) -> None:
        self[name] = value

    def to_dict(self) -> dict:
        return {k: v.to_dict() if isinstance(v, Config) else v for k, v in self.items()}

    def copy(self) -> "Config":
        return Config(copy.deepcopy(self.to_dict()))


def _parse_value(raw: str) -> Any:
    # yaml.safe_load turns "true"->True, "3"->3, "0.5"->0.5, "[1,2]"->[1,2]
    return yaml.safe_load(raw)


def apply_overrides(cfg: Config, overrides: Iterable[str]) -> Config:
    for item in overrides or []:
        if "=" not in item:
            raise ValueError(f"override must look like key.sub=value, got '{item}'")
        key, raw = item.split("=", 1)
        node = cfg
        parts = key.strip().split(".")
        for p in parts[:-1]:
            if p not in node or not isinstance(node[p], dict):
                node[p] = Config()
            node = node[p]
        node[parts[-1]] = _parse_value(raw)
    return cfg


def _deep_merge(base: dict, child: dict) -> dict:
    """Child values win; dicts merge recursively - unless the child dict has `_replace: true`,
    in which case it replaces the inherited dict entirely (e.g. a different set of scenarios)."""
    out = dict(base)
    for k, v in child.items():
        if isinstance(v, dict) and v.get("_replace"):
            out[k] = {kk: vv for kk, vv in v.items() if kk != "_replace"}
        elif isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def _read(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    base = data.pop("base", None)
    if base:  # `base: other.yaml` (relative to this file) - child values win, dicts merge recursively
        data = _deep_merge(_read(path.parent / base), data)
    return data


def load_config(path: str | Path, overrides: Iterable[str] | None = None) -> Config:
    return apply_overrides(Config(_read(Path(path))), overrides or [])


def save_config(cfg: Config, path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(cfg.to_dict(), f, sort_keys=False)
