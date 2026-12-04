# Bàn giao mở rộng: toàn bộ phạm vi Ngọc Phúc đến 06/12

## 1. Mục tiêu và quyền thực hiện

Người dùng Nguyễn Ngọc Phúc yêu cầu thực hiện tối đa phần được nhóm giao trong thời gian máy còn chạy, để sáng review. Tiếp tục từ code hiện có; không chỉ lập kế hoạch hoặc dừng sau phần worker. Làm từng lát cắt hoàn chỉnh, kiểm thử và sửa lỗi trước khi mở rộng. Không hứa chạy liên tục hoặc hoàn tất dịch vụ thật khi chưa có bằng chứng. Giữ code dễ hiểu để Phúc giải thích khi vấn đáp.

Bàn giao này mở rộng phạm vi của `services/worker/AGENT-HANDOFF.md`: giới hạn chỉ worker và việc hoãn SQL trong tài liệu cũ chỉ áp dụng lát cắt đầu. Giờ được triển khai các file Phúc sở hữu ở mục 3, kể cả queue khi đủ căn cứ thiết kế. Các quy định của nhóm trong AGENTS.md, phân công và README vẫn phải tuân thủ. Không tự sửa file của Cương/Huy/Quân để vượt điểm chặn.

## 2. Đọc và kiểm tra trước khi sửa

Đọc `AGENTS.md`, `docs/ai-usage/README.md` và log T03 mới nhất; `CONTRIBUTING.md`; `docs/TEMPLATE3-HANDOFF.md` mục 3–7; `docs/DECISIONS.md`; README gốc và README của services, contracts, db, android, scripts, demo, evidence. Đối chiếu U006/U007/U015 trong Template1 và thiết kế lớp/dữ liệu/giao diện liên quan trong `reports/Template2/Template2-ThietKe.md`. Đọc `.env.example`, hợp đồng thư viện, model/common nếu đã có.

Kiểm tra git status/nhánh và toàn bộ code mới xuất hiện. Bảo toàn thay đổi sẵn có, kể cả file chưa tracked. Làm trên nhánh hiện tại; không switch/reset/stash/clean, không git pull vào working tree đang có sửa, không tự commit/push/merge. Có thể đọc origin/dev hiện có; không tự ghép nhánh của người khác. Nếu có phiên agent khác đang sửa cùng file, ngừng sửa file đó và báo xung đột, tiếp tục file độc lập.

Mọi tài liệu, code comment, tên file và AI usage dùng tên chung **AI agent**, không tên thương mại công cụ. Ghi nhận trung thực mục đích và kết quả theo AGENTS; nếu biểu mẫu môn bắt buộc tên công cụ thì báo người dùng, không khai sai. Đọc lại log trước khi ghi, giữ đủ ID/timestamp/lịch sử và không xóa dòng của agent khác.

## 3. Danh sách file được sửa

- `contracts/openapi/library.yaml`, `contracts/examples/library/**`.
- `services/backend/api/library/**`, `services/backend/tests/library/**`.
- `services/worker/**`, gồm pyproject riêng, package, tests, tài liệu.
- Migration số 003 do Phúc sở hữu trong `db/migrations/`; seed tỉnh trong `db/seed/` với tên rõ phạm vi Phúc. Không sửa migration đã merge/áp dụng; không tạo nhiều migration 003 thay thế nhau. Nếu cần migration tiếp theo, ghi đề nghị Cương cấp số.
- `android/app/src/main/java/vn/group10/photos/feature/library/**` và test của feature/library trong src/test, src/androidTest.
- `scripts/demo/start.ps1`.
- Phần biến của Phúc trong `.env.example` (thư viện/Storage/worker/máy demo), không đổi nhóm khác.
- `docs/demo-runbook-phuc.md` mới cho vận hành máy demo; bằng chứng của Phúc trong `reports/Template3/evidence/TC-U006-01/` đến `TC-U006-05/`.
- Nhật ký `docs/ai-usage/AI-Usage-T03.md` theo quy tắc chung.

Không sửa Backend pyproject/main/core/auth, root/common, model.yaml/dịch vụ model, migration 001/002/004–007, Gradle/navigation/core Android, bootstrap/smoke, harness tests/contract, báo cáo T3 chung hoặc quyết định đã chốt. Cần ráp router/dependency/navigation thì cung cấp interface và hướng dẫn dòng cần thêm cho owner, không sửa giùm.

