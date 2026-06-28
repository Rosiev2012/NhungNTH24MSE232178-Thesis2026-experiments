#!/usr/bin/env python3
"""Check that clone + setup is ready to run experiments."""

from __future__ import annotations

import sys
from pathlib import Path

EXPERIMENTS_ROOT = Path(__file__).resolve().parent
if str(EXPERIMENTS_ROOT) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS_ROOT))

from shared.paths import load_paths

REQUIRED_PACKAGES = ("numpy", "pandas", "yaml", "matplotlib", "sklearn", "nibabel", "PIL")

SAMPLE_NIFTI_CANDIDATES = (
    "ISPY1/data_samples/dce/ISPY1_1072_spy1_vis1_acq0.nii.gz",
    "ISPY2/data_samples/dce/ISPY2-550421_spy2_vis1_dce_aqc_0.nii.gz",
    "DUKE/data_samples/dce/Breast_MRI_001_duke_aqc_0.nii.gz",
)


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    for pkg in REQUIRED_PACKAGES:
        try:
            __import__(pkg if pkg != "yaml" else "yaml")
        except ImportError:
            errors.append(f"Missing Python package: {pkg} (run: pip install -r requirements.txt)")

    try:
        paths = load_paths()
    except Exception as exc:
        errors.append(f"Cannot load shared/paths.yaml: {exc}")
        paths = {}

    breastdcedl = paths.get("breastdcedl_root")
    metadata = paths.get("metadata")
    runs = paths.get("runs_root")

    if breastdcedl is None or not Path(breastdcedl).is_dir():
        errors.append(f"BreastDCEDL not found: {breastdcedl}. Run: bash setup.sh")
    else:
        found_nifti = any((Path(breastdcedl) / rel).is_file() for rel in SAMPLE_NIFTI_CANDIDATES)
        if not found_nifti:
            warnings.append(
                "No sample NIfTI found in BreastDCEDL/data_samples. "
                "ML benchmark may work; MRI plots / preprocess will fail."
            )

    if metadata is None or not Path(metadata).is_file():
        errors.append(f"Metadata CSV missing: {metadata}. Run: bash setup.sh")
    elif Path(metadata).stat().st_size < 1000:
        errors.append(f"Metadata file looks empty: {metadata}")

    if runs is not None:
        Path(runs).mkdir(parents=True, exist_ok=True)

    smoke_script = (
        EXPERIMENTS_ROOT
        / "projects/NhungNTH24MSE232178-pcr-random-forest/scripts/pcr_prediction_smoke.py"
    )
    if not smoke_script.is_file():
        errors.append(f"Missing script: {smoke_script}")

    for msg in warnings:
        print(f"WARN: {msg}")
    for msg in errors:
        print(f"ERROR: {msg}")

    if errors:
        print("\nSetup incomplete. See SETUP.md")
        return 1

    print("OK: paths, metadata, scripts, and dependencies look good.")
    print(f"  BreastDCEDL : {breastdcedl}")
    print(f"  Metadata    : {metadata}")
    print(f"  Runs        : {runs}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
