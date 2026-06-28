# NhungNTH24MSE232178-pcr-random-forest

Random Forest baseline for **pCR prediction** using BreastDCEDL metadata features.

## Run smoke test (plots + metrics)

```bash
cd NhungNTH24MSE232178/Thesis2026/experiments
python projects/NhungNTH24MSE232178-pcr-random-forest/scripts/pcr_prediction_smoke.py
```

Output: `../runs/NhungNTH24MSE232178-exp001-pcr-rf-smoke/report.html`

## Benchmark all ML models (pCR, HR, HER2)

```bash
python projects/NhungNTH24MSE232178-pcr-random-forest/scripts/benchmark_metrics.py --limit-per-split 40
```

## Preprocess sample NIfTI

```bash
python projects/NhungNTH24MSE232178-pcr-random-forest/scripts/preprocess_full_dataset.py --limit 5
```

Output: `../runs/NhungNTH24MSE232178-exp000-preprocess/`
