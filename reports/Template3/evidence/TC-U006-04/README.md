# TC-U006-04 · U006 · Hai yêu cầu đồng thời vượt phần còn lại → used + reserved không vượt quota

| Field | Specification |
|---|---|
| Test case | TC-U006-04 |
| Related Use case | U006 |
| Context | B đã đăng nhập; phần còn lại đủ cho một lô, không đủ cho hai. |
| Input Data | Hai lô gửi cùng lúc, mỗi lô chiếm khoảng 60% phần còn lại. |
| Expected Output | Một lô được nhận, lô kia bị từ chối; đã dùng + giữ chỗ không vượt hạn mức. |
| Actual Output | HTTP 200 và 507; đã dùng + giữ chỗ = 62915292 ≤ 104857600 byte. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:02 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Đọc hạn mức.
2. Hai luồng giữ chỗ cùng lúc.
3. Đọc lại hạn mức.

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
| Context | A có quota 1.000.000 byte (fixture), chưa dùng. |
| Input Data | Hai lô đồng thời, mỗi lô một mục 600.000 byte. |
| Test steps | Hai luồng gọi POST /v1/uploads cùng lúc (barrier) → tra quota. |
| Expected Output | Một lô 200, một lô 507 `QUOTA_EXCEEDED`; used + reserved ≤ limit. |
| Actual Output (tiền kiểm) | HTTP [200, 507]; used 0 + reserved 600000 = 600000 ≤ 1000000. |
| Result (tiền kiểm API/DB, Storage giả) | Passed — test tự động `test_tc_u006_04_concurrent_reservations_never_exceed_quota, test_quota_boundary_exact_and_one_byte_over` |
