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

## Còn mở

Các mục cần chốt trong Template2 – Thiết kế:

- Ngôn ngữ và framework cho ứng dụng Android và Backend; nơi triển khai Backend khi demo.
- Kiểm chứng model, quyền truy cập, chất lượng và chi phí cho phương án LlmGateway dùng dịch vụ ngoài ở §3.1 của PR #22. Hội thoại và dịch mô tả dùng chung Gateway; AgentService vẫn độc lập qua IntentParser.
- Phiên bản Android tối thiểu và cấu hình thiết bị hỗ trợ.
- Hạn mức dung lượng của từng gói, kích thước ảnh tối đa; ngưỡng độ tương đồng và thời gian phản hồi (hiệu chỉnh khi kiểm thử).
- Nội dung thiết kế lớp để leader duyệt đã được viết đầy đủ ở Template2 §3.2.5–§3.2.12 và §3.3; không cần brainstorm thêm cho các phương án thông thường.

Các mục khác:

- Điều kiện review/merge (số người duyệt) và quy tắc bảo vệ nhánh trên GitHub.

## Đề xuất thiết kế lớp để leader duyệt

Các phương án dưới đây đã có đặc tả và luồng phối hợp; việc commit tài liệu không thay cho xác nhận duyệt nội dung của leader.

| Nội dung | Phương án đề xuất | Lý do và tác động |
|---|---|---|
| Quyền quyết định và review | Đông Quân review toàn bộ và quyết định cuối cùng; agent tự hoàn thiện đề xuất | Theo chỉ đạo ngày 27/11/2026; bỏ yêu cầu chờ nhóm biểu quyết hoặc review vòng tròn. |
| Xác thực | BackendAuthAdapter, thư viện Argon2id/Google; Supabase chỉ phục vụ PostgreSQL/Storage trong phương án này | Giữ U002 liên kết Google sau chứng minh tài khoản hiện có; tránh tự liên kết theo email. Phúc cần đồng bộ §3.1; Cương giữ các bảng xác thực và bổ sung trường phiên/challenge cần thiết. Chi tiết và nguồn: Template2 §3.2.12. |
| U018 và retry | Một albumId và một yêu cầu chính thức cho mỗi phiên bản xác nhận; lưu tiến độ từng ảnh và tiếp tục phần lỗi trên album cũ | Đúng U018-6a/6b; giao dịch album cùng resultRef, giao dịch riêng cho liên kết và tiến độ từng mục. |
| Tên album | Trim đầu/cuối, phân biệt hoa/thường, tối đa 255 ký tự, duy nhất trong tài khoản | Theo hợp đồng dữ liệu hiện tại, không thêm cột normalizedName riêng. |
| Ảnh tham gia tìm kiếm | Metadata, OCR và embedding đều thành công; dữ liệu thiếu hợp lệ vẫn có thể xử lý thành công | Theo U006 và UI; Cương cần sửa mô tả tìm theo từng phần ở §4.2.7. |
| Quota, thumbnail và xử lý nền | Quota theo byte ảnh gốc; Backend giữ chỗ/tạo thumbnail; Worker chỉ phân tích, lease 120 giây, heartbeat 30 giây theo giờ DB; mỗi claim cấp leaseToken mới | Heartbeat/complete/fail kiểm tra token hiện tại, lease còn hạn và ảnh ACTIVE cùng giao dịch ghi; từ chối worker cũ kể cả khi worker mới đang giữ lease. Cần ánh xạ token/hạn lease và trạng thái bền vững trong §4. |
| Thử lại công việc nền | Ba lần tính cả lần đầu trong một đợt; lỗi tạm chờ 5/15 giây, lưu nextRunAt và mã lỗi/retryable | Khớp §3.1.4 của Phúc. Thiếu VRAM, tệp hỏng hoặc thiếu quyền không tự thử lại. Khôi phục lease cũng chịu cùng giới hạn; yêu cầu thử lại sau xử lý nguyên nhân mới mở đợt mới. |
| Client dịch vụ mô hình | TextEncoder và ImageEncoder dùng ModelServiceClient tại API/Worker, gọi dịch vụ PE-Core dùng chung qua HTTP loopback | Chỉ dịch vụ mô hình giữ trọng số; kết quả có vector 1.024 chiều và tên/phiên bản. API/Worker không nạp mô hình dự phòng; lỗi MODEL_OUT_OF_MEMORY có retryable=false. |
| LLM Gateway | QueryTranslator và LlmIntentParser dùng LlmGateway phía Backend cho dịch mô tả/hội thoại; nhà cung cấp, model và reasoning theo cấu hình §3.1 | Đồng bộ phương án PR #22, không chạy mô hình dịch riêng trong API. OCR/địa phương/bộ lọc không bị dịch; Gateway không nhận ảnh gốc hoặc thực thi công cụ nghiệp vụ. |
| Cấu hình | RRF k=60, cosine 0,20; tối đa 100 ảnh, trang 30; hỏi lại 2 lần; ngữ cảnh tối đa 4.000 token/10 tin; đề xuất chờ 30 phút | Là cấu hình khởi đầu có lý do ở §3.2, được đo và hiệu chỉnh khi kiểm thử; không tuyên bố đã đạt chỉ tiêu. |

Commit được chia theo tài khoản, thư viện và đề xuất/phục hồi; timestamp là thời điểm thực sự hoàn tất kiểm tra từng nhóm, không sửa ngày giờ để mô phỏng tiến độ.
