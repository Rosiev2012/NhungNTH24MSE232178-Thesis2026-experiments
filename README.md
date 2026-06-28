# NhungNTH24MSE232178 — Thesis2026 Experiments

Benchmark thuật toán dự đoán pCR từ Breast DCE-MRI (luận văn 2026).

## Bắt đầu

**Đọc và làm theo:** [SETUP.md](SETUP.md)

Tóm tắt sau clone:

```bash
cd experiments
bash setup.sh
python3 projects/NhungNTH24MSE232178-pcr-random-forest/scripts/pcr_prediction_smoke.py --limit-per-split 40
```

Kết quả: `../runs/NhungNTH24MSE232178-exp001-pcr-rf-smoke/report.html`

## Cấu trúc

```text
NhungNTH24MSE232178/Thesis2026/
├── BreastDCEDL/     # source gốc (clone riêng)
├── runs/            # output (local)
└── experiments/     # repo này
```

## Projects

| Folder | Mô tả |
|--------|--------|
| `NhungNTH24MSE232178-pcr-random-forest` | RF baseline + plots |
| `_template` | Copy để thêm thuật toán mới |

Theo dõi kết quả: [docs/experiment-registry.md](docs/experiment-registry.md)
