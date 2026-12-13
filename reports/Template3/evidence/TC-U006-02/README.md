# TC-U006-02 · U006 · Tệp đuôi JPG hỏng → báo mục lỗi, không ghi ảnh hoàn tất

| Field | Specification |
|---|---|
| Test case | TC-U006-02 |
| Related Use case | U006 |
| Context | A đã đăng nhập, còn hạn mức. |
| Input Data | `demo/fixtures/images/invalid/corrupt.jpg`. |
| Expected Output | Báo lỗi ở mục đó; không có ảnh hoàn tất; dung lượng đã dùng không đổi. |
| Actual Output | HTTP 422 INVALID_IMAGE: “Không nhận dạng được ảnh JPEG/PNG.”; số ảnh và dung lượng đã dùng không đổi. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:02 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Ghi dung lượng và số ảnh.
2. Giữ chỗ, gửi tệp hỏng.
3. Đọc lại.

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
| Context | A có quota trống. |
| Input Data | 120 byte đầu của một JPEG (bị cắt cụt), tên `hong.jpg`. |
| Test steps | Giữ chỗ 120 byte → PUT → tra số ảnh và quota. |
| Expected Output | 422 `INVALID_IMAGE` retryable=false; 0 ảnh; giữ chỗ được trả (reserved 0, used 0); Storage không có tệp. |
| Actual Output (tiền kiểm) | HTTP 422, `INVALID_IMAGE` retryable=false, số ảnh 0, used 0, reserved 0. |
| Result (tiền kiểm API/DB, Storage giả) | Passed — test tự động `test_tc_u006_02_corrupt_jpg_reported_and_reservation_released` |
