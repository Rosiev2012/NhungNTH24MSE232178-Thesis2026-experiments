#!/usr/bin/env python3
"""Preprocess BreastDCEDL sample/full data into per-patient artifacts."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

EXPERIMENTS_ROOT = Path(__file__).resolve().parents[3]
if str(EXPERIMENTS_ROOT) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS_ROOT))

from shared.paths import default_run_dir, import_data_utils, load_paths


def dataset_roots(repo_root: Path) -> tuple[dict[str, str], dict[str, str]]:
    dce = {
        "spy2": str(repo_root / "ISPY2" / "data_samples" / "dce"),
        "spy1": str(repo_root / "ISPY1" / "data_samples" / "dce"),
        "duke": str(repo_root / "DUKE" / "data_samples" / "dce"),
    }
    mask = {
        "spy2": str(repo_root / "ISPY2" / "data_samples" / "mask"),
        "spy1": str(repo_root / "ISPY1" / "data_samples" / "mask"),
        "duke": str(repo_root / "DUKE" / "data_samples" / "mask"),
    }
    return dce, mask


def infer_dataset(pid: str) -> str:
    if "ISPY1" in pid:
        return "spy1"
    if "ISPY2" in pid or "ACRIN-6698" in pid:
        return "spy2"
    if "Breast_MRI" in pid:
        return "duke"
    raise ValueError(f"Cannot infer dataset from pid={pid}")


def safe_int(value, default: int) -> int:
    try:
        if pd.isna(value):
            return default
        return int(value)
    except Exception:
        return default


def crop_center(shape: tuple[int, int, int], crop_size: int) -> tuple[int, int, int, int, int, int]:
    z, y, x = shape
    half = crop_size // 2
    cz, cy, cx = z // 2, y // 2, x // 2
    return (
        max(0, cz - 1),
        min(z - 1, cz + 1),
        max(0, cy - half),
        min(y - 1, cy + half),
        max(0, cx - half),
        min(x - 1, cx + half),
    )


def crop_bbox_from_row(row, shape: tuple[int, int, int], crop_size: int):
    required = ("mask_start", "mask_end", "sraw", "eraw", "scol", "ecol")
    if all(col in row.index and not pd.isna(row[col]) for col in required):
        return (
            int(row["mask_start"]),
            int(row["mask_end"]),
            int(row["sraw"]),
            int(row["eraw"]),
            int(row["scol"]),
            int(row["ecol"]),
        )
    return crop_center(shape, crop_size)


def pick_three_indices(row, total: int) -> list[int]:
    pre = safe_int(row.get("pre", 0), 0)
    early = safe_int(row.get("post_early", 1), min(1, total - 1))
    late = safe_int(row.get("post_late", total - 1), total - 1)
    return [max(0, min(total - 1, idx)) for idx in (pre, early, late)]


def stack_preview(volumes: list[np.ndarray], ds) -> np.ndarray:
    mid = volumes[0].shape[0] // 2
    slices = [ds.minmax(v[mid]) for v in volumes]
    while len(slices) < 3:
        slices.append(slices[-1].copy())
    return np.stack(slices[:3], axis=-1)


def process_patient(pid: str, row: pd.Series, out_dir: Path, crop_size: int, ds):
    acquisitions = ds.get_all_nifti_acquisitions(pid)
    if not acquisitions:
        return None

    ds_name = infer_dataset(pid)
    mask = ds.get_nifti_mask(pid)
    ref = acquisitions[0]

    if mask is not None and np.any(mask):
        nonzero = np.argwhere(mask > 0)
        z0, y0, x0 = nonzero.min(axis=0)
        z1, y1, x1 = nonzero.max(axis=0)
        crop_coords = (int(z0), int(z1), int(y0), int(y1), int(x0), int(x1))
    else:
        crop_coords = crop_bbox_from_row(row, ref.shape, crop_size)

    z0, z1, y0, y1, x0, x1 = crop_coords
    cropped = [acq[z0 : z1 + 1, y0 : y1 + 1, x0 : x1 + 1] for acq in acquisitions]
    preview = stack_preview(cropped[:3], ds)

    patient_dir = out_dir / ds_name / pid
    patient_dir.mkdir(parents=True, exist_ok=True)
    np.save(patient_dir / "preview.npy", preview)
    np.savez_compressed(
        patient_dir / "cropped_acquisitions.npz",
        **{f"acq_{i}": arr for i, arr in enumerate(cropped)},
        crop_coords=np.asarray(crop_coords, dtype=np.int32),
    )

    return {
        "pid": pid,
        "dataset": ds_name,
        "timepoints": len(cropped),
        "preview_path": str(patient_dir / "preview.npy"),
        "npz_path": str(patient_dir / "cropped_acquisitions.npz"),
        "selected_indices": ",".join(map(str, pick_three_indices(row, len(acquisitions)))),
    }


def main():
    paths = load_paths()
    parser = argparse.ArgumentParser()
    parser.add_argument("--metadata", type=Path, default=paths["metadata"])
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=default_run_dir("NhungNTH24MSE232178-exp000-preprocess"),
    )
    parser.add_argument("--crop-size", type=int, default=256)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    ds, paths = import_data_utils()
    repo_root = paths["breastdcedl_root"]
    dce_roots, mask_roots = dataset_roots(repo_root)
    ds.setup_paths(str(repo_root), dce_roots, mask_roots)

    df = pd.read_csv(args.metadata)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for idx, (_, row) in enumerate(df.iterrows()):
        if args.limit and idx >= args.limit:
            break
        pid = str(row["pid"])
        try:
            result = process_patient(pid, row, args.output_dir, args.crop_size, ds)
            if result:
                rows.append(result)
                print("OK", pid, result["dataset"], result["preview_path"])
        except Exception as exc:
            rows.append({"pid": pid, "error": str(exc)})
            print("ERROR", pid, exc)

    manifest = args.output_dir / "preprocess_manifest.csv"
    pd.DataFrame(rows).to_csv(manifest, index=False)
    print("Manifest:", manifest)


if __name__ == "__main__":
    main()
