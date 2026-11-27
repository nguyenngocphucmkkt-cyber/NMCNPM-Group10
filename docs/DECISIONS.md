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

- Chốt công nghệ cho ứng dụng Android. Các phương án Backend và cloud cần duyệt được ghi bên dưới.
- Chốt checkpoint và cấu hình xử lý ảnh. Các phương án LLM và dịch mô tả cần duyệt được ghi bên dưới.
- Xác nhận pgvector trong PostgreSQL có đáp ứng nhu cầu hay cần chỉ mục vector riêng.
- Phiên bản Android tối thiểu và cấu hình thiết bị hỗ trợ.
- Giới hạn dung lượng của từng gói, kích thước ảnh tối đa, các ngưỡng hiệu năng.
- Phương án demo dùng laptop Windows có CPU i5-12450HX, RAM khoảng 16 GB và GPU RTX 2050 với 4 GB VRAM. Cấu hình phần cứng đã được kiểm tra, khả năng chạy phần mềm chưa được kiểm chứng.
- Backend dự kiến dùng FastAPI và Uvicorn với một API worker tại `127.0.0.1:8000`. API không nạp trọng số OCR hoặc embedding.
- Worker dự kiến chạy Pillow và PaddleOCR trên CPU, nhận việc từ PostgreSQL và xử lý một ảnh tại một thời điểm.
- Dịch vụ mô hình dự kiến chạy riêng tại `127.0.0.1:8002`, nạp một bộ PE-Core-L14-336 dùng chung cho ảnh và văn bản. Ban đầu xử lý một yêu cầu suy luận tại một thời điểm với batch size bằng 1.
- Dự kiến dùng ngrok để cung cấp HTTPS cho điện thoại truy cập REST và SSE. Chỉ chuyển tiếp đến cổng 8000, không công khai dịch vụ mô hình ở cổng 8002.
- LLM và dịch mô tả dự kiến dùng OpenAI Responses API với `gpt-6-luna`. Mức reasoning khởi đầu là `none` cho cả hai tác vụ. Cần xác nhận quyền dùng model, thanh toán API, chất lượng tiếng Việt, chi phí và độ trễ.
- Cấu hình bí mật được lưu trong biến môi trường hoặc `.env` phía máy chủ. Không đưa khóa bí mật vào Android, Git hoặc log.
- Phần xác thực được đồng bộ với cập nhật trên nhánh kiến trúc. BackendAuthAdapter quản lý mật khẩu, mã email và phiên trong PostgreSQL. GoogleIdTokenVerifier xác minh Google ID token bằng thư viện. Không tự liên kết tài khoản chỉ vì trùng email.
- Dịch vụ gửi mã email và Google OAuth client ID cần được cấu hình và rà soát trước demo. Các API nghiệp vụ dùng phiên do Backend cấp.
- Cấu hình xác thực ban đầu tại §3.2.12 gồm access token 15 phút, refresh token 7 ngày, mã email 5 phút và khoảng cách gửi lại ít nhất 60 giây. Các giá trị được đặt trong cấu hình và cần kiểm tra trên máy demo.
- PE-Core-L14-336 dự kiến giữ trọng số FP32 và dùng autocast FP16 trên CUDA, ở chế độ suy luận không tính gradient với batch size bằng 1. Riêng trọng số được ước tính khoảng 2,52 GB, tương đương 2,35 GiB. Đây không phải tổng VRAM khi chạy. Chưa xác nhận GPU 4 GB đáp ứng.
- Phương án cloud dùng PostgreSQL với pgvector và PostGIS, cùng Storage riêng tư của Supabase. Xác thực ứng dụng do Backend quản lý. Google Identity phục vụ đăng nhập Google. Region phải được xác nhận theo dự án thực tế. Với gói Free, nếu mạng laptop chỉ có IPv4 thì dự kiến kết nối PostgreSQL qua shared pooler ở session mode. Kết nối dùng `sslmode=verify-full` và chứng chỉ gốc phù hợp.
- Hạn mức Supabase Free được dùng làm mốc lập kế hoạch. Dung lượng từng gói của ứng dụng và kích thước ảnh tối đa phải phù hợp với hạn mức dùng chung của dự án. Cần kiểm tra dung lượng, lưu lượng còn lại và tình trạng hoạt động trước demo.
- Upload ảnh đi từ Android qua ngrok đến Backend rồi đến Storage. Download ảnh đi trực tiếp từ Android đến Storage bằng URL có thời hạn do Backend cấp và vẫn được tính vào lưu lượng Supabase.
- Backend giữ chỗ dung lượng theo byte ảnh gốc trước khi nhận tệp và tạo ảnh thu nhỏ. Ảnh thu nhỏ và ảnh đại diện không tính vào hạn mức tài khoản nhưng vẫn chiếm dung lượng Storage của dự án.
- Khi xóa hội thoại, Backend chặn phản hồi đến muộn. Trạng thái thao tác đã xác nhận được giữ độc lập để tra cứu và tránh thực hiện lại.
- Worker chỉ thực hiện thao tác đọc tệp trong mã xử lý ảnh. Nếu được cấp service key thì đây chưa phải giới hạn quyền chỉ đọc do Storage bảo đảm.
- Ngrok dự kiến dùng gói Free với development domain do tài khoản cấp. Cần kiểm tra hạn mức trước demo.
- Worker thử tối đa 3 lần tính cả lần đầu với lỗi tạm thời. Hai lần thử lại cách lần thất bại trước lần lượt 5 giây và 15 giây. Chỉ chạy lại bước thất bại và tránh hai tiến trình cùng nhận một việc. Lỗi `MODEL_OUT_OF_MEMORY` không được tự thử lại.
- Các lựa chọn triển khai cần được nhóm rà soát trước khi chốt. Chưa có so sánh đầy đủ để kết luận phương án tối ưu.
- Cần kiểm tra xác thực, giữ chỗ dung lượng, xóa hội thoại đang xử lý, RAM, VRAM, tải đồng thời, kết nối Wi-Fi, 4G và SSE theo Template2 mục 3.1.7 khi có phần mềm chạy được. Hiện chưa có kết quả kiểm tra thực tế.

Các mục khác:

- Điều kiện review/merge (số người duyệt) và quy tắc bảo vệ nhánh trên GitHub.
