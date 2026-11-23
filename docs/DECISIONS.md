# Quyết định dự án

Ghi nhận những gì nhóm đã chốt và những vấn đề còn mở. Chỉ chuyển một mục sang "Đã chốt" khi cả nhóm đã thống nhất, kèm nguồn (báo cáo, biên bản họp hoặc Pull Request).

## Đã chốt

| Chủ đề | Quyết định | Nguồn |
|---|---|---|
| Đề tài | Hệ thống lưu trữ hình ảnh tích hợp tác nhân thông minh phục vụ truy vấn dữ liệu | Template0, Template1 |
| Nền tảng | Ứng dụng Android; chưa làm iOS hoặc web | Template1 mục 2.2 |
| Mô hình | Client–Server, kiến trúc phân lớp; ảnh lưu trên đám mây | Template0 mục 3.1.2, Template1 mục 2.3 |
| Phạm vi chức năng | Bốn nhóm: tài khoản; lưu trữ và quản lý thư viện; truy vấn ảnh; tác nhân thông minh | Template1 mục 2.2 |
| Miền truy vấn | Ảnh đời thường theo sự vật, hoạt động; ảnh du lịch, cảnh vật | Template1 mục 2.2 |
| Tác nhân | Chỉ gọi chức năng Backend được cấp phép; thao tác thay đổi dữ liệu phải được người dùng xác nhận | Template1 mục 2.2, 2.4 |
| Gói dung lượng | Chỉ dùng để giới hạn dung lượng, không làm thanh toán | Template1 mục 2.2 |
| Ngoài phạm vi | Chỉnh sửa nội dung ảnh (cắt, ghép, bộ lọc) | Template1 mục 2.2 |
| Quản lý công việc | Jira cho công việc; Git cho mã nguồn và báo cáo | Yêu cầu môn học |
| Báo cáo | Soạn bằng Markdown, dựng HTML/PDF bằng `tools/build_report.py` | `tools/README.md` |
| Hạn nộp | 00:00 sáng Chủ nhật, 2 tuần một lần (UTC+7) | Xác nhận của nhóm ngày 23/11/2026 |
| Nhánh Git | Branch công việc tạo từ `dev`, Pull Request vào `dev`; khi xong một Template, merge `dev` vào `main` (ví dụ PR #21) | Lịch sử GitHub, xác nhận của nhóm ngày 23/11/2026 |
| Đánh giá đóng góp | Đánh giá mức độ đóng góp vào cuối mỗi tuần | Biên bản họp 28/10/2026 |

## Còn mở

Các mục cần chốt trong Template2 – Thiết kế:

- Công nghệ cho ứng dụng Android, Backend, cơ sở dữ liệu, kho lưu trữ ảnh.
- Mô hình xử lý ảnh, tìm kiếm ngữ nghĩa và mô hình ngôn ngữ cho tác nhân (dịch vụ bên ngoài hay tự triển khai).
- Có dùng chỉ mục vector riêng hay không.
- Phiên bản Android tối thiểu và cấu hình thiết bị hỗ trợ.
- Giới hạn dung lượng của từng gói, kích thước ảnh tối đa, các ngưỡng hiệu năng.

Các mục khác:

- Điều kiện review/merge (số người duyệt) và quy tắc bảo vệ nhánh trên GitHub.
