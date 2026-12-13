# Dịch vụ Python

Ba tiến trình, mỗi tiến trình có môi trường Python và file phụ thuộc riêng để cài và sửa độc lập trên Windows. Chi tiết hợp đồng ở [contracts/](../contracts/README.md), phân công ở [bàn giao Template3 §3, §5](../docs/TEMPLATE3-HANDOFF.md).

| Thư mục | Tiến trình | Cổng | Chủ |
|---|---|---|---|
| `backend/` | FastAPI/Uvicorn, một API worker | `127.0.0.1:8000` | Theo module, xem bên dưới |
| `worker/` | Worker phân tích ảnh: EXIF, PaddleOCR CPU, gọi encoder; claim/lease/retry `image_jobs` | không mở cổng | Phúc |
| `model/` | Dịch vụ PE-Core-L14-336: `/tokenize`, `/encode/text`, `/encode/image` | `127.0.0.1:8002` | Huy |

## Backend theo module

```text
backend/
  pyproject.toml
  api/
    main.py, core/        Cương  (cấu hình, DB, phiên, requestId/idempotency, SSE)
    auth/                 Cương
    library/              Phúc   (upload, ảnh, quota, URL đọc tệp)
    search/               Huy
    albums/, assistant/   Quân
    integrations/llm/     Quân   (LlmGateway)
  tests/{core,auth,library,search,albums,assistant}/
```

- Mỗi module cung cấp router và service của mình; Cương đăng ký router vào `main.py`.
- Module khác gọi nhau qua port đã thống nhất (đọc ảnh có kiểm tra quyền của Phúc, SearchPort của Huy, danh tính của Cương), không truy cập thẳng bảng của module khác.
- Owner lấy từ phiên đã xác thực, không nhận từ body.

## Quy ước chung

- Mỗi service có `.venv/` riêng nằm ngoài Git; khóa phiên bản phụ thuộc sau khi smoke test trên Windows.
- Đọc cấu hình từ biến môi trường hoặc `.env` ở máy chạy; tên biến khai báo trong [`.env.example`](../.env.example) ở gốc repo. File chia nhóm theo chủ module; thêm hoặc đổi biến thì sửa đúng nhóm của mình trong cùng PR với mã đọc biến đó.
- Chạy test trong thư mục service: `python -m pytest tests`.
- Không commit checkpoint, trọng số, cache mô hình hay log chứa dữ liệu người dùng.
