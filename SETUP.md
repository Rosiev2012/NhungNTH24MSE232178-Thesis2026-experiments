# Hướng dẫn setup & chạy — NhungNTH24MSE232178 / Thesis2026

Tài liệu **duy nhất** cần đọc sau khi clone. Làm đúng thứ tự → chạy được smoke test (bảng metrics, ROC, confusion matrix, feature importance, ảnh MRI mẫu).

---

## 0. Yêu cầu

| Thành phần | Phiên bản |
|------------|-----------|
| Python | 3.10+ |
| Git | bất kỳ |
| RAM | ≥ 4 GB (smoke test) |
| Ổ đĩa | ~2 GB (BreastDCEDL source + sample NIfTI) |

---

## 1. Cấu trúc thư mục bắt buộc

Repo **`experiments/`** phải nằm **cùng cấp** với **`BreastDCEDL/`** và **`runs/`**:

```text
NhungNTH24MSE232178/Thesis2026/
├── BreastDCEDL/          ← clone từ GitHub (source gốc + sample NIfTI)
├── runs/                 ← output tự tạo (không push git)
└── experiments/          ← REPO CỦA BẠN (repo này)
    ├── SETUP.md          ← file này
    ├── setup.sh
    ├── verify_setup.py
    ├── fixtures/         ← metadata mẫu (120 bệnh nhân)
    ├── shared/
    └── projects/
```

**Quan trọng:** Script đọc path tương đối từ `shared/paths.yaml`:

- `../BreastDCEDL` — source gốc  
- `../runs` — kết quả thí nghiệm  

Nếu đặt sai vị trí → chạy lỗi.

---

## 2. Clone (máy mới / server)

Chạy **từng lệnh** theo thứ tự:

```bash
# Bước 2.1 — Tạo workspace
mkdir -p ~/NhungNTH24MSE232178/Thesis2026/runs
cd ~/NhungNTH24MSE232178/Thesis2026

# Bước 2.2 — Clone source BreastDCEDL (code + sample NIfTI)
git clone https://github.com/naomifridman/BreastDCEDL.git

# Bước 2.3 — Clone repo thí nghiệm của bạn VÀO ĐÚNG TÊN "experiments"
git clone https://github.com/YOUR_GITHUB_USER/NhungNTH24MSE232178-Thesis2026-experiments.git experiments

cd experiments
```

Thay `YOUR_GITHUB_USER` bằng tài khoản GitHub thật của bạn.

---

## 3. Setup một lần

```bash
cd ~/NhungNTH24MSE232178/Thesis2026/experiments
chmod +x setup.sh
bash setup.sh
```

`setup.sh` sẽ:

1. Tạo `../runs/` nếu chưa có  
2. Clone `BreastDCEDL` nếu thiếu (bước 2.2 bỏ qua được)  
3. Copy **`fixtures/BreastDCEDL_metadata_smoke.csv`** → `../BreastDCEDL/BreastDCEDL_metadata.csv` nếu file full metadata chưa có  
4. `pip install -r requirements.txt`  
5. Chạy `verify_setup.py` kiểm tra path + dependency  

Kết thúc bằng dòng **`Setup OK`** → sang bước 4.

### Metadata đầy đủ (tùy chọn, cho benchmark full)

File `BreastDCEDL_metadata.csv` **không có** trên repo GitHub gốc (bị `.gitignore`).

- **Smoke test:** dùng fixture 120 bệnh nhân (tự copy khi setup) — đủ chạy thử  
- **Full thesis:** tải MinCrop/Zenodo, copy `BreastDCEDL_metadata.csv` vào:

```text
NhungNTH24MSE232178/Thesis2026/BreastDCEDL/BreastDCEDL_metadata.csv
```

---

## 4. Chạy smoke test (bắt buộc — xác nhận mọi thứ OK)

```bash
cd ~/NhungNTH24MSE232178/Thesis2026/experiments

python3 projects/NhungNTH24MSE232178-pcr-random-forest/scripts/pcr_prediction_smoke.py \
  --limit-per-split 40
```

**Thành công khi:** không lỗi, in dòng `Open: file://.../report.html`

### Output

```text
../runs/NhungNTH24MSE232178-exp001-pcr-rf-smoke/
├── report.html              ← mở file này (đủ ảnh + bảng)
├── pcr_metrics_table.csv
├── confusion_matrix.png
├── roc_curve.png
├── feature_importance.png
└── sample_mri_preview.png
```

