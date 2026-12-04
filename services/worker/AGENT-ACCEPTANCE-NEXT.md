# Bàn giao tiếp tục nghiệm thu module độc lập của Phúc – trước 06/12

> Cập nhật sau bàn giao: đã chạy OCR thật Windows CPU 3/3 theo văn bản chuẩn hóa không dấu, metadata 18/18; đã chuẩn bị ranh giới thật 34 tỉnh cùng manifest/checksum và dry-run importer. Xem runbook mục 17 trước khi tiếp tục, không dựng lại từ đầu. Seed chưa ghi DB, OCR tiếng Việt còn sai một dấu; các lượt DB ghép/Storage/Android/model thật chưa nghiệm thu.

Đọc AGENTS.md, docs/TEMPLATE3-HANDOFF.md mục 3–5, docs/demo-runbook-phuc.md mục mới nhất, docs/review-phuc-20261204.md, AGENT-FULL-SCOPE.md và README các thư mục sở hữu. Giữ nguyên code hiện có; chỉ sửa phần Phúc. Ghi AI usage trung thực bằng tên AI agent, không tên thương mại công cụ. Không tự commit/push/merge hay sửa nền của đồng đội.

## Trạng thái đã xác nhận

- Windows có Python 3.11.9. Đã chạy local: worker 68 passed/21 skipped, Backend 6 passed/33 skipped. Môi trường này chưa khớp toàn bộ phiên bản ghim/Python >=3.12.
- Ba P1 đã sửa trong code, có regression SQL agent trước báo đạt trên Linux. Windows chưa chạy lại ca DB.
- demo/fixtures/images hiện có 20 ảnh hợp lệ + 2 tệp lỗi, kèm manifest và nguồn. Chạy verify_samples.py trước sử dụng. Chỉ 2 ảnh natural đã tải; không nói đã tải đủ 8 hay coi thẻ tổng hợp là ảnh đời thường để đo chất lượng retrieval.
- Docker Desktop đã được người dùng mở, nhưng phiên kiểm tra có thể bị từ chối quyền Docker API. Không lách quyền bằng mở TCP Docker, đổi ACL hay tắt cơ chế bảo vệ.

## Tiếp tục theo thứ tự, tự làm tối đa phần có thể

**Cập nhật Windows 04/12, sau các trạng thái ban đầu ở trên:** DB local đã chạy được. Phiên AI agent kết nối loopback và chạy worker **87 passed/2 skipped**, Backend **50 passed/2 skipped**; các ca P1 và lease nằm trong bộ đã chạy. Migration 003 thật, 001/002 là fixture subset; Storage/danh tính/OCR/model trong test vẫn giả. Xem runbook mục 12 và `reports/Template3/evidence/TC-U006-05/windows-db-verification.md`. Không cần dựng lại DB hoặc lặp bước 1–2 khi mã không đổi. Helper đã sửa tài khoản init Supabase và quyền thư mục tạm. Đang chuẩn bị môi trường `Code context/agent-review-env/worker313` với Python 3.13.17 và extra `[ocr,test]`; đọc runbook mới nhất để biết cài/OCR đã hoàn tất chưa. Repo chưa có `.env` Storage của nhóm và chưa có Gradle shell Android. Không dùng dự án Supabase khác để thay thế.

**Cập nhật 04/12 tối:** Gradle shell Android đã có ở nhánh Huy e625945 (ghép thử ngoài working tree, compile Kotlin đạt); hợp đồng model đã có (`server:app`, POST `/tokenize`). Trạng thái mới nhất xem runbook mục 15–16.

1. Nếu có quyền Docker: từ gốc repo chạy `python services/backend/tests/library/local_checks.py start-and-test`. Script chỉ quản lý container label riêng group10-phuc-test-db, DB group10_test tại loopback 55432, credentials/data trong demo/private. Helper chưa được kiểm thực tế khởi tạo container do quyền Docker; review script và sửa trong phạm vi nếu cần. Không động tới DB/volume/container khác. Không in connection.json/container.env. Nếu script không chạy do quyền, báo người dùng chạy đúng một lệnh trong terminal của họ rồi lấy kết quả, không coi test đã đạt.
2. Chạy lại 9 ca P1, queue/lease và upload với PostgreSQL thật. Dùng prerequisite fixture subset khi 001/002 chưa có và ghi rõ; không bịa đã ghép nền Cương. Đối chiếu byte ảnh/quota/photoId/job thực.
3. Chuẩn bị môi trường worker đúng phiên bản Python và deps trên ổ D, cài OCR CPU riêng. Không đổi driver/CUDA hệ thống; không tải PE-Core lớn trong worker. Chạy OCR thật trên controlled/vietnamese.png và english.png, EXIF trên captured_with_offset.jpg/gps_synthetic_nha_trang.jpg/missing_exif.jpg; đối chiếu expected trong manifest. Ghi phiên bản, thời gian, actual và lỗi nếu tải model bị chặn.
4. Upload Storage thật cần SUPABASE_URL, server secret và bucket test riêng do người dùng/Cương cấu hình ở .env local; không yêu cầu dán secret vào chat. Chưa có cấu hình thì chuẩn bị hướng dẫn, không giả Storage thật. Có thể cung cấp test app loopback có identity fixture gắn nhãn để thử thư viện độc lập; không sửa main/core/auth và tuyệt đối không mở ngrok cho app danh tính giả.
5. Dịch vụ encoder có thể dùng fixture vector1024 theo handoff 06/12; phân biệt model thật/fixture trong log/evidence. Không sửa contracts/model.yaml của Huy. Đo GPU thật cần code model của Huy, không tự báo đã đo.
6. Android chỉ sửa feature/library và test của Phúc. Khung Gradle/core chưa có thì cung cấp interface và hướng dẫn Huy ráp, không viết shell thay Huy. Chỉ ghi APK đạt khi build/cài và chọn-tải-mở ảnh thật.
7. Cập nhật runbook và 5 thư mục evidence TC-U006 bằng kết quả thật; ca blocked/not run giữ nguyên trạng thái. Không lặp lại mở rộng tính năng mới khi đường upload-worker chưa khép. Không tự thay kết quả Linux cũ thành kết quả Windows.

Kết thúc bằng bảng hoàn tất/còn thiếu, lệnh chạy, môi trường/phụ thuộc thật-fake, file thay đổi và việc cần Phúc thao tác. Giữ công việc có thể review bằng working tree; bảo toàn mọi bản ghi nhật ký của các phiên khác.
