# Nhật ký sử dụng AI – Template 3

Đọc [AGENTS.md](../../AGENTS.md) để biết quy tắc ghi log.

**Template:** T03 – Kiểm thử và demo

**Thời gian ghi nhận:** 03/12/2026 03:01:41 – 06/12/2026 17:40:47 (UTC+7)

## W07 – 30/11/2026 đến 06/12/2026

| ID prompt | Timestamp (UTC+7) | Đường dẫn file liên quan | Thành viên | Mục đích sử dụng AI |
|---|---|---|---|---|
| T03-20261203-001 | 03/12/2026 03:01:41 | `.env.example`<br>`contracts/openapi/`<br>`contracts/examples/auth/`<br>`services/backend/`<br>`db/`<br>`tests/contract/`<br>`scripts/demo/bootstrap.ps1`<br>`demo/fixtures/accounts/` | Xuân Cương | Hỗ trợ xây dựng hợp đồng và triển khai tài khoản/nền Backend, kiểm thử local và ghi chú các điểm cần thống nhất. Phần cloud và ghép module đang chờ cấu hình/review. |
| T03-20261203-002 | 03/12/2026 03:08:57 | `services/backend/`<br>`scripts/demo/bootstrap.ps1` | Xuân Cương | Hỗ trợ tiếp tục triển khai và kiểm thử local, chuẩn bị hướng dẫn thiết lập Supabase cho lượt làm tiếp với người dùng. |
| T03-20261203-004 | 03/12/2026 20:16:37 | Không sửa file triển khai; tham chiếu `docs/TEMPLATE3-HANDOFF.md`, `contracts/openapi/`, `services/backend/README.md` | Xuân Cương | Hỗ trợ đối chiếu tiến độ với mốc 03/12, xác định hợp đồng còn thiếu và các bước bàn giao/review chưa hoàn tất. |
| T03-20261203-005 | 03/12/2026 20:20:13 | Không sửa file triển khai; tham chiếu `docs/TEMPLATE3-HANDOFF.md`, `contracts/openapi/`, `services/backend/README.md` | Xuân Cương | Hỗ trợ sắp xếp các bước hoàn thiện hợp đồng, bàn giao PR và chuẩn bị môi trường triển khai. |
| T03-20261203-006 | 03/12/2026 21:42:18 | `services/backend/README.md`<br>`services/backend/api/core/config.py` | Xuân Cương | Hỗ trợ kiểm tra kết nối với Google và Supabase. |
| T03-20261206-001 | 06/12/2026 02:35:12 | `services/backend/`<br>`tests/contract/`<br>`reports/Template3/evidence/auth-backend/` | Xuân Cương | Hỗ trợ triển khai và kiểm thử local phần tài khoản/nền Backend cho mốc 06/12, chuẩn bị bằng chứng và ghi chú các điểm tích hợp cần thống nhất. |
| T03-20261206-004 | 06/12/2026 14:29:45 | `.env` (local, không đưa vào Git)<br>`db/migrate.py`<br>`services/backend/`<br>`tests/contract/`<br>`reports/Template3/evidence/auth-backend/` | Xuân Cương | Hỗ trợ khởi tạo dữ liệu demo và kiểm tra luồng đăng nhập, làm mới phiên, đăng xuất trên Supabase. |
| T03-20261206-005 | 06/12/2026 16:17:31 | Không sửa file triển khai; tham chiếu PR thư viện/worker của Phúc và `services/backend/README.md` | Xuân Cương | Hỗ trợ kiểm tra tiến độ phần thư viện của Phúc và đánh giá khả năng thử upload qua Storage thật. |
| T03-20261206-006 | 06/12/2026 17:04:29 | `tests/contract/`<br>`services/backend/README.md`<br>`reports/Template3/evidence/auth-backend/` | Xuân Cương | Hỗ trợ ghép thử API thư viện với xác thực, DB và Storage thật, kiểm tra dữ liệu tải lên và dọn dữ liệu thử. |
