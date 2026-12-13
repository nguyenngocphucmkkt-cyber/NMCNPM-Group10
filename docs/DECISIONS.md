# Quyết định dự án

Leader Đông Quân quyết định cuối cùng và duyệt nội dung đề xuất. Agent chuẩn bị phương án đầy đủ cùng lý do, tác động và cách kiểm tra; ý kiến thành viên là đầu vào review, không phải điều kiện biểu quyết. Chỉ ghi một đề xuất là đã được duyệt khi có xác nhận thực tế của leader.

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
| Xử lý ảnh và tìm kiếm | PE-Core-L14-336 tạo vector ảnh và vector truy vấn 1.024 chiều; PaddleOCR nhận dạng chữ tiếng Việt, tiếng Anh; Pillow đọc EXIF. Template1 chọn opus-mt-vi-en cho dịch mô tả; phương án triển khai Template2 chuyển dịch mô tả qua LlmGateway như ghi bên dưới | Template1 mục 3.2.1; Template2 §3.2.13 đối chiếu phương án §3.1 ở PR #22 |
| Chỉ mục vector | Không dùng dịch vụ chỉ mục vector riêng; tìm bằng pgvector trong PostgreSQL | Template1 mục 3.2.1 |
| Xử lý nền | Hàng đợi việc trong PostgreSQL; worker Python xử lý nền, bản demo chạy trên máy một thành viên | Template1 mục 3.2.1 |
| Đăng nhập | Email và mật khẩu hoặc tài khoản Google; Backend xác minh ID token của Google | Template1 mục 3.2.1, 4.2.2 |
| Ngưỡng ban đầu | Mô tả tìm kiếm tối đa 32 token sau dịch; 10 yêu cầu tìm mới/phút/tài khoản, tối đa một lượt tìm đang chạy; giữ 10 lượt tìm trực tiếp gần nhất. Các mức được cấu hình lại sau kiểm thử | Template1 mục 3.2.1, 4.2.16 |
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

## Đã chốt cho thiết kế lớp

Chi tiết và lý do nằm ở Template2 §3.2–§3.3. Các mục xác thực, lease và thử lại công việc nền đã ghi ở phần trên.

