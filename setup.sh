#!/usr/bin/env bash
# NhungNTH24MSE232178 — one-time setup after clone
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
THESIS_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
BREASTDCEDL="$THESIS_ROOT/BreastDCEDL"
RUNS="$THESIS_ROOT/runs"

echo "== NhungNTH24MSE232178 Thesis2026 setup =="
echo "Thesis root : $THESIS_ROOT"
echo "Experiments : $SCRIPT_DIR"

mkdir -p "$RUNS"

# --- BreastDCEDL source ---
if [[ ! -d "$BREASTDCEDL/.git" ]] && [[ ! -f "$BREASTDCEDL/README.md" ]]; then
  echo ">> Cloning BreastDCEDL into $BREASTDCEDL ..."
  git clone --depth 1 https://github.com/naomifridman/BreastDCEDL.git "$BREASTDCEDL"
else
  echo ">> BreastDCEDL already present: $BREASTDCEDL"
fi

# --- Metadata (upstream .gitignore excludes *.csv) ---
METADATA_FULL="$BREASTDCEDL/BreastDCEDL_metadata.csv"
METADATA_FIXTURE="$SCRIPT_DIR/fixtures/BreastDCEDL_metadata_smoke.csv"

if [[ ! -f "$METADATA_FULL" ]]; then
  if [[ -f "$METADATA_FIXTURE" ]]; then
    echo ">> Full metadata not found — copying smoke fixture to $METADATA_FULL"
    cp "$METADATA_FIXTURE" "$METADATA_FULL"
    echo "   (120 patients, enough for smoke test. Replace with full CSV from Zenodo for full benchmark.)"
  else
    echo "ERROR: No metadata CSV. Place BreastDCEDL_metadata.csv in $BREASTDCEDL"
    exit 1
  fi
fi

# --- Python deps ---
echo ">> Installing Python dependencies ..."
python3 -m pip install -r "$SCRIPT_DIR/requirements.txt"

# --- Verify ---
echo ">> Verifying setup ..."
python3 "$SCRIPT_DIR/verify_setup.py"

echo ""
echo "Setup OK. Run smoke test:"
echo "  cd $SCRIPT_DIR"
echo "  python3 projects/NhungNTH24MSE232178-pcr-random-forest/scripts/pcr_prediction_smoke.py"
