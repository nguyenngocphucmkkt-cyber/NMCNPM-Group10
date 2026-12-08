# Worker phân tích ảnh · Ngọc Phúc

Tiến trình Python riêng, không mở cổng, xử lý **tuần tự một job** trong `image_jobs`: METADATA (Pillow/EXIF), OCR (PaddleOCR CPU Việt/Anh), EMBEDDING (gọi dịch vụ mô hình của Huy qua loopback). Không nạp PE-Core/Torch, không tạo thumbnail, không ghi/xóa tệp người dùng.

> Bản do AI agent hỗ trợ viết ngày 04/12/2026, **chưa được Quân review**. Đã chạy PaddleOCR thật trên Windows CPU với ba ảnh kiểm soát (so khớp văn bản chuẩn hóa không dấu); Supabase và dịch vụ PE-Core thật chưa chạy. Trạng thái chi tiết: [`docs/demo-runbook-phuc.md`](../../docs/demo-runbook-phuc.md).

## Cấu trúc

| File | Vai trò |
|---|---|
| `image_worker/imaging.py` | Mở ảnh an toàn (JPEG/PNG, giới hạn pixel), EXIF ngày chụp/GPS/orientation, ảnh RGB đã xoay. |
| `image_worker/ocr.py` | Cổng `OcrEngine`; `PaddleOcrEngine` import trễ, khởi tạo **một lần mỗi tiến trình**; `normalize_text`. |
| `image_worker/encoder.py` | `ModelServiceClient` gọi `POST /encode/image`, timeout có giới hạn, transport tiêm được; kiểm vector. |
| `image_worker/storage.py` | `SupabaseStorageReader` chỉ đọc tệp gốc. |
| `image_worker/steps.py` | Ba bước độc lập, trả `StepResult`; mọi lỗi thành `ProcessingError`. |
| `image_worker/queue.py` | `PostgresJobRepository`: claim/heartbeat/complete/fail/recover/requeue theo T2 §3.3.24. |
| `image_worker/runner.py` | Vòng lặp + thread heartbeat; mất lease thì bỏ kết quả. Ghi tệp trạng thái không chứa bí mật. |
| `image_worker/errors.py` | Mã lỗi và quy tắc `retryable`. |

## Quy tắc dữ liệu đã cài

- **EXIF:** ngày chụp chỉ lấy `DateTimeOriginal`, rồi `DateTimeDigitized`; không dùng `DateTime` (thời điểm sửa tệp) hay ngày tải lên. Có `OffsetTimeOriginal/Digitized` thì dùng offset đó (`timezone_source=EXIF_OFFSET`). Thiếu offset thì hiểu là UTC+7 theo T2 §4.2 (`ASSUMED_UTC+7_T2`); đây là quy ước thiết kế, không phải múi giờ đọc từ tệp. Ngày sai lịch/toàn số 0 → `null`.
- **GPS:** chỉ nhận đủ cặp vĩ/kinh độ hợp lệ (ref N/S/E/W, phút/giây < 60, trong phạm vi). Thiếu hoặc hỏng → cả hai `null`. Tỉnh/thành do PostGIS đối chiếu trong `complete()`; bảng `provinces` rỗng thì `province_code = null` (xem [seed tỉnh](../../db/seed/phuc_provinces/README.md)).
- **Thiếu EXIF/GPS hoặc ảnh không chữ là `SUCCEEDED`** với giá trị rỗng/`""`.
- **Orientation:** OCR nhận ảnh đã xoay. Encoder nhận nguyên byte gốc nếu orientation = 1; nếu 2–8 hoặc ảnh trên 40 triệu điểm ảnh thì gửi PNG của ảnh đã xoay, thu về cạnh dài 2048 (dịch vụ mô hình nhận tối đa 20 MiB), để vector khớp hướng người dùng thấy mà không phụ thuộc dịch vụ mô hình có đọc EXIF.
- **OCR:** `PP-OCRv6_small_det` và `PP-OCRv6_medium_rec`, ảnh được thu về cạnh dài tối đa 1280 điểm ảnh. Ảnh 12 MP trên CPU mất khoảng 11 giây; trước khi thu nhỏ là khoảng 17 phút và làm mất lease. Mô hình vẫn có thể bỏ ký tự tiếng Việt, nhất là chữ nhỏ (“Hội An” có lúc thành “Hi An”).
- **Ảnh hỏng/định dạng khác JPEG-PNG/vượt `WORKER_MAX_IMAGE_PIXELS`:** `IMAGE_*`, không tự thử lại.

