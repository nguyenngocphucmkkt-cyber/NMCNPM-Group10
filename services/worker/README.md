# Worker phân tích ảnh · Ngọc Phúc

Tiến trình Python riêng, không mở cổng, xử lý **tuần tự một job** trong `image_jobs`: METADATA (Pillow/EXIF), OCR (PaddleOCR CPU Việt/Anh), EMBEDDING (gọi dịch vụ mô hình của Huy qua loopback). Không nạp PE-Core/Torch, không tạo thumbnail, không ghi/xóa tệp người dùng.

Ngày 08/12/2026 đã chạy đủ METADATA/OCR/EMBEDDING cho hai ảnh mẫu trên Windows, PostgreSQL 17.6, PaddleOCR CPU và PE-Core thật trên RTX 2050. Storage dùng thư mục local; Huy chưa chạy chéo. Kết quả và giới hạn: [runbook](../../docs/demo-runbook-phuc.md).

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

## Giao thức với dịch vụ mô hình

```text
POST {MODEL_SERVICE_URL}/encode/image          MODEL_SERVICE_URL phải là http://127.0.0.1 / localhost / ::1
Content-Type: image/jpeg | image/png           thân là byte ảnh
200 {"vector": [1024 số], "model": "PE-Core-L14-336", "revision": "<MODEL_REVISION>"}
POST {MODEL_SERVICE_URL}/tokenize {"text":"a"}  → {"model","revision","tokenCount"}: probe sẵn sàng của preflight/start.ps1
lỗi {"code": "...", "message": "...", "retryable": bool}; thiếu VRAM: code MODEL_OUT_OF_MEMORY (HTTP 503); 413/415/422 → MODEL_REJECTED_INPUT, không retry
```

Worker từ chối chạy bước EMBEDDING nếu `MODEL_REVISION` trống hoặc còn placeholder. `model` trong phản hồi là tên logic `PE-Core-L14-336` theo [hợp đồng](../../contracts/model.yaml); `MODEL_CHECKPOINT` có thể là đường dẫn trọng số cục bộ. Kiểm sẵn sàng bằng POST `/tokenize` (entrypoint `server:app`). `test_model_handoff.py` dùng encoder giả để kiểm wire format; lượt [PE-Core thật ngày 08/12](../../reports/Template3/evidence/pe-core/20261208T074738Z_274ec308.json) xác nhận worker nhận vector 1024 chiều đúng revision.

## Cài và chạy trên Windows (máy demo)

```powershell
cd services\worker
py -3.13 -m venv .venv                     # Worker dùng Python 3.12 hoặc 3.13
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

## Tích hợp

- Backend đã ghép các module qua `api/composition.py`; bản hệ thống dùng đủ migration 001–007. Worker dùng cùng DB/schema test với Backend.
- Chạy PE-Core ở loopback trước khi mở worker; không nạp thêm một bản model trong worker. Worker xử lý EXIF orientation trước khi gửi ảnh.
- Danh mục và nguồn 34 tỉnh ở [seed tỉnh](../../db/seed/phuc_provinces/README.md). Bảng rỗng vẫn cho đọc GPS nhưng chưa gán được tỉnh.
- Luồng Supabase Storage thật và Android phải kiểm trong buổi diễn tập; kết quả Storage local không thay cho bước này.


## Kiểm OCR thật trên máy Phúc (04/12/2026)

Đã chạy `python services/worker/tests/windows_ocr_check.py` từ gốc repo trên Windows/Python 3.13.17: metadata 18/18, OCR ba ảnh kiểm soát PASS theo chuỗi chuẩn hóa không dấu. Lượt này dùng PaddleOCR 3.8.0, PaddlePaddle 3.3.1, PaddleX 3.8.0, Pillow 13.0.0; PP-OCRv6_medium_det/rec, CPU. Tiếng Việt nhận BIÉN NHA TRANG thay vì BIỂN NHA TRANG, cùng chuẩn hóa `bien nha trang`; không khẳng định đúng toàn bộ dấu. [Bằng chứng cuối lượt 04/12](../../reports/Template3/evidence/TC-U006-05/windows-ocr-20261204T155059432319Z.json). Bản hiện tại dùng small_det; helper đã cập nhật tên model cache tương ứng.

PaddlePaddle 3.3.1 có lỗi PIR/oneDNN trên pipeline này; adapter dùng enable_mkldnn=False, vẫn suy luận CPU với trọng số thật. Helper xử lý cache model có đường dẫn tiếng Việt bằng bản sao tạm đường dẫn ASCII, giới hạn tiến trình OCR 180 giây và giữ cache tải về ngoài repo. Không đổi driver, không hạ phiên bản phụ thuộc, không dùng GPU. Với worker vận hành, đặt cache model tại đường dẫn ASCII có quyền ghi; helper chẩn đoán không thay cấu hình Windows hệ thống.
