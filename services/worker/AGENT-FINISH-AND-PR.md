# Bàn giao hoàn tất phần Phúc và chuẩn bị commit/PR

> Cập nhật sau bàn giao: đã chạy OCR thật Windows CPU 3/3 theo văn bản chuẩn hóa không dấu, metadata 18/18; đã chuẩn bị ranh giới thật 34 tỉnh cùng manifest/checksum và dry-run importer. Xem runbook mục 17 trước khi tiếp tục, không dựng lại từ đầu. Seed chưa ghi DB, OCR tiếng Việt còn sai một dấu; các lượt DB ghép/Storage/Android/model thật chưa nghiệm thu.

Người dùng là Ngọc Phúc, muốn hoàn tất tối đa phần mình trước mốc 06/12 rồi tự push. Tiếp tục từ mã có sẵn, ưu tiên khép các việc còn thiếu, không triển khai lại từ đầu. Chỉ dùng tên **AI agent** trong mã nguồn, tài liệu, nhật ký, mô tả commit/PR và bằng chứng; không chèn tên thương mại công cụ.

## 1. Đọc và bảo toàn trước khi làm

- Đọc `AGENTS.md`, `docs/TEMPLATE3-HANDOFF.md` mục phân công/hợp đồng, `docs/ai-usage/README.md`, README các thư mục định sửa, `docs/demo-runbook-phuc.md` mục 12–14, `docs/review-phuc-20261204.md` và các hợp đồng liên quan. Ghi nhật ký đúng quy định, đọc lại trước khi ghi để không mất dòng của phiên khác.
- Repo: `D:\Học Kì I năm 3\Nhập môn công nghệ phần mềm\Code context\Đồ án SE\Đồ án SE`. Nhánh đã kiểm tra: `feature/phuc-library-contract`. Xác nhận lại Git status/branch thực tế.
- Working tree có rất nhiều mã nguồn **untracked** từ các phiên trước. Chúng là bài làm cần giữ; không dùng clean/reset/checkout đè, không stash, đổi nhánh, merge hoặc rebase tự động. Không coi file untracked là file tạm có thể xóa.
- Chỉ sửa phần Phúc theo bảng sở hữu. Không sửa `api/main.py`, core/auth, pyproject Backend, Gradle/core Android, code Search/model hoặc hợp đồng của đồng đội. Chỗ cần người khác sửa thì chuẩn bị đoạn hướng dẫn/patch đề xuất trong tài liệu bàn giao, không tự áp dụng.
- Không tự commit/push/mở PR trong lượt này. Chuẩn bị diff và lệnh chính xác để người dùng thực hiện. Không dùng `git add .` hoặc `git add -A`.
- Giữ nguyên hai bản bàn giao lịch sử `AGENT-HANDOFF.md`, `AGENT-FULL-SCOPE.md`; các ghi chú mới có thể bổ sung ở runbook/README/bản bàn giao tiếp.

## 2. Kết quả đã xác minh — phân biệt với nghiệm thu thật

Các con số dưới đây là kết quả lịch sử đã chạy. Kiểm lại bằng chứng trong repo trước khi trích dẫn, không tự gắn chúng cho mã mới chưa chạy.

- Windows, DB PostgreSQL 17.6 thật, vector 0.8.2/PostGIS 3.3.7: worker **87 passed, 2 skipped**; Backend **50 passed, 2 skipped**. Storage/auth/model là giả, 001/002 là fixture subset. Đây là **bản migration 003 trước khi thêm view Search**; SHA-256 cũ nằm trong runbook mục 14. Không chứng minh nền Cương thật hoặc migration hiện tại đã qua DB.
- Worker Python 3.13.17 sau sửa giao thức model: **74 passed, 22 skipped**, không DB/live OCR/model. Môi trường đã có: `Code context/agent-review-env/worker313/Scripts/python.exe`.
- EXIF/GPS/orientation: **18/18** ảnh kiểm soát đạt. Có 20 ảnh hợp lệ + 2 tệp lỗi và manifest tại `demo/fixtures/images/`; không cần người dùng tự kiếm ảnh để bắt đầu. Ảnh tổng hợp không phải benchmark chất lượng truy hồi ảnh đời thường.
- Model handoff: **2 test đạt** với `server.py`/`encoder.py` nguyên bản Huy, encoder giả được tiêm và HTTP in-process. Không phải model/GPU thật.
- `start.ps1`: parser Windows PowerShell 5.1 đạt, chưa chạy script. Không vượt ExecutionPolicy.
- Android snapshot shell Huy + thư viện Phúc: **`:app:compileDebugKotlin` exit 0**. Unit test chưa đạt, chưa có APK. Lần retry cache ASCII dừng giữa chừng, không có tổng kết; tại lần kiểm tra cuối không còn tiến trình build hoạt động. Không gọi đây là test/APK PASS.
- Chưa chạy Storage thật, OCR thật thành công, GPU model thật hoặc nghiệm thu app chọn–tải–mở ảnh.

