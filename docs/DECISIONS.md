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
| Lưu trữ và cơ sở dữ liệu | Supabase Storage lưu tệp ảnh, Backend cấp URL có thời hạn. Supabase PostgreSQL lưu tài khoản, metadata, OCR, album, lịch sử tìm kiếm và hội thoại; pgvector lưu embedding, PostGIS lọc theo tỉnh/thành | Template1 mục 3.2.1 |
| Xử lý ảnh và tìm kiếm | PE-Core-L14-336 tạo vector ảnh và vector truy vấn 1.024 chiều; PaddleOCR nhận dạng chữ tiếng Việt, tiếng Anh; Pillow đọc EXIF; Helsinki-NLP/opus-mt-vi-en tự chạy để dịch mô tả sang tiếng Anh | Template1 mục 3.2.1 |
| Chỉ mục vector | Không dùng dịch vụ chỉ mục vector riêng; tìm bằng pgvector trong PostgreSQL | Template1 mục 3.2.1 |
| Xử lý nền | Hàng đợi việc trong PostgreSQL; worker Python xử lý nền, bản demo chạy trên máy một thành viên | Template1 mục 3.2.1 |
| Đăng nhập | Email và mật khẩu hoặc tài khoản Google; Backend xác minh ID token của Google | Template1 mục 3.2.1, 4.2.2 |
| Ngưỡng ban đầu | Mô tả tìm kiếm tối đa 32 token sau dịch; 10 yêu cầu tìm mới/phút/tài khoản, tối đa một lượt tìm đang chạy; giữ 10 lượt tìm trực tiếp gần nhất. Các mức được cấu hình lại sau kiểm thử | Template1 mục 3.2.1, 4.2.16 |
| Quản lý công việc | Jira cho công việc; Git cho mã nguồn và báo cáo | Yêu cầu môn học |
| Báo cáo | Soạn bằng Markdown, dựng HTML/PDF bằng `tools/build_report.py` | `tools/README.md` |
| Hạn nộp | 00:00 sáng Chủ nhật, 2 tuần một lần (UTC+7) | Xác nhận của nhóm ngày 23/11/2026 |
| Nhánh Git | Branch công việc tạo từ `dev`, Pull Request vào `dev`; khi xong một Template, merge `dev` vào `main` (ví dụ PR #21) | Lịch sử GitHub, xác nhận của nhóm ngày 23/11/2026 |
| Đánh giá đóng góp | Đánh giá mức độ đóng góp vào cuối mỗi tuần | Biên bản họp 28/10/2026 |

## Còn mở

Các mục cần chốt trong Template2 – Thiết kế:

- Ngôn ngữ và framework cho ứng dụng Android và Backend; nơi triển khai Backend khi demo.
- Mô hình ngôn ngữ cho tác nhân (dịch vụ bên ngoài hay tự triển khai). Thiết kế lớp ở Template2 mục 3.2–3.3 đi qua giao diện IntentParser nên không phụ thuộc lựa chọn này.
- Phiên bản Android tối thiểu và cấu hình thiết bị hỗ trợ.
- Hạn mức dung lượng của từng gói, kích thước ảnh tối đa; ngưỡng độ tương đồng và thời gian phản hồi (hiệu chỉnh khi kiểm thử).
- Các quy tắc thiết kế đề xuất cho tìm ảnh, hội thoại và tạo album sau xác nhận (danh sách ở comment đầu Template2 mục 3.2), đang chờ nhóm review.

Các mục khác:

- Điều kiện review/merge (số người duyệt) và quy tắc bảo vệ nhánh trên GitHub.
