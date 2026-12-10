# TC-U006-01 · U006 · JPEG hợp lệ → lưu một ảnh, quota tăng đúng byte

> Bằng chứng lịch sử của lượt **tiền kiểm API + PostgreSQL ngày 04/12/2026**, với Storage và danh tính giả. Trạng thái NOT RUN bên dưới thuộc lượt này; không dùng để kết luận nghiệm thu Android/Supabase. Kết quả bản ghép hiện tại xem [báo cáo Template3](../../Template3-KiemThu.md).

**Ngày chạy:** 04/12/2026 khoảng 01:40 (UTC+7), do AI agent chạy trong môi trường làm việc riêng (Linux), không phải máy demo.

**SHA nền:** `5d6dc18` (nhánh `feature/phuc-library-contract`) + thay đổi **chưa commit** của lát cắt thư viện/worker. Không có SHA riêng cho mã mới.

| Phụ thuộc | Chế độ |
|---|---|
| PostgreSQL | **Thật**: PostgreSQL 16.15 cục bộ + pgvector 0.6.0 + PostGIS 3.4.2, schema tạm `test_library_<hex>`; prerequisite 001/002 bản rút gọn cho test (lượt khác chạy với 001/002 thật của Cương, cùng kết quả). Không phải Supabase. |
| Storage | **Giả**: `InMemoryStorageGateway`. |
| Xác thực | **Giả**: header `X-Test-Owner` chỉ có trong app test. |
| Android | Không dùng (gọi API bằng TestClient). |

**Lệnh:** script tạm ngoài repo gọi đúng router/service để in Actual Output, và test tự động tương ứng trong `services/backend/tests/library/test_upload_api.py`: `LIBRARY_TEST_DATABASE_URL=<DSN> python -m pytest services/backend/tests/library -q` → 26 passed, 2 skipped (hai ca bị skip: ghép với nền Cương chưa có trên nhánh, Storage thật chưa bật). Trong bản sao có nền Cương, cùng bộ test: 27 passed, 1 skipped.

| Mục | Nội dung |
|---|---|
| Related Use case | U006 |
| Context | A đã có tài khoản, quota 10 MiB (fixture), thư viện trống. |
| Input Data | Một JPEG tổng hợp 40×30 px, tên `bien.jpg`. |
| Test steps | POST /v1/uploads giữ chỗ → PUT byte → GET /v1/me/quota; đếm image_jobs. |
| Expected Output | HTTP 200, tên `bien.jpg`, usedBytes = số byte tệp, reservedBytes = 0, có 3 job PENDING. |
| Actual Output (tiền kiểm) | HTTP 200, tên `bien.jpg`, photoId `5c47e735…`, tệp 654 byte, usedBytes 654, reservedBytes 0, job: EMBEDDING:PENDING, METADATA:PENDING, OCR:PENDING. |
| Result (tiền kiểm API/DB, Storage giả) | Passed — test tự động `test_tc_u006_01_valid_jpeg_stored_and_quota_exact` |
| Result (nghiệm thu hệ thống thật) | NOT RUN — chờ ghép nền Cương, Storage thật, Android; người chạy chéo: Cương |