### Lỗi và thử lại

| Mã | Tự thử lại | Nguồn |
|---|---|---|
| `IMAGE_CORRUPT`, `IMAGE_UNSUPPORTED`, `IMAGE_TOO_LARGE` | Không | Tệp |
| `STORAGE_NOT_FOUND`, `STORAGE_FORBIDDEN` | Không | Thiếu tệp/thiếu quyền |
| `STORAGE_UNAVAILABLE` | Có (5xx, 429, mạng) | Storage |
| `MODEL_OUT_OF_MEMORY` | **Không**, kể cả khi dịch vụ báo `retryable=true` | Dịch vụ mô hình |
| `MODEL_TIMEOUT`, `MODEL_UNAVAILABLE` | Có | Dịch vụ mô hình |
| `MODEL_BAD_RESPONSE` (sai chiều, NaN/vô cực, không phải số), `MODEL_MISMATCH` (sai model/revision), `MODEL_REJECTED_INPUT` | Không | Dịch vụ mô hình |
| `OCR_FAILED` | Có | Paddle lỗi khi suy luận |
| `OCR_UNAVAILABLE` | Không nếu chưa cài; có nếu khởi tạo lỗi (tải model) | Môi trường |
| `WORKER_LEASE_EXPIRED` | Có, cùng ngân sách lượt | Khôi phục lease |
| `INTERNAL_ERROR` | Có (giới hạn 3 lần) | Lỗi chưa phân loại; chỉ ghi tên lớp lỗi |

Lịch: tối đa `MAX_JOB_ATTEMPTS=3` lần tính cả lần đầu; lỗi tạm lần 1 chờ 5 s, lần 2 chờ 15 s (giờ DB); lần 3 → `FAILED`. Mỗi bước là một job riêng nên bước đã `SUCCEEDED` không bị chạy lại. Bước `FAILED` chỉ mở lại bằng lệnh vận hành `requeue` (tạo job mới, giữ job cũ).

## Giao thức với dịch vụ mô hình (đối chiếu `contracts/model.yaml` nhánh Huy e625945)

```text
POST {MODEL_SERVICE_URL}/encode/image          MODEL_SERVICE_URL phải là http://127.0.0.1 / localhost / ::1
Content-Type: image/jpeg | image/png           thân là byte ảnh
200 {"vector": [1024 số], "model": "PE-Core-L14-336", "revision": "<MODEL_REVISION>"}
POST {MODEL_SERVICE_URL}/tokenize {"text":"a"}  → {"model","revision","tokenCount"}: probe sẵn sàng của preflight/start.ps1
lỗi {"code": "...", "message": "...", "retryable": bool}; thiếu VRAM: code MODEL_OUT_OF_MEMORY (HTTP 503); 413/415/422 → MODEL_REJECTED_INPUT, không retry
```

Worker từ chối chạy bước EMBEDDING nếu `MODEL_REVISION` trống hoặc còn placeholder. `model` trong phản hồi là tên logic `PE-Core-L14-336` theo hợp đồng; `MODEL_CHECKPOINT` có thể là đường dẫn tệp trọng số cục bộ và không được dùng làm tên model kỳ vọng. Dịch vụ mô hình không có `/health/ready`; sẵn sàng được kiểm bằng POST `/tokenize` (entrypoint `server:app`). Đã kiểm bằng `services/backend/tests/library/test_model_handoff.py` với `server.py` nguyên bản của Huy và encoder **giả** được tiêm (2 passed); **chưa chạy model/GPU thật**.

## Cài và chạy trên Windows (máy demo)

