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

## Đã chốt cho Template2

Các lựa chọn thiết kế dưới đây được đồng bộ với review của trưởng nhóm tại [PR #22](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/pull/22), mục 3.1 và hợp đồng xác thực tại §3.2.12.

- Android dùng Kotlin và Jetpack Compose theo MVVM và Repository. Retrofit kết hợp OkHttp gọi REST, OkHttp SSE nhận sự kiện. Phiên bản tối thiểu là Android 8.0 với minSdk 26.
- Máy demo là laptop Windows có CPU i5-12450HX, RAM khoảng 16 GB và GPU RTX 2050 với 4 GB VRAM. Các cấu hình là thiết kế ban đầu, việc chạy thử và đo tài nguyên thực hiện ở Template 3.
- Backend dùng FastAPI và Uvicorn với một API worker tại `127.0.0.1:8000`. API không nạp PaddleOCR hoặc trọng số embedding. Băm mật khẩu và tạo ảnh thu nhỏ chạy trong thread pool có giới hạn.
- Worker chạy Pillow và PaddleOCR trên CPU, nhận việc từ PostgreSQL và xử lý một ảnh tại một thời điểm.
- Dịch vụ mô hình chạy riêng tại `127.0.0.1:8002`, nạp một bộ PE-Core-L14-336 dùng chung cho ảnh và văn bản. Mỗi lần xử lý một yêu cầu suy luận với batch size bằng 1.
- PE-Core-L14-336 giữ trọng số FP32 và dùng autocast FP16 trên CUDA với `cache_enabled=False`, trong chế độ suy luận không tính gradient. Riêng trọng số được ước tính khoảng 2,52 GB, tương đương 2,35 GiB. Ngân sách VRAM cho tiến trình là 3–4 GiB, gồm trọng số và phần dự phòng cho suy luận.
- Ngân sách RAM ước tính cho API là 0,3–0,8 GiB, Worker là 1–3 GiB, dịch vụ mô hình là 3–6 GiB và ngrok là 0,05–0,15 GiB. Tổng khoảng 4,35–9,95 GiB, phần còn lại dành cho Windows và công cụ phát triển.
- Ngrok Free cung cấp HTTPS cho điện thoại truy cập REST và SSE. Chỉ chuyển tiếp đến cổng 8000, không công khai dịch vụ mô hình ở cổng 8002.
- Hội thoại và dịch mô tả dùng OpenAI Responses API với `gpt-6-luna`. Mức reasoning là `none` cho cả hai tác vụ. LLM không chạy trên GPU của laptop.
- Supabase Free cung cấp PostgreSQL với pgvector và PostGIS, cùng Storage riêng tư. pgvector hỗ trợ tìm theo vector. PostGIS đối chiếu GPS với ranh giới tỉnh thành. API và Worker kết nối PostgreSQL qua shared pooler ở session mode với `sslmode=verify-full` và chứng chỉ gốc phù hợp.
- BackendAuthAdapter quản lý mật khẩu, mã email và phiên trong PostgreSQL. GoogleIdTokenVerifier xác minh Google ID token bằng thư viện. Không tự liên kết tài khoản chỉ vì trùng email.
- Cấu hình xác thực ban đầu tại §3.2.12 dùng access token opaque tối thiểu 256 bit có hạn 15 phút và refresh token 7 ngày được xoay khi dùng. Session chỉ lưu hash token. Mã email có 6 chữ số, hạn 5 phút, tối đa 5 lần nhập sai mỗi challenge và gửi lại cách ít nhất 60 giây. Mật khẩu dùng Argon2id với `m = 19456 KiB`, `t = 2`, `p = 1` và salt do thư viện tạo.
- Resend Free gửi mã email qua HTTPS API. Hạn mức là 3.000 email mỗi tháng và tối đa 100 email mỗi ngày. Backend giữ khóa trong `RESEND_API_KEY`, địa chỉ gửi trong `EMAIL_FROM` và bí mật HMAC của mã trong `EMAIL_CODE_SECRET`. Tên miền gửi phải được xác minh để gửi đến các tài khoản người dùng.
- Cấu hình bí mật được lưu trong biến môi trường hoặc `.env` phía máy chủ. Không đưa khóa bí mật vào Android, Git hoặc log.
- Upload ảnh đi từ Android qua ngrok đến Backend rồi đến Storage. Download ảnh đi trực tiếp từ Android đến Storage bằng URL có thời hạn do Backend cấp và vẫn được tính vào lưu lượng Supabase.
- Backend giữ chỗ dung lượng theo byte ảnh gốc trước khi nhận tệp và tạo ảnh thu nhỏ. Ảnh thu nhỏ và ảnh đại diện không tính vào hạn mức tài khoản nhưng vẫn chiếm dung lượng Storage của dự án.
- Khi xóa hội thoại, Backend chặn phản hồi đến muộn. Trạng thái thao tác đã xác nhận được giữ độc lập để tra cứu và tránh thực hiện lại.
- Worker chỉ thực hiện thao tác đọc tệp trong mã xử lý ảnh. Nếu được cấp service key thì đây chưa phải giới hạn quyền chỉ đọc do Storage bảo đảm.
- Worker giữ lease 120 giây và gửi heartbeat mỗi 30 giây, dùng thời gian từ PostgreSQL. Lease hết hạn hoặc leaseToken cũ không được dùng để heartbeat, complete hoặc fail.
- Mỗi bước xử lý nền chạy tối đa 3 lần tính cả lần đầu trong một đợt tự động. Hai lần thử lại cách lần lỗi trước lần lượt 5 giây và 15 giây. Chỉ chạy lại bước thất bại. Lỗi tệp hỏng, thiếu quyền hoặc `MODEL_OUT_OF_MEMORY` không tự thử lại. Thiếu VRAM luôn có `retryable=false`.

## Còn mở

- Giới hạn dung lượng của từng gói, kích thước ảnh tối đa và các ngưỡng hiệu năng được cụ thể hóa qua StoragePlan và cấu hình.
- Các giá trị triển khai thực tế như region Supabase, Google OAuth client ID, development domain ngrok và tên miền gửi email được điền khi chuẩn bị môi trường ở Template 3.
- Điều kiện review/merge và quy tắc bảo vệ nhánh trên GitHub.
