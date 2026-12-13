<h1 align="center">Thư viện ảnh cá nhân</h1>

<p align="center">
  <strong>Tìm lại bức ảnh bạn còn nhớ.</strong><br/>
  Ứng dụng Android với tìm kiếm ngữ nghĩa, nhận dạng chữ và trợ lý hội thoại.
</p>

<p align="center">
  <a href="android/README.md"><img src="https://img.shields.io/badge/Android-8.0%2B-3DDC84?logo=android&amp;logoColor=white" alt="Android 8.0 trở lên"/></a>
  <a href="android/app/build.gradle.kts"><img src="https://img.shields.io/badge/Kotlin-Jetpack_Compose-7F52FF?logo=kotlin&amp;logoColor=white" alt="Kotlin và Jetpack Compose"/></a>
  <a href="services/backend/pyproject.toml"><img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&amp;logoColor=white" alt="Backend và worker: Python 3.12 trở lên"/></a>
  <a href="services/backend/README.md"><img src="https://img.shields.io/badge/FastAPI-REST_%2B_SSE-009688?logo=fastapi&amp;logoColor=white" alt="FastAPI với REST và sự kiện server-sent"/></a>
  <a href="db/README.md"><img src="https://img.shields.io/badge/PostgreSQL-pgvector_%2B_PostGIS-4169E1?logo=postgresql&amp;logoColor=white" alt="PostgreSQL với pgvector và PostGIS"/></a>
</p>

<p align="center">
  <a href="README.md">English</a> · <strong>Tiếng Việt</strong>
</p>

<p align="center">
  <a href="#features">Tính năng</a> ·
  <a href="#architecture">Kiến trúc</a> ·
  <a href="#getting-started">Bắt đầu</a> ·
  <a href="#documentation">Tài liệu</a> ·
  <a href="#contributing">Đóng góp</a>
</p>

Tìm ảnh theo khung cảnh, đọc chữ trong ảnh hoặc thu hẹp kết quả theo thời gian và địa điểm. Tiếp tục qua hội thoại để chỉnh điều kiện, chọn ảnh và chuẩn bị một album có thể xem lại trước khi lưu.

## Giao diện

<p align="center">
  <a href="reports/Template3/evidence/integrated-pe/android-library.jpg"><img src="reports/Template3/evidence/integrated-pe/android-library.jpg" width="250" alt="Thư viện Android với ảnh nổi bật và lưới ảnh gần đây"/></a>
  <a href="reports/Template3/evidence/integrated-pe/android-proposal.jpg"><img src="reports/Template3/evidence/integrated-pe/android-proposal.jpg" width="250" alt="Đề xuất album của trợ lý với ảnh đã chọn và nút xác nhận tạo album"/></a>
</p>

<p align="center"><sub>Ảnh chụp ứng dụng Android trong kiểm thử tích hợp. Giao diện hiện chủ yếu dùng tiếng Việt.</sub></p>

<a id="features"></a>

## Tính năng

| Khả năng | Bạn có thể làm gì |
|---|---|
| **Tìm theo ý nghĩa** | Mô tả khung cảnh để tìm ảnh qua vector ảnh và văn bản của PE-Core. |
| **Tìm chữ và thông tin ảnh** | Kết hợp từ khóa OCR với ngày chụp, ngày tải lên và bộ lọc địa điểm. |
| **Tinh chỉnh qua hội thoại** | Thêm hoặc bỏ điều kiện, chọn ảnh theo số thứ tự và quay lại kết quả trước trong cùng hội thoại. |
| **Sắp xếp thành album** | Quản lý album trên giao diện hoặc nhờ trợ lý chuẩn bị album mới để xem lại và xác nhận. |
| **Lưu thư viện cá nhân** | Tải JPEG, PNG lên kho riêng tư; duyệt ảnh, thông tin chi tiết, ảnh yêu thích và kỷ niệm. |
| **Theo dõi tiến trình** | Xem trạng thái xử lý nền, sử dụng kết quả một phần và khôi phục yêu cầu bị gián đoạn. |

Xác thực email/mật khẩu có bước xác minh email. Đăng nhập Google khả dụng khi đã cấu hình nhà cung cấp tương ứng.

<a id="architecture"></a>

## Kiến trúc

API điều phối quyền truy cập thư viện và trạng thái hội thoại. Xử lý ảnh và suy luận trên GPU chạy ở các dịch vụ riêng, nên quá trình tải lên có thể hoàn tất trước khi OCR và vector ảnh sẵn sàng.

