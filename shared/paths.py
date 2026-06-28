"""Shared path helpers for NhungNTH24MSE232178/Thesis2026 experiments."""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

EXPERIMENTS_ROOT = Path(__file__).resolve().parents[1]
THESIS_ROOT = EXPERIMENTS_ROOT.parent
PATHS_FILE = Path(__file__).resolve().parent / "paths.yaml"


def load_paths(config: Path | None = None) -> dict:
    cfg_path = config or PATHS_FILE
    with open(cfg_path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    resolved = {"student_id": raw["student_id"]}
    for key in ("thesis_root", "breastdcedl_root", "dataset_root", "runs_root", "metadata"):
        p = Path(raw[key])
        if not p.is_absolute():
            p = (EXPERIMENTS_ROOT / p).resolve()
        resolved[key] = p
    return resolved


def ensure_experiments_on_path() -> Path:
    root = str(EXPERIMENTS_ROOT)
    if root not in sys.path:
        sys.path.insert(0, root)
    return EXPERIMENTS_ROOT


def import_data_utils(config: Path | None = None):
    paths = load_paths(config)
    breastdcedl = paths["breastdcedl_root"]
    root = str(breastdcedl)
    if root not in sys.path:
        sys.path.insert(0, root)
    from utils import data_utils as ds  # noqa: WPS433

    return ds, paths


def default_run_dir(exp_id: str, config: Path | None = None) -> Path:
    paths = load_paths(config)
    out = paths["runs_root"] / exp_id
    out.mkdir(parents=True, exist_ok=True)
    return out