Mở report:

```bash
# macOS
open ../runs/NhungNTH24MSE232178-exp001-pcr-rf-smoke/report.html

# Linux server (copy về máy local)
scp user@server:~/NhungNTH24MSE232178/Thesis2026/runs/NhungNTH24MSE232178-exp001-pcr-rf-smoke/report.html .
```

---

## 5. Các lệnh khác (sau khi smoke test OK)

### Benchmark nhiều model ML (RF, LogReg, HistGBDT…)

```bash
python3 projects/NhungNTH24MSE232178-pcr-random-forest/scripts/benchmark_metrics.py \
  --limit-per-split 40
```

In bảng CSV ra terminal (pCR, HR, HER2).

### Preprocess NIfTI mẫu

```bash
python3 projects/NhungNTH24MSE232178-pcr-random-forest/scripts/preprocess_full_dataset.py \
  --limit 5
```

Output: `../runs/NhungNTH24MSE232178-exp000-preprocess/`

---

## 6. Thêm thuật toán mới

```bash
cd ~/NhungNTH24MSE232178/Thesis2026/experiments

cp -r projects/_template projects/NhungNTH24MSE232178-pcr-vit
# Sửa configs/default.yaml + thêm scripts/

# Ghi vào docs/experiment-registry.md
git add projects/NhungNTH24MSE232178-pcr-vit docs/experiment-registry.md
git commit -m "NhungNTH24MSE232178: add pcr-vit project"
git push
```

Quy ước tên folder: `NhungNTH24MSE232178-{task}-{model}`

---

## 7. Push repo lên GitHub (lần đầu)

```bash
cd ~/NhungNTH24MSE232178/Thesis2026/experiments

git remote add origin https://github.com/YOUR_GITHUB_USER/NhungNTH24MSE232178-Thesis2026-experiments.git
git add .
git commit -m "NhungNTH24MSE232178: experiments repo with SETUP guide"
git push -u origin main
```

**Không push:** `../BreastDCEDL/`, `../dataset/`, `../runs/` (đã có trong `.gitignore`).

---

## 8. Checklist nhanh

Sau clone, tick từng mục:

- [ ] Thư mục đúng: `Thesis2026/experiments/` cạnh `Thesis2026/BreastDCEDL/`  
- [ ] `bash setup.sh` → **Setup OK**  
- [ ] `python3 verify_setup.py` → exit code 0  
- [ ] Smoke test → có `report.html` trong `../runs/...`  
- [ ] Report có: bảng metrics, ROC, confusion matrix, feature importance, ảnh MRI  

---

## 9. Xử lý lỗi thường gặp

| Lỗi | Nguyên nhân | Cách sửa |
|-----|-------------|----------|
| `BreastDCEDL not found` | Sai vị trí folder | Đặt repo vào `Thesis2026/experiments/`, chạy lại `setup.sh` |
| `Metadata CSV missing` | Chưa setup | `bash setup.sh` (tự copy fixture) |
| `Need both pCR classes` | `--limit-per-split` quá nhỏ | Dùng `--limit-per-split 40` hoặc lớn hơn |
| `No module named nibabel` | Thiếu dependency | `pip install -r requirements.txt` |
| Không có ảnh MRI | Thiếu sample NIfTI | Clone lại BreastDCEDL; kiểm tra `ISPY1/data_samples/dce/` |
| `ModuleNotFoundError: shared` | Chạy sai cwd | `cd experiments/` rồi chạy lại |

Kiểm tra path thủ công:

```bash
cd ~/NhungNTH24MSE232178/Thesis2026/experiments
python3 verify_setup.py
```

---

## 10. Tóm tắt 3 lệnh (copy-paste)

```bash
mkdir -p ~/NhungNTH24MSE232178/Thesis2026/runs && cd ~/NhungNTH24MSE232178/Thesis2026
git clone https://github.com/naomifridman/BreastDCEDL.git
git clone https://github.com/YOUR_GITHUB_USER/NhungNTH24MSE232178-Thesis2026-experiments.git experiments
cd experiments && bash setup.sh
python3 projects/NhungNTH24MSE232178-pcr-random-forest/scripts/pcr_prediction_smoke.py --limit-per-split 40
```

---

**Student ID:** NhungNTH24MSE232178  
**Repo thí nghiệm:** `experiments/` (push GitHub)  
**Source gốc:** `../BreastDCEDL/` (clone riêng, read-only)  
**Output:** `../runs/` (local only)