## 3. Các thay đổi mới phải giữ và review

1. Migration `003_library.sql`: thêm view `library_search_photos`, 15 cột theo port Huy, `security_invoker`, chỉ đọc, không chứa Storage key, quyền client được thu hồi; chỉ cấp SELECT cho service_role nếu role có sẵn. Đã parse SQL/PLpgSQL; `test_search_projection.py` chưa chạy trên DB. Kiểm đặc biệt quyền view và sự tương thích nền Cương; không tự áp dụng migration.
2. Worker tách tên model logic `PE-Core-L14-336` khỏi đường dẫn `MODEL_CHECKPOINT`. Probe model dùng **POST `/tokenize`**, kiểm model/revision/tokenCount; entrypoint Huy **`server:app`**. Backend vẫn dùng `/health/ready`. Đừng khôi phục probe `/health/ready` cho model.
3. Ba P1 từ phiên trước: Storage key theo `attempt_id` chống lượt cũ ghi đè; Android retry hỏi lại trạng thái server; cleanup task bền vững/lease/quota chỉ trả một lần. Giữ các regression, không đơn giản hóa mất bảo vệ.

Refs có sẵn ở lần đối chiếu: Cương `origin/feature/auth-session` d5996c8; Huy `origin/feature/template3-search` e625945; Quân `origin/feature/assistant-albums` 320c3a4. Đây là refs local, không khẳng định hiện là remote head mới nhất. Có thể đọc bằng git show/archive, không trộn tự động vào working tree nhiều file chưa commit.

## 4. Làm tiếp theo thứ tự

### A. Chốt phần có thể kiểm độc lập

- Review nhanh diff Phúc mới nhất với hợp đồng thật của Huy/Cương, sửa lỗi trong phạm vi sở hữu. Cập nhật những README/bàn giao còn nói “chưa có Gradle/model contract” hoặc ví dụ wire model dùng checkpoint filepath; giữ kết quả lịch sử và ghi rõ trạng thái mới.
- Chạy kiểm phù hợp không DB cho phần mới sửa, dùng môi trường đã có; không dựng lại toàn bộ Python/SDK khi chưa cần. Chỉ chạy kiểm hồi quy có ích. Kiểm lại cú pháp PowerShell bằng parser nếu sửa script.
- Nếu đọc thấy lỗi nền đồng đội thì ghi việc cần chủ sở hữu xử lý; không sửa giùm.

### B. OCR CPU thật với ảnh có sẵn

- Helper: `python services/worker/tests/windows_ocr_check.py`. Nó chọn worker313, không đọc `.env`, loại biến DB/Storage bí mật khỏi tiến trình con, kiểm metadata và ảnh chữ Anh/Việt/trắng, ghi JSON mới cho mỗi lượt.
- Python và PaddleOCR 3.8.0/PaddlePaddle 3.3.1/PaddleX 3.8.0/Pillow 13 đã cài. Cache ngoài repo: `Code context/agent-review-env/pdx`. Detector đã tải qua BOS chính thức.
- Lỗi lần trước: Paddle legacy dataset muốn ghi cache trong profile Windows bị từ chối. Helper hiện đã cấu hình `USERPROFILE` **chỉ cho tiến trình chẩn đoán con** vào `agent-review-env/ocr-profile`, cùng các biến cache chính thức; bản sửa này chưa xác minh OCR thành công. Không đổi profile hệ thống, ACL hoặc patch vendor. Không tắt TLS/kiểm bảo vệ để tải model.
- Thử có giới hạn, ghi nguyên nhân nếu không qua. Không giả kết quả OCR, không thay bằng mock rồi ghi “thật”. OCR chỉ PASS khi có actual đối chiếu expected cả ba ảnh; ghi phiên bản/thời gian.

### C. Android unit test và APK nếu môi trường cho phép

