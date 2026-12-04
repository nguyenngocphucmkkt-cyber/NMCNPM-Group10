# Ví dụ hợp đồng thư viện – bản nháp v1

Phúc sở hữu thư mục này. Mỗi operation trong `../../openapi/library.yaml` có một file `.success.json` và một file `.error.json`. File chứa operationId, method, path mẫu, HTTP status và body; body là payload cần kiểm theo response schema. Path còn placeholder để harness thay bằng ID của fixture.

Bộ UUID tổng hợp tạm: requestId R1 = `11111111-1111-4111-8111-111111111111`, itemId I = `22222222-2222-4222-8222-222222222222`, photoId P = `33333333-3333-4333-8333-333333333333`. Cần thống nhất với Cương/Huy/Quân khi có fixture dùng chung; chưa có R2/A1 vì không thuộc ví dụ miền này. Các mốc thời gian, ảnh và URL là dữ liệu mẫu, không phải kết quả chạy thật.

Cương giữ harness `tests/contract/`, root và common. Tài liệu library tạm thời là OpenAPI độc lập để review được khi root/common chưa có; tên schema mang tiền tố Library để tránh đụng tên. Khi ghép, Cương chọn security scheme chung và gom paths/components; Phúc đồng bộ tham chiếu trong PR liên quan. Không tự ghi đè root/common.

Phạm vi PR: sáu operation phục vụ U006/U007/U015. Chưa có endpoint đổi tên/xóa ảnh; bổ sung ở PR sau. Enum upload/processing và mã lỗi chi tiết là đề xuất cần Quân review, không coi đã khóa.

Các điều kiện phải kiểm bằng triển khai thật: replay không cộng quota hai lần, cùng requestId khác input trả 409, hai ảnh trùng tên, quota cạnh tranh, item lỗi được retry, bù trừ Storage/DB, đọc chéo tài khoản và chặn URL ảnh DELETING. Kiểm schema ví dụ chỉ kiểm cấu trúc, không chứng minh các điều kiện nghiệp vụ này.

Rà soát 04/12/2026 (AI agent hỗ trợ Phúc): đổi mã 401 thành `INVALID_SESSION` và 409 trùng `requestId` thành `IDEMPOTENCY_CONFLICT` cho khớp nền Backend của Cương (`origin/feature/auth-session`); thêm 507 cho PUT khi mục lỗi cần giữ chỗ lại. Producer `services/backend/api/library/` và consumer Android `feature/library` đã đối chiếu schema/ví dụ bằng test tự động (máy chủ giả/DB test); vẫn chờ Quân review và harness `tests/contract/` của Cương.
