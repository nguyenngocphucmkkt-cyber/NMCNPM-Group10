# Module thư viện ảnh · Ngọc Phúc

U006 (tải ảnh), U007 (xem thư viện/chi tiết), U015 (dung lượng).
[Hợp đồng API](../../../../contracts/openapi/library.yaml) · [Migration 003](../../../../db/migrations/003_library.sql).

## Thành phần và điểm ghép

| File | Vai trò |
|---|---|
| `router.py` | Sáu operation thư viện; nhận owner từ phiên xác thực của Backend. |
| `service.py` | Giữ chỗ quota, nhận tệp, đọc ảnh, ký URL; `PostgresPhotoAccess` dùng cho album và trợ lý. |
| `repository.py` | SQL cho photos, upload_items, image_jobs và quota. |
| `storage.py` | SupabaseStorageGateway; InMemoryStorageGateway dành cho test. |
| `cleanup.py` | Dọn tệp qua upload_cleanup_tasks, lease/backoff và lifespan router. |
| `images.py` | Giải mã JPEG/PNG, giới hạn pixel, tạo thumbnail cạnh dài 512. |
| `requests_port.py` | Ghi processing_requests qua api.core.requests; adapter local dùng khi test độc lập. |

Bản ghép đã đăng ký thư viện trong `api/composition.py`, dùng `current_identity` của phần tài khoản và PostgreSQL UnitOfWork chung. `api/main.py` mở các module; `/health/ready` kiểm đủ migration 001–007. Pillow đã có trong phụ thuộc Backend. Không cần chép thêm router hoặc mã khởi tạo vào entrypoint.

Luồng tải một mục:

1. Khóa tài khoản/mục, giữ chỗ quota, cấp attempt_id và key riêng `<owner>/<photo>/<attempt>/original.<ext>`; ghi việc dọn ARMED.
2. Ngoài giao dịch DB, kiểm byte và giải mã ảnh rồi ghi bản gốc/thumbnail.
3. Khóa lại tài khoản/mục; chỉ commit đúng lượt đang UPLOADING. Ghi photos, ba image_jobs, used_bytes và trạng thái STORED; việc dọn của lượt thắng thành DONE.

Gửi lại mục STORED cùng SHA-256 trả cùng photoId, khác byte trả 409. Lượt cũ không thể ghi đè key của lượt mới. Khi mất phản hồi commit, service đọc lại trạng thái trước khi quyết định dọn. Lỗi Storage để lại CLEANUP_PENDING và tác vụ có backoff 30/60/120/300/600 giây; chỉ trả giữ chỗ một lần sau khi dọn xong. Key đang được photos tham chiếu không bị xóa.

## Cổng dùng chung

- Album/trợ lý dùng `PostgresPhotoAccess`, không tự cấp URL cho ảnh không thuộc tài khoản hoặc không ACTIVE.
- Search đọc view `library_search_photos` của migration 003; vẫn lọc owner, lifecycle và cả ba trạng thái phân tích. View không lộ storage_key/thumbnail_key và không cấp quyền client.
- Worker ghi metadata, OCR chuẩn hóa và embedding. Từ khóa OCR được chuẩn hóa cùng quy tắc bỏ dấu, `đ→d`, chữ thường.

## Kiểm thử

Trong `services/backend`, cài phụ thuộc test vào môi trường riêng bằng `python -m pip install -e ".[test]"`, rồi chạy:

```powershell
$env:LIBRARY_TEST_DATABASE_URL = '<DSN PostgreSQL test riêng có vector và PostGIS>'
.\.venv\Scripts\python.exe -m pytest tests/library -q
```

Không cấu hình DSN thì các ca DB bị bỏ qua. `test_core_wiring.py` kiểm router với xác thực phiên; `test_p1_regressions.py` kiểm upload cạnh tranh, mất phản hồi và dọn tệp. Storage thật chỉ chạy khi bật `LIBRARY_LIVE_STORAGE=1` và đã chọn bucket test riêng theo cấu hình local.

[Runbook và cách chạy lại](../../../../docs/demo-runbook-phuc.md). Ngày 08/12/2026, [hai ca PE-Core đạt](../../../../reports/Template3/evidence/pe-core/20261208T074738Z_274ec308.json) qua API TestClient, PostgreSQL 17.6, worker/OCR và PE-Core thật. Storage dùng đĩa local, bản dịch cố định; Huy chưa chạy chéo. Lượt này không thay kết quả Supabase Storage hoặc kiểm thử Android.

## Giới hạn cần theo dõi

- Dọn tệp chạy trong mỗi tiến trình API có router, mặc định 30 giây/lần. Lượt truyền đã chết nhưng ghi Storage quá muộn sau khi việc dọn DONE có thể để lại tệp mồ côi trong namespace riêng; chưa có bộ quét định kỳ.
- expiresAt dùng giờ API trước khi ký, có thể sớm hơn hạn Storage vài mili giây.
- Đổi tên, xóa và yêu thích ảnh chưa có API trong module này.