- Shell Huy đã có ở ref trên. Snapshot ngoài repo `Code context/agent-review-env/android-e625945/android`; SDK `agent-review-env/android-sdk`; JDK 17 tại `C:\Program Files\Eclipse Adoptium\jdk-17.0.20.101-hotspot`.
- `agent-review-env/android-build-last.json` ghi lần compile đạt/test lỗi. Các `android-build-*.log`, `android-ascii-*.log` chứa chi tiết. Lỗi đã thấy là Java JdkImageTransform truyền đường dẫn cache tiếng Việt. Harness thử nghiệm `agent-review-env/android_build_probe.py` chỉ là công cụ tạm, phải đọc/review trước dùng, không giả định đã hoạt động trọn vẹn.
- Môi trường sandbox trước có Temp riêng theo từng lượt lệnh; đường dẫn Temp cũ có thể không truy cập lại được. Nếu build trong Temp, copy và xuất kết quả phải cùng phiên. Windows long path có thể cần prefix cho cả nguồn lẫn đích. Không di chuyển/xóa repo gốc hay tắt kiểm bảo vệ để chữa lỗi.
- Chỉ sửa feature/library và test Phúc. Chạy unit test thư viện rồi assembleDebug nếu được. Báo tách bạch compile PASS, unit test PASS/FAIL, APK build, cài máy và thao tác thật. Shell hiện còn cần Huy ráp navigation/auth/image slots; APK shell không chứng minh thư viện chạy thật.
- Nếu sau khoảng 10 phút vẫn chỉ xử lý hạ tầng mà chưa tiến triển, dừng nhánh kiểm đó, ghi lỗi cụ thể và tiếp tục chuẩn bị thay đổi để review/push. Không dành thêm hàng chục phút cài lại cache vô hạn.

### D. Những việc đang chờ — không tự suy ra quyền mới

- **DB:** Người dùng đã chọn tiếp tục đọc/ghép code nhưng giữ test DB ghép bị chặn. Bộ duyệt trước từ chối tiến trình chứa mật khẩu DB và phát sinh telemetry chưa xác minh. Không chạy lại, không chuyển shell/công cụ/môi trường để lách quyết định này. Hai test view mới giữ NOT RUN; cần quyết định riêng của người dùng trước khi mở lại phần đó.
- **Storage:** Cương chưa bàn giao URL/key. Không có cấu hình nhóm thì không thể nghiệm thu upload thật. Không hỏi dán secret vào chat, không dùng dự án Supabase khác; ghi hướng dẫn Cương điền `.env` local qua kênh riêng và tên bucket test cần xác nhận.
- **Model/GPU:** cần checkpoint và lịch GPU với Huy; không tải model nhiều GB hoặc thay driver chỉ để mở rộng phạm vi. Máy nhận diện RTX 2050 4GB chỉ là thông tin thiết bị, chưa phải số đo inference.
- **Seed tỉnh, email/ngrok, start.ps1:** kiểm tình trạng trong runbook/handoff, hoàn tất phần độc lập trong quyền sở hữu nếu có thể; thiếu nguồn/quyền/cấu hình phải ghi rõ. Không ngầm mở public tunnel cho app dùng danh tính giả.

## 5. Chuẩn bị cho người dùng push

- Cập nhật runbook và bằng chứng bằng kết quả thực. Ghi rõ phần nào có thể gửi review, phần nào còn chặn nghiệm thu 06/12; không tuyên bố hoàn thành hết khi còn thiếu Storage/OCR/lease hoặc môi trường cần thiết.
- Kiểm Git diff, whitespace, file quá lớn và untracked thuộc Phúc; kiểm bí mật theo tên file/quy tắc và che nội dung nhạy cảm. Không in `.env`, DSN, connection.json, container.env, token/key hoặc mật khẩu.
- Không stage/commit môi trường `agent-review-env`, cache/model weights, SDK, DB data, `demo/private`, APK, log máy tạm. Kiểm cả các file untracked lồng sâu vì Git status rút gọn chỉ hiện thư mục.
- Kết thúc với danh sách **từng file/nhóm file sở hữu được chọn**, thống kê diff, kết quả kiểm, blocker và lệnh PowerShell `git add -- <đường dẫn đã review>` cụ thể. Chuẩn bị commit message, mô tả PR nhỏ vào dev (Quân review), cùng lệnh push đúng nhánh để người dùng chạy; chưa tự thực hiện commit/push. Đừng đưa lệnh ép push.
- Nếu khối thay đổi lớn, đề xuất các commit/PR tách có quan hệ phụ thuộc; giữ thay đổi nguyên vẹn, không tự tách bằng reset/stash. Nêu những thay đổi cần người khác review như view SQL mới và cơ chế router lifespan.
- Cập nhật tiến độ khoảng mỗi phút, báo bước đang vướng. Khi kết thúc báo bảng hoàn tất/còn thiếu và tối đa ba việc người dùng cần làm, không để trạng thái “đang chạy” khi tiến trình đã dừng.
