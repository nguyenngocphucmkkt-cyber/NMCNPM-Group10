# Thư viện ảnh cá nhân

[English](README.md) · **Tiếng Việt**

Ứng dụng Android để lưu trữ ảnh cá nhân, tìm ảnh bằng mô tả hoặc chữ trong ảnh và sắp xếp ảnh vào album.

Tìm kiếm kết hợp vector ảnh, OCR, thời gian và bộ lọc địa điểm. Trợ lý hội thoại hỗ trợ tinh chỉnh truy vấn và lập đề xuất album. Người dùng xem lại và xác nhận đề xuất trước khi album được tạo.

## Tính năng

- Tải ảnh JPEG, PNG lên kho lưu trữ riêng tư, duyệt thư viện và xem thông tin ảnh.
- Tìm theo mô tả, chữ trong ảnh, ngày chụp hoặc ngày tải lên và địa điểm.
- Tạo và quản lý album qua giao diện Android.
- Tinh chỉnh tìm kiếm qua hội thoại, chọn ảnh theo số thứ tự và quay lại kết quả trước.
- Xem, sửa, hủy hoặc xác nhận đề xuất album. Hoàn tác thay đổi điều kiện trong hội thoại.
- Đăng nhập bằng email/mật khẩu hoặc Google; đăng ký email có bước xác minh.
- Theo dõi xử lý ảnh và khôi phục yêu cầu bị gián đoạn mà không thực hiện lại phần đã ghi thành công.

Giao diện và chỉ dẫn cho trợ lý hiện chủ yếu dùng tiếng Việt.

## Kiến trúc

| Thành phần | Vai trò |
|---|---|
| [Ứng dụng Android](android/README.md) | Kotlin, Jetpack Compose; thư viện, tìm kiếm, album và hội thoại |
| [Backend](services/backend/README.md) | FastAPI; xác thực, truy cập ảnh, tìm kiếm, hội thoại và theo dõi yêu cầu |
| [Worker xử lý ảnh](services/worker/README.md) | Trích xuất EXIF, OCR và tạo vector ảnh ở nền |
| [Dịch vụ mô hình](services/model/README.md) | Bộ mã hóa ảnh và văn bản PE-Core |
| [Cơ sở dữ liệu](db/README.md) | PostgreSQL với pgvector và PostGIS |
| Lưu trữ và tích hợp | Supabase Storage, gateway văn bản OpenAI và các dịch vụ email/Google tùy chọn |

Ảnh được xử lý ở nền sau khi tải lên. Tìm kiếm đọc metadata, chữ và vector đã tạo. Mô hình văn bản phân tích yêu cầu; backend phân giải tham chiếu ảnh, kiểm tra quyền và thực hiện thao tác đã được xác nhận.

## Thử các luồng hội thoại

Bộ đánh giá offline dùng tài khoản, phản hồi mô hình và kết quả tìm kiếm tổng hợp. Không cần cơ sở dữ liệu, khóa API hoặc GPU.

Dùng Python 3.12 trở lên. Chạy PowerShell từ gốc repository:

~~~powershell
python -m venv services/backend/.venv
.\services\backend\.venv\Scripts\python.exe -m pip install -c services/backend/requirements.lock -e "./services/backend[test]"
.\services\backend\.venv\Scripts\python.exe tools/evaluate_harness.py
~~~

Dùng `--list` để xem các kịch bản hoặc `--only <id>` để chạy một kịch bản. Các phép kiểm này xác minh trạng thái hội thoại và luồng album. Chất lượng tìm kiếm cần được đánh giá riêng bằng ảnh thật.

## Chạy ứng dụng

Các script điều phối đi kèm dành cho Windows và PowerShell. Cấu hình đầy đủ cần:

- Android Studio với SDK 36; ứng dụng hỗ trợ Android 8.0 trở lên.
- Python 3.12 trở lên cho backend và worker, cùng Python 3.11 cho dịch vụ mô hình.
- PostgreSQL có pgvector, PostGIS và bucket Supabase Storage riêng tư.
- GPU hỗ trợ CUDA và checkpoint PE-Core đã cấu hình cho dịch vụ mã hóa hiện tại.
- Khóa API OpenAI để phân tích yêu cầu hội thoại và dịch mô tả tìm kiếm. Xác minh email và đăng nhập Google cần cấu hình nhà cung cấp tương ứng.

### Cấu hình dịch vụ

Sao chép file môi trường mẫu, sau đó điền cấu hình cơ sở dữ liệu, lưu trữ và nhà cung cấp:

~~~powershell
Copy-Item .env.example .env
~~~