```mermaid
flowchart LR
    App["Ứng dụng Android<br/>Jetpack Compose"]
    API["FastAPI<br/>Bộ điều phối trợ lý"]
    Worker["Worker xử lý ảnh<br/>EXIF / OCR"]
    DB[("PostgreSQL<br/>pgvector / PostGIS")]
    Storage["Supabase Storage<br/>Kho ảnh riêng tư"]
    Model["Dịch vụ PE-Core<br/>Mã hóa ảnh / văn bản"]
    LLM["Gateway OpenAI<br/>Ý định / dịch mô tả"]

    App -->|REST / SSE| API
    App -.->|URL có thời hạn| Storage
    API --> DB
    API -->|Tải lên| Storage
    API --> LLM
    API -->|Văn bản| Model
    Worker -->|Công việc / kết quả| DB
    Worker -->|Đọc ảnh| Storage
    Worker -->|Ảnh| Model
```

1. **Tải lên và lập chỉ mục.** Backend lưu ảnh gốc, ảnh thu nhỏ rồi ghi công việc xử lý vào PostgreSQL. Worker trích xuất EXIF, OCR, gọi bộ mã hóa ảnh và lưu kết quả.
2. **Tìm kiếm.** Mô tả được dịch rồi mã hóa thành vector văn bản. PostgreSQL xếp hạng ảnh phù hợp trong thư viện người dùng, kết hợp các điều kiện OCR, thời gian và địa điểm.
3. **Tiếp tục hội thoại.** Mô hình văn bản trả về ý định có cấu trúc. Backend phân giải tham chiếu, kiểm tra quyền sở hữu, cập nhật trạng thái và chuẩn bị đề xuất album. Tạo album cần xác nhận đề xuất hiện tại.

### Bộ điều phối trợ lý

Harness nằm trong [`api/assistant`](services/backend/api/assistant/README.md), điều phối gateway văn bản cùng các dịch vụ tìm kiếm và album:

- **Bộ nhớ và ngữ cảnh:** trạng thái tác vụ có cấu trúc, số tin gần nhất có giới hạn, checkpoint kết quả rút gọn và truy xuất kết quả cũ trong cùng hội thoại.
- **Tương tác:** tìm kiếm mới, chỉnh điều kiện qua lượt tiếp theo, chọn ảnh, hoàn tác bộ lọc và hủy đề xuất.
- **Thực thi:** kiểm schema và tham chiếu, giới hạn số lần gọi và thời gian, thử lại có giới hạn, theo dõi yêu cầu để tránh ghi lại thao tác đã hoàn tất.
- **Khôi phục:** gợi ý tin nhắn tiếp theo và nút thử lại trên Android, giữ bản nháp khi gặp lỗi.

Xem [hướng dẫn harness](docs/PRESENTATION-HARNESS.md) để biết chi tiết triển khai và các kịch bản đánh giá.

<a id="getting-started"></a>

## Bắt đầu

### Thử các luồng hội thoại trên máy

Đây là cách ngắn nhất để tìm hiểu logic trợ lý. Bộ đánh giá dùng tài khoản tổng hợp, phản hồi mô hình cố định và dữ liệu tìm kiếm mẫu; không cần cơ sở dữ liệu, GPU hay khóa API.

Với **Python 3.12+**, chạy PowerShell từ gốc repository:

```powershell
python -m venv services/backend/.venv
.\services\backend\.venv\Scripts\python.exe -m pip install -c services/backend/requirements.lock -e "./services/backend[test]"
.\services\backend\.venv\Scripts\python.exe tools/evaluate_harness.py
```

Liệt kê kịch bản bằng `--list`, hoặc chọn một kịch bản với `--only album-name-memory`. Bộ đánh giá kiểm tra trạng thái hội thoại và tạo album. Chất lượng truy xuất cần được đánh giá riêng với ảnh thật và dịch vụ mã hóa.

### Chạy đầy đủ ứng dụng

Các script điều phối đi kèm dành cho **Windows và PowerShell**. Cài đặt các thành phần sau trước khi khởi động.

| Thành phần | Yêu cầu | Cài đặt |
|---|---|---|
| Android | Android Studio, SDK 36; thiết bị hoặc emulator Android 8.0+ | [Hướng dẫn Android](android/README.md) |
| Backend | Python 3.12+, PostgreSQL với pgvector và PostGIS, Supabase Storage riêng tư | [Hướng dẫn backend](services/backend/README.md) |
| Worker xử lý ảnh | Môi trường Python 3.12+ riêng, thư viện OCR | [Hướng dẫn worker](services/worker/README.md) |
| Dịch vụ mô hình | Python 3.11, GPU hỗ trợ CUDA, checkpoint PE-Core đã cấu hình | [Hướng dẫn mô hình](services/model/README.md) |
| Gateway văn bản | Khóa API OpenAI để phân tích ý định và dịch mô tả tìm kiếm | [Cấu hình gateway](services/backend/api/integrations/llm/README.md) |

