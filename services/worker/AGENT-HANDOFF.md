# Bàn giao AI agent: các bước phân tích ảnh độc lập

## Người phụ trách và phạm vi

Bạn hỗ trợ Nguyễn Ngọc Phúc, Template3 nhóm 10. Agent phụ trách hợp đồng đang giữ hợp đồng thư viện; bạn triển khai lát cắt worker độc lập đầu tiên. Đây là đề xuất đang phát triển, chưa được leader duyệt. Không tự commit, push, merge hoặc sửa file của người khác.

Đọc trước: `AGENTS.md`, `docs/ai-usage/README.md`, nhật ký T03 mới nhất, `docs/TEMPLATE3-HANDOFF.md` mục 3–5, `services/README.md`, `db/README.md`, `.env.example`, `contracts/openapi/library.yaml`; đọc đầy đủ mục xử lý nền/EXIF/OCR/encoder và bảng photos/image_jobs trong `reports/Template2/Template2-ThietKe.md`.

Chỉ sửa `services/worker/**` và thêm bản ghi thật của prompt này vào `docs/ai-usage/AI-Usage-T03.md` theo AGENTS. Đọc lại log ngay trước khi cấp ID; không sửa bản ghi người khác. Không sửa migration 003, OpenAPI, Backend, model, Android, script dùng chung hay nhóm biến môi trường khác. Nếu cần dependency liên miền, ghi rõ trong README thay vì sửa giùm. Không tạo thêm hướng dẫn AGENTS.

## Cách ghi nhận và thực hiện

Trong mã nguồn, chú thích, tài liệu, tên file và nhật ký AI, dùng tên chung **AI agent**, không ghi tên thương mại của công cụ. Vẫn ghi nhận trung thực mục đích, thay đổi và kết quả; giữ ID/timestamp/lịch sử. Nếu biểu mẫu chính thức bắt buộc tên công cụ, báo lại người dùng để điền chính xác, không tự khai sai.

Làm việc trên nhánh hiện tại; không switch/reset/stash hoặc xóa thay đổi có sẵn. Tiếp tục các bước độc lập trong phạm vi đã giao, không dừng chỉ để hỏi xác nhận thao tác thông thường. Nếu bị chặn bởi quyền, secret hoặc hợp đồng thiếu, ghi rõ trở ngại và tiếp tục phần không phụ thuộc; không tự điền secret hay sửa file ngoài phạm vi.

## Lát cắt cần bàn giao

1. Tạo package Python và pyproject riêng cho worker, README chỉ lệnh chạy thật trên Windows, test tự động cho các bước sau. Không nạp PE-Core/Torch hay tạo thumbnail trong worker.
2. Pillow đọc EXIF: ngày chụp, hướng ảnh, GPS; chuẩn hóa orientation trước khi chuyển ảnh cho bước phân tích nếu thiết kế yêu cầu. Thiếu ngày/GPS là thành công với giá trị null; không lấy ngày upload giả làm ngày chụp. Ghi rõ cách xử lý EXIF thiếu múi giờ và trường offset; không tự bịa timezone. Kiểm tra ảnh hỏng, định dạng không hỗ trợ, giới hạn pixel để tránh giải nén quá mức.
3. Adapter PaddleOCR CPU Việt/Anh, khởi tạo một lần mỗi tiến trình, không khởi tạo lại mỗi ảnh; import/khởi tạo trễ để test EXIF không buộc cài Paddle. Không có chữ là SUCCEEDED với chuỗi rỗng. Xác minh API/phiên bản Paddle bằng tài liệu chính thức hoặc phiên bản cài thật trước khi khóa dependencies; test fixture không chứng minh OCR thật đã chạy. Không cài hoặc tải bộ model lớn nếu chưa cần cho lát cắt này; ghi lệnh và trở ngại còn lại.
4. HTTP encoder client có thể tiêm transport: gọi `POST /encode/image` bằng byte qua MODEL_SERVICE_URL; xác minh vector hữu hạn, đúng 1024 chiều, model/revision đúng cấu hình; OOM không retry. Không gửi ảnh tới bên thứ ba. contracts/model.yaml của Huy chưa có thì ghi protocol tạm trong README, không tạo file thuộc Huy và không tuyên bố đã tích hợp. Timeout có giới hạn; không log ảnh, URL ký, token hoặc response chứa dữ liệu cá nhân.
5. Định nghĩa kết quả từng bước/lỗi phân loại retryable; giữ kết quả bước đã thành công. Không viết SQL claim/lease khi migration và transaction port chưa được ghép. Có thể định nghĩa interface JobRepository cho giai đoạn sau, nhưng không dựng hàng đợi giả rồi ghi đạt kiểm thử lease.
6. Test các trường hợp có/thiếu EXIF, không có chữ, ảnh hỏng, vector sai chiều/NaN/sai revision, OOM retryable=false và timeout. Ảnh nhỏ tổng hợp bằng code trong test, không dùng ảnh cá nhân. Dùng transport/OCR fake có nhãn rõ; thêm kiểm thử thật opt-in nếu môi trường hỗ trợ.

## Hợp đồng giai đoạn tiếp theo (chưa nằm trong lát cắt này)

Worker tuần tự một ảnh; lease 120s, heartbeat 30s, tối đa 3 lần kể cả lần đầu, delay 5/15s; giờ DB, lease token mới mỗi claim. Khóa photos trước image_jobs; heartbeat/complete/fail chỉ ghi khi token hiện hành, lease còn hạn và ảnh ACTIVE. Không tự retry lỗi tệp/quyền/OOM; chỉ vận hành viên tạo job mới cho FAILED. Không bỏ qua bước thử lease cũ với DB thật sau khi có migration 003.

## Tiêu chí báo kết quả

Chạy test của service bằng môi trường riêng; báo lệnh, số ca đạt/thất bại và phụ thuộc thật/fake. Đọc diff và ghi danh sách file sửa, interface cần agent phụ trách hợp đồng/Cương/Huy cung cấp, phần chưa chạy thật. Không đánh dấu U006 hay worker tích hợp hoàn tất chỉ vì unit test đạt. Kết thúc bằng một ví dụ thành công và một ví dụ lỗi mà Phúc có thể giải thích khi vấn đáp.
