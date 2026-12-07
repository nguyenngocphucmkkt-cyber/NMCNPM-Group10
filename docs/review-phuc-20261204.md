# Review phần Ngọc Phúc – 04/12/2026

Phạm vi: đọc trực tiếp working tree nhánh feature/phuc-library-contract; ưu tiên upload/quota, queue, Android retry và start.ps1. Chưa commit/push. Đây là review lượt đầu, chưa phải nghiệm thu hay rà toàn bộ 70 file. Kết quả test do agent trước báo trên Linux được giữ nguyên lịch sử, chưa xác nhận lại trên môi trường demo.

## Vấn đề cần sửa trước khi tích hợp

### P1 – Lượt upload cũ có thể ghi đè byte của lượt tiếp quản

`services/backend/api/library/service.py:265` cho phép tiếp quản mục UPLOADING sau 600 giây bằng cách đổi updated_at, nhưng không đổi storage_key. Bản gốc và thumbnail đều dùng key chung (dòng 228, 231, 237). `storage.py:52` bật x-upsert=true. Kết quả có thể xảy ra: A bị chậm, B tiếp quản rồi ghi/commit byte B, A hoàn thành put sau đó và ghi byte A vào cùng key. _commit_item từ chối token A nhưng từ chối DB không hoàn tác được put Storage đã xảy ra; DB/SHA/thumbnail có thể không còn khớp tệp. Đây là phát hiện từ đọc mã và đối chiếu semantics Storage, chưa tái hiện bằng DB/Storage thật.

Cần namespace riêng cho từng lượt truyền và cơ chế xác nhận key của lượt thắng. Dọn key của lượt thua phải kiểm tra không phải key đang được photos tham chiếu; đặc biệt phân biệt lỗi trước commit với mất phản hồi sau commit. Không chỉ bỏ upsert rồi coi đã sửa hoàn toàn. Thêm regression hai luồng, trì hoãn ghi A tới sau khi B commit, đối chiếu byte/hash, quota và số job; kiểm bù trừ khi phản hồi commit bị mất.

Tài liệu chính thức đối chiếu: https://supabase.com/docs/guides/storage/uploads/standard-uploads (Overwriting files / Concurrency: x-upsert cho phép lượt ghi hoàn tất sau thay nội dung).

### P1 – Android retry có thể không gửi lại mục mất mạng trước PUT

`UploadCoordinator.kt:43–47`: retryFailed gọi refreshBatch rồi chỉ gửi rows FAILED. Nếu PUT chưa tới Backend, UI ghi lỗi mạng nhưng server vẫn PENDING. refreshBatch xóa trạng thái lỗi local bằng PENDING; `UploadSession.kt:46` loại PENDING khi onlyFailed=true. Nút Thử lại không gửi tệp trong tình huống này. Nếu reserve ban đầu mất phản hồi thì session tồn tại nhưng rows có thể rỗng, retry cũng gặp cùng vấn đề.

Cần giữ tập mục lỗi/chưa xác nhận của client và đối chiếu trạng thái server; tiếp tục mục PENDING phù hợp, không gửi lại STORED hay tranh UPLOADING còn hợp lệ. Test lỗi mạng trước PUT, mất response reserve, mất response sau PUT thành công, sau đó retry cùng requestId/itemId và đếm số ảnh/quota. Đây là phân tích luồng code, chưa chạy Android build vì thiếu shell/Gradle.

### P1 – CLEANUP_PENDING có thể giữ quota không thời hạn

`service.py:374` có retry_cleanup nhưng không thấy lịch gọi khi startup hoặc tác vụ vận hành tự động trong đường chạy đã bàn giao; runbook cũ cũng ghi còn thiếu. Khi delete Storage tạm lỗi, mục ở CLEANUP_PENDING giữ reserved_bytes; PUT sau đó luôn trả 503. Người dùng retry không giải quyết được nếu không có tác vụ dọn.

Cần một cơ chế phục hồi bền vững với lịch retry, tránh hai tác vụ cleanup cũ xóa tệp của lượt mới. Test Storage delete lỗi rồi phục hồi, khởi động lại tiến trình, quota được giải phóng đúng một lần và mục retry được. Không coi việc chỉ có hàm retry_cleanup là đã có cơ chế chạy lại.

## Đã sửa trong lượt review

`start.ps1`: bọc kết quả Import-DotEnv bằng @() trước khi đọc Count. PowerShell 5.1 với StrictMode ném lỗi khi kết quả duy nhất là một string; @() xử lý cả 0/1/n biến. Đã xác minh hành vi bằng lệnh PowerShell 5.1 độc lập và parser script; chưa chạy script vận hành đầy đủ.

## Kiểm chứng tại máy demo