```powershell
cd services\worker
py -3.12 -m venv .venv                     # PaddlePaddle 3.3.1 có wheel CPU cho Python 3.9–3.13
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m pytest tests -q          # unit test, không cần DB/Paddle

# OCR thật (cài ~vài trăm MB; lần chạy đầu PaddleOCR tự tải mô hình PP-OCRv6 về thư mục người dùng):
.\.venv\Scripts\python.exe -m pip install -e ".[ocr]"
$env:WORKER_LIVE_OCR = "1"
.\.venv\Scripts\python.exe -m image_worker analyze ..\..\demo\private\anh-mau.jpg --show-text

# Kiểm cấu hình (đọc .env ở gốc repo, in bản đã che bí mật):
.\.venv\Scripts\python.exe -m image_worker check
# Chạy hàng đợi (APP_ENV=test dùng TEST_DATABASE_URL/TEST_DATABASE_SCHEMA và TEST_STORAGE_BUCKET):
.\.venv\Scripts\python.exe -m image_worker run
# Vận hành viên mở lại một bước FAILED sau khi xử lý nguyên nhân:
.\.venv\Scripts\python.exe -m image_worker requeue --photo-id <uuid> --step EMBEDDING
```

`run` cần: migration 001–003 đã áp dụng, `SUPABASE_URL` + khóa máy chủ, `MODEL_REVISION` đã kiểm chứng, PaddleOCR cài được. Worker ghi `services/worker/.run/worker-status.json` (pid, trạng thái, kết quả gần nhất, adapter thật/fake, revision) cho `scripts/demo/start.ps1`.

## Test

| Lệnh | Phụ thuộc | Chứng minh |
|---|---|---|
| `python -m pytest tests -q` | Không | EXIF, ảnh hỏng, giới hạn pixel, adapter OCR với **PaddleOCR giả**, encoder với **HTTP giả** (vector sai chiều/NaN/sai revision, OOM, timeout), cấu hình, Storage reader với **HTTP giả**. |
| `WORKER_TEST_DATABASE_URL=<DSN> python -m pytest tests -q` | PostgreSQL có `vector` + `postgis` | Hàng đợi trên DB thật: lease theo giờ DB, token mới, lease cũ không ghi được, hai claim đồng thời, ảnh DELETING, lịch 5/15 s, OOM, requeue. Vòng lặp worker với Storage/OCR/encoder **giả**. |
| `WORKER_PREREQ_MIGRATIONS_DIR=<thư mục có 001/002>` | Như trên | Dùng 001/002 thật của Cương thay bản rút gọn khi chúng chưa có trên nhánh. |

Không có DSN thì ca DB bị skip, không thay bằng SQLite. Unit test đạt **không** chứng minh OCR/encoder/Storage thật.

## Phụ thuộc liên miền còn thiếu

- **Huy:** `contracts/model.yaml`, dịch vụ `/encode/image` chạy trên máy demo, `MODEL_REVISION` thật; xác nhận dịch vụ có/không áp EXIF orientation.
- **Cương:** 001/002 trên `dev` (worker test hiện dùng bản rút gọn hoặc thư mục chỉ định); quy ước `TEST_DATABASE_SCHEMA` cho worker giống Backend.
- **Nhóm:** nguồn ranh giới tỉnh và bộ mã tỉnh dùng chung.


## Kiểm OCR thật trên máy Phúc (04/12/2026)

Đã chạy `python services/worker/tests/windows_ocr_check.py` từ gốc repo trên Windows/Python 3.13.17: metadata 18/18, OCR ba ảnh kiểm soát PASS theo văn bản chuẩn hóa dùng cho tìm kiếm. PaddleOCR 3.8.0, PaddlePaddle 3.3.1, PaddleX 3.8.0, Pillow 13.0.0; PP-OCRv6_medium_det/rec, CPU. Ảnh tiếng Việt nhận BIÉN NHA TRANG thay vì BIỂN NHA TRANG, nhưng cùng chuẩn hóa bien nha trang; không khẳng định dấu tiếng Việt nhận chính xác hoàn toàn. Bằng chứng JSON và thời gian ở TC-U006-05, runbook mục 17.

PaddlePaddle 3.3.1 có lỗi PIR/oneDNN trên pipeline này; adapter dùng enable_mkldnn=False, vẫn suy luận CPU với trọng số thật. Helper xử lý cache model có đường dẫn tiếng Việt bằng bản sao tạm đường dẫn ASCII, giới hạn tiến trình OCR 180 giây và giữ cache tải về ngoài repo. Không đổi driver, không hạ phiên bản phụ thuộc, không dùng GPU. Với worker vận hành, đặt cache model tại đường dẫn ASCII có quyền ghi; helper chẩn đoán không thay cấu hình Windows hệ thống.