## 4. Thứ tự và đầu ra

### A. Hoàn thiện hợp đồng và rà nền hiện có

Review bản nháp sáu endpoint thư viện, ví dụ thành công/lỗi và ánh xạ T2. Sửa điểm sai trong phần Phúc; enum hoặc quyết định còn mở ghi rõ chờ review, không tuyên bố đã khóa. Không triển khai API đổi tên/xóa phụ trước đường upload–xem–worker chính. Không tự tạo root/common hoặc thay hợp đồng của Huy. Nếu có hợp đồng mới từ đồng đội thì dùng đúng phiên bản đang có.

### B. Migration 003 và nền queue/quota

Đối chiếu chính xác schema T2 cho provinces/photos/upload_items/image_jobs, khóa owner/FK, vector 1024 và index cần dùng. Dựa vào 001/002 nếu có. Nếu chưa có, ghi rõ tên khóa/transaction port phụ thuộc; dùng prerequisite SQL chỉ trong fixture test cô lập để kiểm phần mình, không tạo migration nền sản phẩm giả và không coi đã tích hợp.

Seed tỉnh phải có nguồn, phiên bản, giấy phép và mã địa phương nhất quán. Không bịa polygon hoặc gán hình chữ nhật thành ranh giới tỉnh thật. Nếu không lấy được nguồn hợp lệ, bàn giao schema/import validator và fixture hình học tổng hợp có nhãn; đánh dấu seed thật còn thiếu.

Queue: giờ DB, lease 120s, heartbeat 30s, token mới mỗi claim; khóa photos trước image_jobs, bảo vệ token/lease/ACTIVE trong heartbeat/complete/fail. Tối đa 3 lần kể cả đầu, retry 5/15s, không retry OOM/tệp hỏng/thiếu quyền. Bước FAILED chỉ được vận hành viên mở job mới. Kiểm cạnh tranh/lease cũ bằng DB thật khi có DB test riêng; không dùng SQLite hoặc fake để tuyên bố đã kiểm semantics PostgreSQL.

### C. Backend thư viện và upload

Cung cấp router/service/repository/storage adapter có thể ghép với nền Cương qua dependency injection. Không tự dựng auth thật cạnh tranh với Cương, không fallback identity giả trong chế độ live. App test độc lập chỉ dùng fake identity gắn nhãn rõ.

Giữ chỗ quota nguyên tử theo byte gốc; used + reserved <= limit khi cạnh tranh. POST /uploads, PUT từng item stream JPEG/PNG, kiểm số byte/ảnh hợp lệ; hai tên trùng lưu cả hai, tự thêm (1). Thumbnail do Backend tạo, không tính quota ảnh gốc. Ghi ảnh/kết quả/quota/enqueue nhất quán; xử lý bù trừ Storage/DB, giải phóng giữ chỗ đúng một lần. Replay cùng request/item và cùng input trả cùng photoId, khác input trả 409; retry chỉ item lỗi. Không giữ body ảnh lớn toàn bộ trong RAM nếu có thể stream/spool giới hạn.

GET danh sách/chi tiết/URL/quota kiểm owner và ACTIVE; ảnh phân tích FAILED vẫn xem bản gốc; ảnh DELETING/đã xóa không cấp URL mới. Secret không lộ qua response/log; URL ký dùng TTL cấu hình. Không gọi cloud mutation nếu chưa có cấu hình test/demo được xác định; không đụng DB/tệp cá nhân hoặc live chưa rõ đích.

### D. Worker thật và tích hợp queue

Giữ yêu cầu chi tiết EXIF/OCR/encoder/tests của AGENT-HANDOFF.md. Tách .venv worker khỏi model; PaddleOCR CPU Việt/Anh khởi tạo một lần, không nạp PE-Core trong worker. Kiểm vector hữu hạn/1024/revision, OOM retryable=false. Missing EXIF/GPS hoặc OCR rỗng có thể SUCCEEDED. Không đổi ngày upload thành ngày chụp. Tích hợp repository queue với lease; chống ghi muộn sau xóa/lease hết hạn. Đã có bước thành công thì không chạy lại bước đó khi retry.

