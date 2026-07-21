# RemoveBG BiRefNet

Web app xóa nền ảnh dùng **BiRefNet**, giao diện hiện đại, lưu thống kê chi tiết cho mỗi lần generate.

## Tính năng

- Upload drag & drop (JPG / PNG / WEBP)
- Inference BiRefNet (Hugging Face `ZhengPeng7/BiRefNet`)
- Preview trước/sau + download PNG alpha
- Tuỳ chọn: infer size, giữ size gốc, nền trong suốt / màu
- History + Dashboard
- Stats từng job: latency (pre/infer/post), GPU/RAM, mask coverage, device, precision…

## Cấu trúc

```
backend/     FastAPI + PyTorch BiRefNet
frontend/    React + Vite + TypeScript
inputs/      ảnh upload
outputs/     PNG kết quả
metadata/    SQLite + JSON sidecar mỗi job
```

## Yêu cầu

- Python 3.10+ (khuyến nghị 3.11/3.12; 3.13 có thể cần torch mới)
- Node.js 18+
- GPU NVIDIA + CUDA (tuỳ chọn, fallback CPU)

## Cài đặt Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

Lần đầu chạy sẽ tải model từ Hugging Face (vài GB).

### Chạy API

```bash
cd backend
.venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Docs: http://127.0.0.1:8000/docs  
Health: http://127.0.0.1:8000/api/health

Biến môi trường xem `backend/.env`:

| Biến | Mô tả |
|------|--------|
| `MODEL_ID` | Checkpoint HF (mặc định `ZhengPeng7/BiRefNet`) |
| `DEVICE` | `auto` / `cuda` / `cpu` |
| `PRECISION` | `fp16` (CUDA) hoặc `fp32` |
| `INFER_SIZE` | Độ phân giải infer mặc định |

## Cài đặt Frontend

```bash
cd frontend
npm install
npm run dev
```

Mở http://127.0.0.1:5173 — Vite proxy `/api` → backend `:8000`.

## API chính

| Method | Path | Mô tả |
|--------|------|--------|
| POST | `/api/remove-bg` | Upload & xóa nền |
| GET | `/api/jobs` | Danh sách jobs |
| GET | `/api/jobs/{id}` | Chi tiết + stats |
| GET | `/api/jobs/{id}/result` | Download PNG |
| GET | `/api/stats/summary` | Dashboard |
| GET | `/api/health` | Model / device |

## Ghi chú

- Model load lúc startup (có thể mất vài phút lần đầu).
- CPU chậm hơn GPU rất nhiều với BiRefNet.
- Không commit weights / ảnh trong `inputs`, `outputs`, `metadata`.
