# TC-U006-03 · U006 · Hai ảnh cùng tên → giữ cả hai, tên thứ hai có ` (1)`

| Field | Specification |
|---|---|
| Test case | TC-U006-03 |
| Related Use case | U006 |
| Context | A đã đăng nhập; tên thử chưa có trong thư viện. |
| Input Data | Hai JPEG khác byte, cùng tên. |
| Expected Output | Hai mã ảnh khác nhau; ảnh sau có “ (1)” trước đuôi; dung lượng tăng bằng tổng hai tệp. |
| Actual Output | Hai mã khác nhau; tên “bien 430867.jpg” và “bien 430867 (1).jpg”; dung lượng tăng 3662 byte, bằng tổng hai tệp. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:02 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Tải lần lượt hai tệp cùng tên.
2. Đọc tên, mã ảnh và dung lượng.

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
| Context | A đã đăng nhập, đủ quota, thư viện trống. |
| Input Data | Hai JPEG tổng hợp khác màu (khác nội dung), cùng tên `bien.jpg`. |
| Test steps | Tải tệp 1; tải tệp 2; tra quota; xin URL cả hai ảnh. |
| Expected Output | Hai photoId khác nhau, tên `bien.jpg` và `bien (1).jpg`, usedBytes = tổng byte hai tệp. |
| Actual Output (tiền kiểm) | Tên/ID: `bien.jpg` (8406c416…), `bien (1).jpg` (369f68a9…); usedBytes 1308 = tổng 1308. |
| Result (tiền kiểm API/DB, Storage giả) | Passed — test tự động `test_tc_u006_03_same_name_keeps_both` |
