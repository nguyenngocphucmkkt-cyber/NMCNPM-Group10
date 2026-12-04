# TC-U006-04 · U006 · Hai yêu cầu đồng thời vượt phần còn lại → used + reserved không vượt quota

> Bằng chứng **tiền kiểm mức API + PostgreSQL**. Ca nghiệm thu trên hệ thống thật (Android → ngrok → API → Supabase Storage/DB) **chưa chạy (NOT RUN)**: chưa ghép nền Backend của Cương vào nhánh, chưa có shell Android của Huy, chưa chạy với Supabase. Không dùng kết quả này để ghi Passed cho ca nghiệm thu.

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
| Result (nghiệm thu hệ thống thật) | NOT RUN — chờ ghép nền Cương, Storage thật, Android; người chạy chéo: Cương |