| Nội dung | Quyết định | Lý do và tác động |
|---|---|---|
| Quyền quyết định và review | Đông Quân review toàn bộ và quyết định cuối cùng | Theo chỉ đạo ngày 27/11/2026; không chờ nhóm biểu quyết hoặc review vòng tròn. |
| Liên kết Google | Email Google trùng tài khoản chưa liên kết thì trả LINK_REQUIRED kèm linkChallengeId; AuthService.linkIdentity(linkChallengeId, password) kiểm tra mật khẩu tài khoản hiện có rồi mới ghi google_sub và cấp phiên. Challenge hạn 5 phút, tối đa 5 lần sai | Đúng U002 luồng 2.5a; màn Đăng nhập §5.2.1 có hộp thoại liên kết tương ứng. |
| Bổ sung điều kiện sau 2 lần hỏi lại | AgentService trả thẻ bổ sung điều kiện trong hội thoại; Android gửi qua submitConditions(), ConversationState.applyConditions() gộp và đặt lại số lần hỏi lại | Kết quả lưu trong hội thoại, không tạo lịch sử tìm trực tiếp (Template1 U016); khớp §5.2.20. |
| U018 và retry | Một albumId và một yêu cầu chính thức cho mỗi phiên bản xác nhận; lưu tiến độ từng ảnh và tiếp tục phần lỗi trên album cũ | Đúng U018-6a/6b; giao dịch album cùng resultRef, giao dịch riêng cho liên kết và tiến độ từng mục. |
| Tên album | Trim đầu/cuối, phân biệt hoa/thường, tối đa 255 ký tự, duy nhất trong tài khoản | Theo hợp đồng dữ liệu hiện tại, không thêm cột normalizedName riêng. |
| Ảnh tham gia tìm kiếm | Metadata, OCR và embedding đều thành công; dữ liệu thiếu hợp lệ vẫn có thể xử lý thành công | Theo U006 và đặc tả màn hình. |
| Quota và thumbnail | Quota theo byte ảnh gốc; Backend giữ chỗ và tạo thumbnail; Worker chỉ phân tích | Thumbnail và ảnh đại diện không tính vào hạn mức tài khoản. |
| Client dịch vụ mô hình | TextEncoder và ImageEncoder dùng ModelServiceClient tại API/Worker, gọi dịch vụ PE-Core dùng chung qua HTTP loopback | Chỉ dịch vụ mô hình giữ trọng số; lỗi MODEL_OUT_OF_MEMORY có retryable=false. |
| LLM Gateway | QueryTranslator và LlmIntentParser dùng LlmGateway phía Backend cho dịch mô tả và hội thoại | OCR, tên địa phương và bộ lọc không bị dịch; Gateway không nhận ảnh gốc hoặc thực thi công cụ nghiệp vụ. |
| Cấu hình | RRF k=60, cosine 0,16; tối đa 100 ảnh, trang 30; hỏi lại 2 lần; ngữ cảnh tối đa 4.000 token/10 tin; đề xuất chờ 30 phút | Cấu hình khởi đầu có lý do ở §3.2, đo và hiệu chỉnh ở Template 3: ngưỡng cosine hạ từ 0,20 xuống 0,16 vì mức cũ bỏ sót 74% ảnh đúng (reports/Template3/evidence/TC-U016-01). |
| Đồng bộ lớp với §4 (PR #24) | Tên thuộc tính lớp là camelCase của cột §4. RequestRecord lưu tiến độ theo từng mục (items); Photo dùng lifecycle ACTIVE/DELETING, latitude/longitude, provinceCode; Session tách RefreshToken; conversationId của đề xuất và yêu cầu có thể rỗng sau khi dọn hội thoại | Theo đối chiếu ngày 28/11/2026, các điểm này §4 hợp lý hơn nên §3.3 sửa theo §4. |
| Thử lại công việc nền | Tự động tối đa 3 lần/job; bước FAILED chỉ được mở lại bằng job mới qua ImageJobMaintenance do người vận hành chạy, không có API cho Android | Template1 U006 không có Use Case người dùng thử lại phân tích ảnh; giữ job cũ làm lịch sử như §4.2.20. |
| Đồng bộ §4 với lớp (PR #24) | Payload đổi tên lưu old_name và new_name; payload xóa lưu impact_snapshot gồm tên, photo_count (album) hoặc album_count (ảnh) của từng đối tượng; search_records.filters là JSONB gồm time_type, date_from, date_to, province_code; challenge liên kết Google hạn 5 phút, không muộn hơn hạn ID token, tối đa 5 lần sai; khôi phục mật khẩu thu hồi mọi phiên, đổi/thiết lập giữ phiên đang thao tác | Theo nhận xét ngày 28/11/2026, phục vụ U022 kịch bản 4b, U024 bước 3 và kịch bản 5a, khớp §3.3 và §5.2.5. |
| Đề xuất tạo album rỗng danh sách | Mỗi phiên bản CreateAlbumProposal có 1–100 ảnh; thay đổi làm rỗng trả EMPTY_SELECTION, không tạo phiên bản | Đúng U018 4b và ràng buộc §4.2.16; mọi phiên bản lưu đều xác nhận được. |
| Giới hạn gửi của hội thoại | Mỗi lượt hội thoại mới tính một yêu cầu trong hạn mức chung với U016 và giữ chỗ đang chạy; tìm nội bộ qua ToolGateway không tính thêm | Theo U017 kịch bản 2a. |
| Phiên đăng nhập | Khôi phục mật khẩu thu hồi mọi phiên; đổi hoặc thiết lập mật khẩu lần đầu giữ phiên đang thao tác và thu hồi các phiên khác; xoay refresh token qua refreshSession() | Theo §5.2.5 và §3.2.12. |

## Đã chốt cho Template3

Chi tiết ở [TEMPLATE3-HANDOFF.md](TEMPLATE3-HANDOFF.md).

| Nội dung | Quyết định | Lý do và tác động |
|---|---|---|
| Phân công cài đặt và kiểm thử | Cương: tài khoản và nền Backend. Phúc: thư viện ảnh, upload, worker xử lý nền và máy demo. Huy: tìm kiếm, dịch vụ embedding, Android shell, E2E và dựng báo cáo. Quân: album, tác nhân, review và duyệt cuối | Đông Quân chốt ngày 02/12/2026, thay phân công Template0 §5.1 cho giai đoạn cài đặt. Mỗi việc có đúng một chủ để bốn người làm song song, giao nhau qua hợp đồng và fixture. |
| Cấu trúc repository | Monorepo: `android/`, `services/{backend,worker,model}/`, `contracts/`, `db/`, `demo/`, `scripts/`, `tests/` cùng các thư mục tài liệu hiện có | Một bộ hợp đồng, một bộ dữ liệu thử và một SHA để diễn tập; README mỗi thư mục ghi chủ sở hữu. |
| Tài liệu môn học trong repo | Mẫu Template và bài tham khảo khóa trước lưu ở `docs/course/`; tài liệu cá nhân, script đóng gói nộp bài và bản nháp không đưa vào repo | Cả nhóm dùng chung một bản để đối chiếu tiêu chí; repository để chế độ riêng tư. |

## Còn mở

- Giới hạn dung lượng của từng gói, kích thước ảnh tối đa và các ngưỡng hiệu năng được cụ thể hóa qua StoragePlan và cấu hình.
- Các giá trị triển khai thực tế như region Supabase, Google OAuth client ID, development domain ngrok và tên miền gửi email được điền khi chuẩn bị môi trường ở Template 3.
- Điều kiện review/merge và quy tắc bảo vệ nhánh trên GitHub.
