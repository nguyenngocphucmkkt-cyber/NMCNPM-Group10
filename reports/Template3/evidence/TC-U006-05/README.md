# TC-U006-05 · U006 · Lô có một mục lỗi tạm thời → chỉ thử lại mục đó, quota tính một lần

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
| Context | A có quota trống. |
| Input Data | Lô 2 mục: `a.jpg` (JPEG) và `b.png` (PNG); Storage giả lỗi tạm thời khi ghi bản gốc của `b.png`. |
| Test steps | PUT a.jpg → PUT b.png (lỗi) → tra lô → PUT lại b.png → PUT lại a.jpg (replay) → tra quota, đếm ảnh/job. |
| Expected Output | b.png lỗi 503 `STORAGE_UNAVAILABLE` retryable=true, lô PARTIAL, giữ chỗ của b.png được trả; retry thành công; replay a.jpg trả cùng photoId; usedBytes = tổng hai tệp; 2 ảnh, 6 job. |
| Actual Output (tiền kiểm) | Lỗi `STORAGE_UNAVAILABLE` retryable=true, lô PARTIAL, quota sau lỗi used 654 reserved 0; retry HTTP 200; replay cùng photoId: True; usedBytes cuối 740 = tổng 740; 2 ảnh, 6 job. |
| Result (tiền kiểm API/DB, Storage giả) | Passed — test tự động `test_tc_u006_05_retry_only_failed_item_counts_quota_once` |
| Result (nghiệm thu hệ thống thật) | NOT RUN — chờ ghép nền Cương, Storage thật, Android; người chạy chéo: Cương |


### Tiền kiểm OCR thật bổ sung 04/12

[`windows-ocr-20261204T155059432319Z.json`](windows-ocr-20261204T155059432319Z.json): metadata 18/18 và OCR CPU 3/3 theo chuỗi chuẩn hóa không dấu đạt trên Windows. Tiếng Việt có một dấu nhận sai (BIÉN/BIỂN), cùng chuẩn hóa. Giữ [`windows-ocr-20261204T154406625116Z.json`](windows-ocr-20261204T154406625116Z.json) làm bằng chứng lỗi trước khi sửa. Các bản chẩn đoán trung gian được lưu riêng, vẫn truy được trong lịch sử Git. Kết quả OCR độc lập không thay cho nghiệm thu Android/Supabase; trạng thái hệ thống hiện tại xem [báo cáo Template3](../../Template3-KiemThu.md).
