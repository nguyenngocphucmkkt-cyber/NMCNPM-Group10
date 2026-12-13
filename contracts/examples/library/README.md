# Ví dụ hợp đồng thư viện ảnh

Mỗi operation trong `../../openapi/library.yaml` có một file `.success.json` và một file `.error.json`. File chứa operationId, method, path mẫu, HTTP status và body. Path dùng placeholder để bộ kiểm thử thay bằng ID của fixture.

Bộ UUID mẫu: requestId = `11111111-1111-4111-8111-111111111111`, itemId = `22222222-2222-4222-8222-222222222222`, photoId = `33333333-3333-4333-8333-333333333333`. Thời gian, ảnh và URL là dữ liệu tổng hợp phục vụ kiểm thử.

Sáu operation phục vụ giữ chỗ tải ảnh, gửi từng ảnh, liệt kê ảnh, xem thông tin ảnh, xin URL và xem dung lượng. Hợp đồng được ghép trong `contracts/openapi/root.yaml`. Backend ở `services/backend/api/library/`; Android ở `feature/library`.

Trạng thái tải ảnh công khai gồm `PENDING`, `UPLOADING`, `STORED`, `FAILED`. Backend ánh xạ `RESERVED` thành `PENDING` và `CLEANUP_PENDING` thành `FAILED`; các trạng thái nội bộ này không được trả thẳng cho app. Mã lỗi 401 là `INVALID_SESSION`, xung đột mã yêu cầu là `IDEMPOTENCY_CONFLICT`.

Các điều kiện phải kiểm bằng triển khai thật: replay không cộng quota hai lần, cùng requestId khác input trả 409, hai ảnh trùng tên, quota cạnh tranh, item lỗi được retry, bù trừ Storage/DB, đọc chéo tài khoản và chặn URL ảnh DELETING. Kiểm schema ví dụ chỉ kiểm cấu trúc, không chứng minh các điều kiện nghiệp vụ này.