<details>
<summary><strong>Cấu hình, khởi động và kết nối Android</strong></summary>

Sao chép file môi trường mẫu rồi điền cấu hình cơ sở dữ liệu, lưu trữ và nhà cung cấp:

```powershell
Copy-Item .env.example .env
```

Sau khi cài từng dịch vụ theo các hướng dẫn trên, áp dụng migration, chuẩn bị bucket và khởi động:

```powershell
.\scripts\demo\bootstrap.ps1 -Profile live -SkipInstall -EnsureBucket
.\scripts\demo\start.ps1 -Profile live
```

Thêm `-SeedAccounts` vào bootstrap nếu cần tạo các tài khoản demo đã cấu hình. Profile `live` dùng dịch vụ thật theo cấu hình; các thiết lập triển khai vẫn cần phù hợp với máy chủ của bạn.

Tạo `android/local.properties`:

```properties
sdk.dir=C:/path/to/Android/Sdk
API_BASE_URL=http://localhost:8000/v1/
```

Từ thư mục `android`, build rồi kết nối thiết bị USB hoặc emulator:

```powershell
.\gradlew.bat assembleDebug
adb reverse tcp:8000 tcp:8000
adb install -r app\build\outputs\apk\debug\app-debug.apk
```

Với API từ xa, dùng URL HTTPS kết thúc bằng `/v1/`. Đăng nhập Google còn cần `GOOGLE_WEB_CLIENT_ID`; xác minh email cần cấu hình nhà cung cấp email.

Dùng `start.ps1 -Profile live -Status` để xem tiến trình và `start.ps1 -Profile live -Stop` để dừng. Các lựa chọn khác nằm trong [hướng dẫn script](scripts/README.md).

</details>

<a id="documentation"></a>

## Tài liệu

| Hướng dẫn | Nội dung |
|---|---|
| [Hợp đồng API](contracts/README.md) | Schema OpenAPI và ví dụ request/response |
| [Bộ điều phối trợ lý](services/backend/api/assistant/README.md) | Trạng thái hội thoại, ý định hỗ trợ, đề xuất và xác nhận |
| [Đánh giá harness](docs/PRESENTATION-HARNESS.md) | Kịch bản offline, đánh giá mô hình thật tùy chọn và giới hạn kiểm thử |
| [Kiểm thử](tests/README.md) | Kiểm tra backend và hợp đồng API; test Android nằm trong hướng dẫn Android |
| [Cơ sở dữ liệu](db/README.md) | Migration và dữ liệu seed |
| [Các dịch vụ](services/README.md) | Điểm bắt đầu cho backend, worker và dịch vụ mô hình |

### Phạm vi hiện tại

Trợ lý hỗ trợ **tìm ảnh và đề xuất album mới**. Các thao tác thư viện khác nằm trên giao diện ứng dụng. Truy xuất lịch sử giới hạn trong cùng hội thoại; kết quả có thể chưa đầy đủ khi ảnh đang được xử lý.

API hiện chạy với một worker; nhiều worker cần dùng chung trạng thái giới hạn tần suất. Đánh giá offline kiểm tra hành vi luồng xử lý. Kiểm thử thiết bị, chất lượng truy xuất ảnh thật và nhà cung cấp thật được thực hiện riêng. Chế độ đánh giá mô hình thật được bật rõ ràng bằng `--live-llm`.

<a id="contributing"></a>

## Đóng góp

Tạo nhánh riêng, tích hợp qua `dev` rồi đưa thay đổi lên `main`. Kèm mô tả thay đổi và các kiểm tra đã chạy. Quy ước repository nằm trong [CONTRIBUTING.md](CONTRIBUTING.md).

Phát triển bởi [Ngô Nguyễn Đông Quân](https://github.com/DongQuanz), [Nguyễn Phạm Xuân Cương](https://github.com/meoden2k), [Nguyễn Lê Thanh Huy](https://github.com/thanhhuy0217) và [Nguyễn Ngọc Phúc](https://github.com/nguyenngocphucmkkt-cyber).

Dự án bắt đầu từ một môn công nghệ phần mềm. Các [báo cáo](reports/) và [tài liệu môn học](docs/course/) ban đầu được giữ lại trong lịch sử dự án.

## Giấy phép

Dự án chưa bổ sung giấy phép riêng. Thư viện phụ thuộc và bản phân phối mô hình giữ điều khoản giấy phép tương ứng.