Chỉ cài phụ thuộc cần thiết vào môi trường dự án. Không đổi Python/driver/CUDA hệ thống, không tự tải checkpoint lớn, mua dịch vụ hoặc dùng API có phí. Kiểm OCR thật khi môi trường cho phép; nếu không, có test adapter fake và ghi rõ phần chưa chạy.

### E. Android feature library

MVVM/Repository theo shell của Huy nếu có: chọn ảnh bằng picker hệ thống, tạo mã request/item ổn định, tải từng mục và thử lại mục lỗi, màn thư viện/quota/chi tiết, placeholder thumbnail, phân biệt đã lưu với ba bước phân tích. Không sửa Gradle/core/navigation. Thiếu shell vẫn tạo feature và test thuần phù hợp, ghi hàm tích hợp/dependency cần Huy ráp; không tự bịa core API rồi nói build đạt. Fake repository chỉ chế độ test/dev có nhãn, không làm bằng chứng API thật.

### F. start.ps1 và runbook

PowerShell Windows nhận -Profile test|live, kiểm prerequisites rõ ràng; thứ tự DB/Storage → model ready → API → worker → ngrok chỉ API 8000, model loopback 8002. Dùng entrypoint thật đã có; chưa có phải báo thiếu rõ, không trả ready giả. Không in secrets, không cài dependencies/tải checkpoint khi start. Khi Start-Process dùng cửa sổ ẩn, quản lý PID chỉ của tiến trình tự khởi động; không kill tiến trình không thuộc script. Chạy lặp không khởi động bản trùng. Không mở tunnel công khai khi chưa có xác thực thật/cấu hình domain; chuẩn bị script và kiểm dry-run thay thế.

Runbook ghi lệnh từ checkout sạch, dependencies của owner khác, cách chọn test/live, tình trạng máy và cách dừng tiến trình. Kiểm GPU/driver/RAM chỉ đọc nếu công cụ có sẵn; không đổi driver, không tự bịa lịch dùng GPU của Huy.

### G. Kiểm thử, bằng chứng và review cuối

Đối chiếu 5 ca U006 trong handoff: JPEG hợp lệ/quota; tệp hỏng; hai ảnh trùng tên; quota cạnh tranh; retry một mục lỗi không nhân đôi. Thêm kiểm owner, idempotency, Storage/DB lỗi, lease cũ, ảnh DELETING, encoder OOM. Chạy unit/contract riêng bằng fixture và integration với PostgreSQL/Storage thật chỉ khi có môi trường test đúng. Không sửa harness chung; test Phúc đặt đúng thư mục sở hữu.

Evidence ghi Expected/Actual/Result và phụ thuộc thật/fake, lệnh, SHA nền + trạng thái chưa commit, không bịa SHA cho code mới. Ca chưa chạy ghi BLOCKED/NOT RUN cùng lý do, không ghi Passed từ suy luận. Không sinh báo cáo chung hoặc đánh dấu đủ nghiệm thu nếu chưa chạy API/Android/cloud thật.

## 5. Quy tắc tận dụng thời gian

Không dừng sau kế hoạch hoặc sau chặng A/D. Hoàn thành tối đa chặng A–G trong phạm vi và môi trường hiện có. Sau mỗi chặng chạy check phù hợp, sửa lỗi rồi tiếp tục. Nếu một chặng bị chặn, ghi lý do/đầu vào cần người nào cung cấp và chuyển sang chặng độc lập tiếp theo. Không chờ người dùng trả lời câu hỏi không thiết yếu. Quyền/secret/ngoài phạm vi thực sự cần người dùng thì không vượt qua; tiếp tục phần an toàn còn lại. Không mở rộng tính năng ngoài mốc 06/12 chỉ để tạo thêm code.

Trước kết thúc, review diff, kiểm không mất thay đổi có sẵn/không sửa file ngoài scope/không lộ secrets. Cập nhật nhật ký và `docs/demo-runbook-phuc.md` với bảng DONE / PARTIAL / BLOCKED / NOT RUN cho từng chặng, danh sách file, lệnh kiểm, kết quả thật/fake, lỗi còn lại và 3 việc ưu tiên tiếp theo. Không tự coi code là đã được Quân duyệt. Agent review sẽ đọc trực tiếp working tree vào sáng hôm sau.