Xem [cấu hình backend](services/backend/README.md), [cài đặt worker](services/worker/README.md) và [cài đặt mô hình](services/model/README.md). Worker và dịch vụ mô hình dùng các môi trường Python riêng.

Sau khi chuẩn bị xong các môi trường và cấu hình:

~~~powershell
.\scripts\demo\bootstrap.ps1 -Profile live -SkipInstall -EnsureBucket
.\scripts\demo\start.ps1 -Profile live
~~~

Bootstrap áp dụng migration; `-EnsureBucket` còn chuẩn bị bucket lưu trữ. Thêm `-SeedAccounts` nếu cần tạo các tài khoản demo đã cấu hình. Profile `live` dùng dịch vụ thật theo cấu hình; đây không phải bộ cấu hình triển khai production.

Xem trạng thái hoặc dừng tiến trình:

~~~powershell
.\scripts\demo\start.ps1 -Profile live -Status
.\scripts\demo\start.ps1 -Profile live -Stop
~~~

### Kết nối Android

Tạo `android/local.properties` với đường dẫn SDK và địa chỉ API:

~~~properties
sdk.dir=C:/path/to/Android/Sdk
API_BASE_URL=http://localhost:8000/v1/
~~~

Với thiết bị kết nối USB hoặc emulator, chạy từ thư mục `android`:

~~~powershell
.\gradlew.bat assembleDebug
adb reverse tcp:8000 tcp:8000
adb install -r app\build\outputs\apk\debug\app-debug.apk
~~~

Với API từ xa, dùng URL HTTPS kết thúc bằng `/v1/`. Đăng nhập Google còn cần `GOOGLE_WEB_CLIENT_ID`; xem [hướng dẫn Android](android/README.md).

## Phát triển và kiểm thử

Backend, worker và Android có các bộ test riêng. Xem [hướng dẫn kiểm thử](tests/README.md) cho backend và hợp đồng API, hoặc [hướng dẫn Android](android/README.md) cho test JVM và thiết bị.

[Hướng dẫn đánh giá trợ lý](docs/PRESENTATION-HARNESS.md) trình bày các kịch bản offline, cách bật kiểm tra mô hình thật và giới hạn của từng chế độ. Chế độ mô hình thật chỉ bật khi truyền `--live-llm` và sử dụng tài khoản API đã cấu hình.

Phạm vi và giới hạn hiện tại:

- API được cấu hình với một worker. Cần kho giới hạn dùng chung trước khi chạy nhiều API worker.
- Trợ lý hội thoại hỗ trợ tìm ảnh và đề xuất album mới. Các thao tác thư viện khác nằm trên giao diện ứng dụng.
- Kết quả có thể chưa đầy đủ khi ảnh vẫn đang được xử lý. Truy xuất lịch sử giới hạn trong hội thoại hiện tại.

## Cấu trúc dự án

~~~text
android/       Ứng dụng Android
services/      Backend, worker xử lý ảnh và dịch vụ mô hình
db/            Migration và dữ liệu seed
contracts/     Schema API và ví dụ request/response
tests/         Kiểm thử liên module và end-to-end
evals/         Kịch bản đánh giá hội thoại
scripts/       Cài đặt và quản lý tiến trình cục bộ
docs/          Kiến trúc, hướng dẫn cài đặt và lịch sử dự án
reports/       Báo cáo yêu cầu, thiết kế và kiểm thử ban đầu
tools/         Công cụ đánh giá và dựng tài liệu
~~~

Tạo nhánh riêng cho thay đổi, tích hợp qua `dev`, rồi đưa các thay đổi đã review lên `main`. Quy ước repository nằm trong [CONTRIBUTING.md](CONTRIBUTING.md).

## Tác giả và lịch sử dự án

| Thành viên | GitHub |
|---|---|
| Ngô Nguyễn Đông Quân | [DongQuanz](https://github.com/DongQuanz) |
| Nguyễn Phạm Xuân Cương | [meoden2k](https://github.com/meoden2k) |
| Nguyễn Lê Thanh Huy | [thanhhuy0217](https://github.com/thanhhuy0217) |
| Nguyễn Ngọc Phúc | [nguyenngocphucmkkt-cyber](https://github.com/nguyenngocphucmkkt-cyber) |

Dự án bắt đầu từ một đồ án môn công nghệ phần mềm. Báo cáo và tài liệu môn học ban đầu được giữ tại [reports/](reports/) và [docs/course/](docs/course/).

## Giấy phép

Dự án chưa bổ sung giấy phép riêng. Điều khoản của thư viện và mô hình bên thứ ba nằm trong các bản phân phối tương ứng.