- PASS: parse cú pháp 38 file Python bằng Python 3.11. Không thay cho chạy test hay Python >=3.12 được pyproject yêu cầu.
- PASS: 12 file ví dụ hợp đồng bằng jsonschema, gồm kiểm format.
- PASS: PowerShell 5.1 parser của start.ps1, trước/sau sửa.
- BLOCKED: chạy start.ps1 -Profile test -DryRun bị AuthorizationManager/ExecutionPolicy từ chối; không thay chính sách máy hoặc lách kiểm tra.
- NOT VERIFIED: pytest worker/backend. Python hiện tại thiếu pytest/psycopg; thử cài dependencies vào vị trí tạm chưa cung cấp được import khả dụng cho lượt chạy test. Không suy ra test đã đạt từ log pip hoặc từ syntax check.
- BLOCKED: Docker CLI có nhưng Docker engine Linux chưa chạy. Chưa có DB test hoặc .env trong checkout. Không kiểm lại được PostgreSQL/Supabase thật, nền Cương, PaddleOCR, model hoặc Android.
- Dung lượng quan sát: D còn khoảng 115,5 GiB; C/Temp còn khoảng 8,4 GiB. Điều này có thể giải thích báo cáo cần 17 GB ở môi trường agent trước, nhưng chưa kiểm tra cơ chế cấp môi trường của ứng dụng đó. Không xóa file người dùng.

## Thứ tự tiếp theo

1. Sửa ba vấn đề P1 và thêm regression mô tả ở trên; giữ nguyên quyền sở hữu file.
2. Ráp nền Cương và shell/model của Huy; thiết lập môi trường Python phù hợp trên ổ D và DB/bucket test được nhóm xác nhận.
3. Chạy lại test bằng môi trường đó, OCR/model/Storage thật và build Android; sau đó mới chạy 5 ca U006 và cập nhật bằng chứng hệ thống thật.

Các lượt test Linux trong runbook trước vẫn là kết quả agent báo, không bị đổi thành kết quả local. Chưa có cơ sở ghi đạt mốc 06/12.


## Review lần hai – sau bản sửa P1

Đã đọc trực tiếp service/repository/cleanup/router, migration 003 và Android retry cùng các regression mới. Bản sửa đã có đủ ba cơ chế đã yêu cầu: key theo attempt_id, đối chiếu lại trạng thái server khi retry, hàng đợi dọn tệp bền vững và router lifespan. Không còn thấy đường dùng chung key của hai lượt truyền như bản cũ. Chưa xác nhận lại SQL/cạnh tranh bằng PostgreSQL tại máy demo, vì vậy đây là kết quả review mã chứ chưa đóng nghiệm thu P1.

**Kiểm thực chạy tại Windows:** Python 3.11.9, FastAPI 0.136.3, Starlette 1.2.0, Pillow 12.2.0, httpx 0.28.1. Dependencies kiểm thử được cài riêng tại `Code context/agent-review-env/deps`, không thay bộ Python hệ thống. Đây chưa phải môi trường Python >=3.12 với toàn bộ phiên bản ghim của dự án.

- Worker: **68 passed, 21 skipped** (PostgreSQL/live OCR/model chưa có).
- Backend sau bổ sung test vòng đời router: **6 passed, 33 skipped**; các test SQL/Storage thật vẫn skip.
- Kiểm FastAPI thực: parent lifespan và router lifespan đều được gọi đúng thứ tự startup/shutdown.
- Thêm `services/backend/tests/library/test_cleanup_lifecycle.py`: hai ca dùng FastAPI thật, service/scheduler fake; kiểm tự start/stop khi app có lifespan riêng và chế độ tắt cleanup. Không dùng hai ca này để kết luận SQL dọn tệp đạt.
- Parse Python: 40 file trước khi thêm test vòng đời mới, không phát hiện lỗi cú pháp.

**Điểm còn mở:** DB/Storage/OCR/model thật, build Android và ghép app của Cương chưa kiểm tại Windows. Các số 9/9 hồi quy P1, 36 test Backend ghép Cương và 87 test worker có DB vẫn là kết quả agent trước báo ở Linux, chưa chuyển thành kết quả local. Rủi ro tệp mồ côi do lượt chết ghi sau khi việc dọn đã DONE vẫn còn như mục 9 runbook; namespace riêng bảo vệ dữ liệu lượt thắng nhưng chưa có bộ quét định kỳ. Thay đổi lược đồ 003 cần Cương/Quân đối chiếu trước merge/áp dụng; không sửa trực tiếp bản đã được áp dụng ở môi trường dùng chung.

**Nhật ký:** giữ nguyên ID 013 của phiên sửa lỗi; đã ghi bù prompt giải thích module độc lập bị mất bằng ID 015, ghi rõ không khôi phục được timestamp gốc, không tự dựng lại timestamp.
