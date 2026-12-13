# TC-U006-01 · U006 · JPEG hợp lệ → lưu một ảnh, quota tăng đúng byte

| Field | Specification |
|---|---|
| Test case | TC-U006-01 |
| Related Use case | U006 |
| Context | A đã đăng nhập, còn hạn mức. |
| Input Data | Một tệp JPEG hợp lệ tạo ngay trước khi chạy. |
| Expected Output | Lưu một ảnh; dung lượng đã dùng tăng đúng số byte; tải về đúng byte gốc. |
| Actual Output | Đã dùng tăng 1833 byte, bằng kích thước tệp; byte tải về khớp bản gốc. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:02 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Ghi hạn mức.
2. Tải ảnh.
3. Ghi lại hạn mức.
4. Mở URL ký và so byte.

## Lượt tiền kiểm 04/12/2026

> Bằng chứng lịch sử của lượt **tiền kiểm API + PostgreSQL ngày 04/12/2026**, với Storage và danh tính giả. Không dùng để kết luận nghiệm thu Android/Supabase.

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
