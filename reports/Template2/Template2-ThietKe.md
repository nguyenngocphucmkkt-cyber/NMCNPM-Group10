---
lang: vi
---

<!--
HƯỚNG DẪN ĐIỀN (không hiển thị trong HTML/PDF)

- Cấu trúc bám theo Template2-ThietKe.docx của giảng viên (mục 1-4) và thêm mục 5 Thiết kế giao diện
  theo phần "Tài liệu tập trung vào" của template.
- Nội dung trong [ngoặc vuông] và đoạn in nghiêng là gợi ý: thay bằng nội dung thật, rồi xóa gợi ý.
- Thiết kế phải bám Template1 (reports/Template1/Template1-PhanTich.md): mỗi lớp, bảng dữ liệu và màn hình
  nên truy được về chức năng hoặc Use Case tương ứng.
- Tiêu đề mục (##, ###, ####) không được trùng chữ nhau vì mục lục PDF tìm trang theo tiêu đề.
  Phần lặp lại trong từng lớp/màn hình dùng chữ đậm thay cho tiêu đề.
- Bảng dài đặt trong khối ::: {.spec-table .<loại>} để giữ độ rộng cột và viền khi bảng sang trang.
- Hình sơ đồ: lưu PNG trong images/diagrams/ (GitHub xem được) và SVG cùng tên (HTML/PDF dùng bản vector).
  Ảnh màn hình: lưu trong images/screens/<nhóm>/.
- Khi có hình thật, thay khối ::: {.figure-placeholder} bằng dòng ![Hình x.y. Tên hình](images/...).
- Dựng HTML/PDF: python tools/build_report.py --template 2   (xem tools/README.md).
-->

# TÀI LIỆU THIẾT KẾ

**Tên đề tài:** HỆ THỐNG LƯU TRỮ HÌNH ẢNH TÍCH HỢP TÁC NHÂN THÔNG MINH PHỤC VỤ TRUY VẤN DỮ LIỆU

**Môn học:** Nhập môn Công nghệ phần mềm

**Nhóm:** 10

## 1. Bảng đánh giá thành viên

| MSSV | Họ tên | % đóng góp (tối đa 100%) | Chữ ký |
|---|---|:---:|---|
| 24120505 | Ngô Nguyễn Đông Quân | [Điền tỷ lệ] | [Điền chữ ký] |
| 24120499 | Nguyễn Phạm Xuân Cương | [Điền tỷ lệ] | [Điền chữ ký] |
| 24120501 | Nguyễn Lê Thanh Huy | [Điền tỷ lệ] | [Điền chữ ký] |
| 24120214 | Nguyễn Ngọc Phúc | [Điền tỷ lệ] | [Điền chữ ký] |

## 2. Mô hình quan niệm

![Hình 2.1. Mô hình quan niệm](images/diagrams/02-mo-hinh-quan-niem.png)

Mô hình gồm các nhóm thực thể sau:

- **Tài khoản và lưu trữ:** Tài khoản, Gói dung lượng, Ảnh, Album và Tỉnh thành. Mỗi tài khoản có thư viện riêng và sử dụng một gói dung lượng. Một ảnh có thể thuộc nhiều album.
- **Tìm kiếm trực tiếp:** Lượt tìm trực tiếp và Mục kết quả tìm. Mỗi lượt tìm lưu điều kiện và danh sách kết quả theo thứ tự.
- **Hội thoại:** Hội thoại, Tin nhắn và Mục kết quả hội thoại. Hội thoại lưu tin nhắn và ngữ cảnh để xử lý yêu cầu nối tiếp.
- **Thao tác qua tác nhân:** Đề xuất thao tác và Mục đề xuất. Đề xuất lưu nội dung thay đổi cùng các đối tượng cần được người dùng xác nhận.
- **Theo dõi xử lý:** Yêu cầu xử lý lưu mã yêu cầu, đầu vào, trạng thái và kết quả để tra cứu khi mất kết nối hoặc gửi lại.

Các ràng buộc chính của mô hình:

- Các liên kết giữa dữ liệu cá nhân như ảnh, album, lịch sử tìm kiếm, hội thoại và đề xuất phải nằm trong cùng tài khoản. Gói dung lượng và Tỉnh thành là các danh mục dùng chung. Một tài khoản có thể đăng nhập bằng Google, email và mật khẩu hoặc cả hai phương thức đã liên kết.
- Album chỉ chứa liên kết đến ảnh. Thêm ảnh vào nhiều album không tạo bản sao và không làm tăng dung lượng lưu trữ. Mỗi cặp album–ảnh chỉ xuất hiện một lần.
- Ảnh lưu metadata, văn bản OCR và vector embedding kèm tên, phiên bản mô hình. Trạng thái xử lý metadata, OCR và embedding được theo dõi riêng với trạng thái lưu trữ.
- Mỗi tài khoản giữ tối đa 10 lượt tìm trực tiếp. Hội thoại lưu toàn bộ tin nhắn nhưng chỉ giữ danh sách ảnh của phản hồi mới nhất.
- Khi sửa đề xuất chưa bắt đầu thực hiện, hệ thống giữ nguyên mã và tăng phiên bản. Người dùng phải xác nhận đúng phiên bản hiện tại. Nội dung đã hiển thị trong tin nhắn cũ được giữ nguyên để xem lại.
- Khi gửi lại cùng thao tác, ứng dụng giữ nguyên mã yêu cầu và thông tin đầu vào. Hệ thống trả trạng thái hoặc kết quả đã lưu và không thực hiện lại phần đã thành công.
- Các mục kết quả và mục đề xuất giữ mã ảnh lịch sử khi ảnh bị xóa. Liên kết đến ảnh không còn khả dụng sẽ không được dùng để mở ảnh.


## 3. Thiết kế kiến trúc

### 3.1. Sơ đồ kiến trúc

#### 3.1.1. Cây phân rã hệ thống

![Hình 3.1. Cây phân rã hệ thống](images/diagrams/03-cay-phan-ra.png)

Hệ thống gồm ứng dụng Android, Backend, Worker xử lý ảnh, dịch vụ mô hình và các dịch vụ ngoài. Phần truy vấn và dịch mô tả là module trong Backend. Dịch vụ mô hình chạy riêng và được dùng chung cho mã hóa ảnh và văn bản.

#### 3.1.2. Sơ đồ kiến trúc tổng thể

![Hình 3.2. Kiến trúc tổng thể và triển khai demo](images/diagrams/03-kien-truc-tong-the.png)

Hệ thống sử dụng kiến trúc Client–Server. Android gửi yêu cầu và hiển thị kết quả. Backend xác thực, kiểm tra quyền và xử lý nghiệp vụ. Worker xử lý ảnh ở nền. Dịch vụ mô hình giữ một bộ mã hóa ảnh và văn bản để API và Worker cùng sử dụng.

Trong phương án demo, Android truy cập địa chỉ HTTPS của ngrok. Ngrok chuyển tiếp REST và SSE đến API trên laptop. Android tải ảnh trực tiếp từ Storage bằng URL có thời hạn do Backend cấp. PostgreSQL lưu dữ liệu nghiệp vụ, hàng đợi và trạng thái xử lý. Storage riêng tư lưu ảnh gốc, ảnh thu nhỏ và ảnh đại diện. Backend quản lý thông tin đăng nhập và phiên trong PostgreSQL. Android lấy Google ID token để Backend xác minh khi đăng nhập Google. OpenAI Responses API được dùng cho hội thoại và dịch mô tả.

#### 3.1.3. Thành phần và trách nhiệm

::: {.spec-table .component-table}

| Thành phần | Trách nhiệm | Giao tiếp với |
|---|---|---|
| Android | Dùng Kotlin và Jetpack Compose theo MVVM và Repository, hỗ trợ từ Android 8.0 với minSdk 26. Gửi yêu cầu và theo dõi tiến độ. Khi kết nối lại, tra cứu kết quả bằng mã yêu cầu. Lấy Google ID token khi đăng nhập Google và xin URL có thời hạn để tải ảnh. | Backend qua Retrofit và OkHttp cho REST, OkHttp SSE cho sự kiện. Google Identity để lấy ID token. Storage qua HTTPS bằng URL có thời hạn. |
| API và xác thực | Tiếp nhận yêu cầu và kiểm tra phiên do Backend quản lý. BackendAuthAdapter xử lý mật khẩu, mã email và phiên. GoogleIdTokenVerifier xác minh Google ID token bằng thư viện. | Android, Google Identity, dịch vụ gửi email, PostgreSQL và các service trong Backend. |
| Service nghiệp vụ | Kiểm tra quyền sở hữu và đầu vào. Xử lý ảnh, album, dung lượng, tìm kiếm, hội thoại và đề xuất. Giữ chỗ dung lượng, tạo ảnh thu nhỏ và lưu mã yêu cầu, trạng thái, kết quả. | API, Agent, PostgreSQL, Storage và dịch vụ mô hình. |
| Agent và LLM Gateway | Diễn giải yêu cầu, hỏi lại khi thiếu và lập đề xuất thay đổi dữ liệu. Kiểm tra kết quả từ LLM trước khi gọi công cụ được phép. | Service nghiệp vụ và OpenAI API qua HTTPS. |
| Module truy vấn | Dịch riêng mô tả qua LLM Gateway, kiểm tra giới hạn token và gọi dịch vụ mô hình để mã hóa văn bản. Kết hợp tìm theo nội dung, OCR và bộ lọc. | Service tìm kiếm, LLM Gateway, PostgreSQL và dịch vụ mô hình. |
| Worker xử lý ảnh | Nhận việc từ PostgreSQL. Đọc metadata bằng Pillow và nhận dạng chữ bằng PaddleOCR trên CPU. Gọi dịch vụ mô hình để mã hóa ảnh rồi lưu kết quả. | PostgreSQL qua TLS, Storage qua HTTPS và dịch vụ mô hình qua HTTP nội bộ. |
| Dịch vụ mô hình | Nạp PE-Core-L14-336 khi khởi động và dùng lại cho các yêu cầu mã hóa ảnh, văn bản. Thực hiện lần lượt các yêu cầu suy luận. | API và Worker qua HTTP tại địa chỉ loopback. |
| Adapter Storage và lớp truy cập dữ liệu | Đọc, ghi dữ liệu theo quyền được cấp. Quản lý tệp và cấp URL có thời hạn sau khi kiểm tra quyền. | PostgreSQL và Storage riêng tư. |
| Ngrok | Cung cấp điểm vào HTTPS và chuyển tiếp REST, SSE đến API trên laptop. | Android và API FastAPI. |

:::

#### 3.1.4. Các điểm đặc biệt trong kiến trúc

**Kotlin, Jetpack Compose và MVVM trên Android.** Ứng dụng dùng Kotlin và Jetpack Compose, tổ chức theo MVVM và Repository. Phiên bản tối thiểu là Android 8.0 với `minSdk 26`. Mức này hỗ trợ các thư viện đã chọn và giảm phần xử lý tương thích với Android cũ. Retrofit kết hợp OkHttp gọi REST, còn thư viện OkHttp SSE nhận sự kiện. Lớp Use Case phối hợp các luồng nhiều bước như gửi xác nhận rồi theo dõi kết quả. Khi SSE bị ngắt, ứng dụng kết nối lại và tra cứu trạng thái bằng mã yêu cầu.

**Backend quản lý xác thực.** BackendAuthAdapter quản lý thông tin đăng nhập, mã xác minh email và phiên trong PostgreSQL. Mật khẩu chỉ được lưu dưới dạng băm. GoogleIdTokenVerifier dùng thư viện để kiểm tra chữ ký, issuer, audience và hạn dùng của Google ID token. Nếu email đã có tài khoản nhưng Google sub chưa được liên kết, Backend yêu cầu người dùng chứng minh quyền sở hữu tài khoản hiện có trước khi gắn danh tính. Không tự liên kết hoặc cấp phiên chỉ vì trùng email.

Google ID token được dùng khi đăng nhập hoặc liên kết Google. Sau khi xác minh thành công, Backend cấp phiên của ứng dụng. Các API nghiệp vụ kiểm tra phiên còn hiệu lực và quyền sở hữu dữ liệu ở mỗi yêu cầu. Supabase chỉ cung cấp PostgreSQL và Storage trong phương án này.

**Cấu hình xác thực ban đầu.** Tham chiếu hợp đồng xác thực tại §3.2.12. Mật khẩu được băm bằng thư viện Argon2id với `m = 19456 KiB`, `t = 2`, `p = 1` và salt do thư viện tạo. Mã email có 6 chữ số được sinh ngẫu nhiên an toàn, hết hạn sau 5 phút và cho phép tối đa 5 lần nhập sai trong một challenge. Hai lần gửi mã cách nhau ít nhất 60 giây, mã mới vô hiệu mã trước. Backend lưu HMAC của mã với bí mật máy chủ và gắn challenge với email, mục đích và yêu cầu.

Access token là chuỗi opaque ngẫu nhiên tối thiểu 256 bit, có hạn 15 phút. Refresh token có hạn 7 ngày và được xoay khi dùng. Session chỉ lưu hash token. Đăng xuất online thu hồi phiên. Khi offline, Android xóa token và bộ đệm rồi ngắt SSE. Đổi hoặc khôi phục mật khẩu thu hồi các phiên còn lại. Việc dùng mã và đổi mật khẩu được ghi nguyên tử.

**Service nghiệp vụ dùng chung.** Thao tác trực tiếp và thao tác qua tác nhân sử dụng cùng service. Quyền sở hữu, tên đối tượng và dung lượng được kiểm tra tại đây. Agent không truy cập trực tiếp cơ sở dữ liệu.

**Xử lý nền và mô hình dùng chung.** API ghi việc cần xử lý vào hàng đợi PostgreSQL. Worker đọc metadata và OCR trên CPU rồi gọi dịch vụ mô hình. Chỉ dịch vụ này nạp trọng số PE-Core-L14-336, tránh việc mỗi API worker hoặc Worker giữ một bản riêng.

**Thử lại công việc nền.** Mỗi tác vụ lưu số lần chạy, thời điểm được chạy lại và thời hạn giữ việc. Worker giữ lease 120 giây và gửi heartbeat mỗi 30 giây, dùng thời gian từ PostgreSQL. Mỗi lần nhận việc có leaseToken mới. Heartbeat, complete và fail từ token cũ hoặc lease đã hết hạn đều bị từ chối.

Mỗi bước xử lý nền được chạy tối đa 3 lần tính cả lần đầu trong một đợt tự động. Sau lỗi tạm thời thứ nhất, chờ 5 giây. Sau lỗi tạm thời thứ hai, chờ 15 giây tính từ lúc ghi lỗi. Worker chỉ nhận việc đã đến hạn và chưa hết số lần chạy. Lỗi tệp hỏng, thiếu quyền hoặc `MODEL_OUT_OF_MEMORY` không được tự thử lại. Khi thiếu VRAM, dịch vụ mô hình trả `retryable=false`. Hết số lần hoặc gặp lỗi không được tự thử lại thì ghi FAILED. Chỉ yêu cầu thử lại rõ ràng sau khi xử lý nguyên nhân mới mở đợt mới. Các bước đã thành công được giữ lại và kết quả đến muộn không được ghi vào ảnh đã bị xóa.

**Xác nhận đúng phiên bản.** Thao tác ghi qua tác nhân phải có đề xuất được người dùng xác nhận. Backend kiểm tra mã và phiên bản trước khi thực hiện. Nếu nội dung thay đổi, hệ thống tăng phiên bản và yêu cầu xác nhận lại.

**Theo dõi bằng mã yêu cầu.** Trạng thái và kết quả được lưu trong PostgreSQL, độc lập với SSE. Gửi lại cùng yêu cầu không tạo album thứ hai hoặc thực hiện lại phần đã thành công. Backend cũng kiểm soát việc thực hiện trùng theo mã đề xuất và phiên bản. Khi xóa hội thoại, Backend đánh dấu đã xóa trước để chặn phản hồi đến muộn. Trạng thái thao tác đã xác nhận được lưu độc lập với hội thoại để tiếp tục tra cứu và tránh thực hiện lại.

**Tách dữ liệu nghiệp vụ và tệp ảnh.** PostgreSQL lưu thông tin ảnh, album, hội thoại, đề xuất và yêu cầu xử lý. Storage riêng tư lưu ảnh gốc, ảnh thu nhỏ và ảnh đại diện. Backend giữ chỗ dung lượng theo số byte ảnh gốc trước khi nhận tệp. Khi upload hoàn tất, Backend đối chiếu kích thước thực tế và ghi nhận dung lượng đã dùng. Khi upload thất bại, phần giữ chỗ phải được giải phóng theo trạng thái tác vụ. Backend tạo ảnh thu nhỏ và chịu trách nhiệm ghi, xóa, cấp đường dẫn sau khi kiểm tra quyền. Ảnh thu nhỏ và ảnh đại diện không tính vào hạn mức của tài khoản nhưng vẫn chiếm dung lượng Storage của dự án. Worker đọc và phân tích tệp.


**Dữ liệu tìm kiếm.** Metadata, OCR và embedding có trạng thái riêng với trạng thái lưu trữ. Lỗi phân tích không làm mất ảnh gốc. Ảnh chỉ được đưa vào tìm kiếm khi các phần xử lý đều thành công. Bộ mã hóa ảnh và văn bản dùng cùng checkpoint. Vector ảnh có 1.024 chiều và được lưu kèm tên, phiên bản mô hình.

#### 3.1.5. Phương án triển khai demo

Thiết kế chọn laptop Windows của Ngọc Phúc làm máy demo. Các cấu hình là thiết kế ban đầu, việc chạy thử và đo tài nguyên thực hiện ở Template 3.

::: {.spec-table .draft-summary}

| Thành phần | Cấu hình đã ghi nhận |
|---|---|
| Máy demo | Laptop của Ngọc Phúc, chạy Windows |
| CPU | Intel Core i5-12450HX, 8 nhân và 12 luồng |
| RAM | Khoảng 16 GB, Windows ghi nhận 15,7 GiB |
| GPU | NVIDIA GeForce RTX 2050, 4.096 MiB VRAM |
| Driver NVIDIA | 581.86 |

:::

**Các tiến trình trên laptop.**

::: {.spec-table .process-resources}

| Tiến trình | Nhiệm vụ | Cấu hình ban đầu | Tài nguyên ước tính |
|---|---|---|---|
| API FastAPI | REST, SSE, xác thực, nghiệp vụ và tạo ảnh thu nhỏ bằng Pillow. Không nạp PaddleOCR hoặc PE-Core-L14-336 | Uvicorn với một API worker tại `127.0.0.1:8000`. Băm mật khẩu và tạo ảnh thu nhỏ chạy trong thread pool có giới hạn | RAM 0,3–0,8 GiB. Không dùng VRAM |
| Worker Python | Đọc metadata bằng Pillow và chạy PaddleOCR trên CPU. Nhận việc từ PostgreSQL và gọi dịch vụ mô hình | Một tiến trình, xử lý một ảnh tại một thời điểm | RAM 1–3 GiB. Không dùng VRAM |
| Dịch vụ mô hình | Giữ bộ mã hóa ảnh và văn bản PE-Core-L14-336 sau khi khởi động | Một tiến trình tại `127.0.0.1:8002`. Một yêu cầu suy luận mỗi lần, batch size bằng 1. Trọng số FP32 và autocast FP16, tắt bộ nhớ đệm trọng số autocast | RAM 3–6 GiB, gồm dự phòng khi nạp checkpoint. VRAM 3–4 GiB |
| Ngrok agent | Chuyển tiếp lưu lượng từ điểm vào HTTPS đến API | Một tiến trình trên laptop, chỉ chuyển tiếp đến cổng 8000 | RAM 0,05–0,15 GiB. Không dùng VRAM |

:::

Các khoảng RAM trên là ngân sách ước tính cho tiến trình, thư viện và một đầu vào đang xử lý. Tổng RAM các tiến trình khoảng 4,35–9,95 GiB. Với 15,7 GiB RAM của laptop, phần còn lại khoảng 5,75–11,35 GiB dành cho Windows và công cụ phát triển.

API gọi dịch vụ mô hình khi cần mã hóa mô tả. Worker gọi cùng dịch vụ khi cần mã hóa ảnh. Trọng số được nạp một lần và không khởi tạo lại trong từng request. Các yêu cầu suy luận được xếp hàng và xử lý lần lượt. API không chạy suy luận trực tiếp trong luồng xử lý REST và SSE.

**Ước tính bộ nhớ mô hình.** Model card của PE-Core-L14-336 ghi khoảng 0,32 tỷ tham số cho bộ mã hóa ảnh và 0,31 tỷ cho bộ mã hóa văn bản. Theo tổng số làm tròn 0,63 tỷ tham số, riêng trọng số cần khoảng 1,26 GB ở FP16 hoặc 2,52 GB ở FP32. Đây là ước tính theo số tham số nhân số byte, không phải VRAM cao nhất khi chạy.

Dịch vụ giữ trọng số ở FP32 và dùng autocast FP16 cho các phép tính được hỗ trợ trên CUDA. Cấu hình `cache_enabled=False` tắt bộ nhớ đệm trọng số trong autocast để giảm phần bộ nhớ giữ các bản chuyển kiểu. Dịch vụ chạy trong chế độ suy luận không tính gradient với batch size bằng 1. Autocast không tự chuyển toàn bộ trọng số đang lưu sang FP16, nên ước tính trọng số cho phương án này là khoảng 2,52 GB, tương đương 2,35 GiB. Con số 1,26 GB phía trên chỉ dùng để so sánh với trường hợp chuyển trọng số sang FP16.

Ngân sách VRAM 3–4 GiB gồm khoảng 2,35 GiB trọng số FP32 và khoảng 0,65–1,65 GiB dành cho CUDA context, activation, bộ đệm và các phép chuyển kiểu tạm thời. Đây là ước tính thiết kế khi batch size bằng 1 và chỉ có một yêu cầu suy luận. Dịch vụ không nạp thêm bản mô hình khác và trả lỗi `MODEL_OUT_OF_MEMORY` nếu cấp phát vượt bộ nhớ khả dụng.

**Kết nối từ điện thoại.** Hệ thống dùng ngrok Free với development domain do tài khoản cấp. Android → địa chỉ HTTPS của ngrok → ngrok agent trên laptop → API tại `http://127.0.0.1:8000`. Điện thoại có thể dùng Wi-Fi hoặc 4G để truy cập địa chỉ công khai. Không dùng `localhost` hoặc `127.0.0.1` làm địa chỉ Backend trong ứng dụng Android vì chúng trỏ về chính điện thoại.

Ngrok cung cấp điểm kết thúc HTTPS. Đoạn từ ngrok agent đến API trên cùng laptop sử dụng HTTP qua loopback. Không chuyển tiếp cổng 8002 ra Internet. Backend vẫn kiểm tra phiên và quyền sở hữu dữ liệu. Laptop phải duy trì kết nối Internet và không chuyển sang chế độ ngủ trong phiên demo.

Ngrok Free có hạn mức 1 GB data transfer out và 20.000 HTTP request mỗi tháng. Android dùng development domain được cấp và chỉ đổi cấu hình khi endpoint thực tế đổi. Client nhận phản hồi đúng JSON hoặc SSE. Nếu gặp trang cảnh báo của ngrok thì gửi header `ngrok-skip-browser-warning`.

**Luồng tệp ảnh.** Trước khi nhận tệp, Backend kiểm tra quyền và giữ chỗ dung lượng theo số byte ảnh gốc. Android gửi tệp theo luồng qua HTTPS ngrok đến API. Backend kiểm tra kích thước thực tế, ghi ảnh gốc và tạo ảnh thu nhỏ trong Storage, không giữ toàn bộ lô ảnh trong RAM. Khi xem hoặc tải ảnh, Android xin URL có thời hạn từ Backend rồi tải trực tiếp qua HTTPS từ Storage. Byte ảnh tải xuống không đi qua ngrok nhưng vẫn được tính vào hạn mức egress hoặc cached egress của Supabase, tùy cách phục vụ tệp. Tệp trong bucket vẫn ở chế độ riêng tư.

**Không chặn luồng API.** Lời gọi OpenAI, dịch vụ mô hình, PostgreSQL, Storage và dịch vụ gửi email phải dùng client bất đồng bộ hoặc được chuyển sang thread pool có giới hạn. Quy tắc này cũng áp dụng khi lấy khóa công khai của Google. Băm mật khẩu, xác minh chữ ký và tạo ảnh thu nhỏ phải được xử lý ngoài event loop khi thư viện thực hiện đồng bộ. Không gọi hàm đồng bộ gây chặn trực tiếp trong event loop của endpoint bất đồng bộ. Các phép tính OCR và mã hóa ảnh nằm trong tiến trình riêng. SSE phải tiếp tục gửi tiến độ khi các lời gọi bên ngoài đang chờ.

API trả SSE với kiểu nội dung `text/event-stream` và gửi sự kiện ngay khi có cập nhật. Khi chưa có sự kiện nghiệp vụ, API gửi heartbeat mỗi 20 giây. Khi kết nối bị ngắt, Android kết nối lại và tra cứu trạng thái bằng mã yêu cầu qua REST. Không tạo yêu cầu thay đổi dữ liệu mới chỉ vì kết nối SSE bị mất.

**Các dịch vụ cloud.** Google Identity cung cấp Google ID token và khóa công khai để Backend xác minh. Resend gửi mã xác minh và mã khôi phục qua HTTPS API theo yêu cầu của Backend. Backend gọi `POST https://api.resend.com/emails`, giữ khóa trong `RESEND_API_KEY` và địa chỉ gửi trong `EMAIL_FROM`. Gói Free có 3.000 email mỗi tháng, tối đa 100 email mỗi ngày. Tên miền của địa chỉ gửi phải được xác minh để gửi đến các tài khoản người dùng. Địa chỉ thử nghiệm trên resend.dev chỉ gửi đến email của chủ tài khoản Resend. PostgreSQL do Supabase quản lý lưu thông tin đăng nhập, mã xác minh, phiên, tài khoản ứng dụng, ảnh, album, hội thoại, đề xuất, yêu cầu xử lý và hàng đợi. pgvector lưu vector và hỗ trợ tìm theo độ tương đồng. PostGIS phục vụ đối chiếu GPS với ranh giới tỉnh thành. Phần này cần bộ dữ liệu ranh giới và danh mục địa phương cùng phiên bản, không tự suy địa điểm từ cảnh vật. Storage riêng tư lưu ảnh gốc, ảnh thu nhỏ và ảnh đại diện. Backend ghi, xóa và cấp URL sau khi kiểm tra quyền. Trong mã xử lý ảnh, Worker chỉ thực hiện thao tác đọc tệp. Đây là phân công trách nhiệm, chưa phải giới hạn quyền được Storage bảo đảm. Nếu Worker được cấp service key thì khóa này vẫn có thể thực hiện thao tác ghi và xóa do bỏ qua RLS.

API và Worker kết nối PostgreSQL qua shared pooler ở session mode để hỗ trợ mạng IPv4. Connection string được lấy từ cấu hình dự án. Kết nối dùng `sslmode=verify-full` và chứng chỉ gốc phù hợp để xác minh chứng chỉ cùng tên máy chủ.

Supabase Free được chọn cho bản thiết kế với hạn mức database 500 MB, Storage 1 GB, egress 5 GB và cached egress 5 GB. Giới hạn upload của dịch vụ là 50 MB mỗi tệp. Đây là hạn mức dùng chung cho dự án. Giới hạn dung lượng từng tài khoản và kích thước ảnh được đọc từ StoragePlan và cấu hình trong khả năng của dự án. Cần chừa dung lượng cho dữ liệu, chỉ mục, ảnh thu nhỏ và ảnh đại diện.

**Ghi chú vận hành.** Khi triển khai ở Template 3, điền region và các địa chỉ thực tế theo cấu hình dự án. Kiểm tra hạn mức ngrok, Supabase và Resend còn lại. Dự án Supabase Free ít hoạt động có thể bị tạm dừng, nên cần xác nhận trạng thái trước phiên demo.

**LLM và dịch mô tả.** Hệ thống sử dụng OpenAI Responses API với `gpt-6-luna` cho cả hai tác vụ. Mức `reasoning.effort` khởi đầu là `none` cho hội thoại và dịch mô tả. Tên model và mức reasoning được đặt trong cấu hình máy chủ.

Tài khoản API cần có quyền dùng model đã chọn và hạn mức thanh toán phù hợp. LLM chạy tại nhà cung cấp và không sử dụng GPU của laptop.

Với hội thoại, LLM trả thông tin có cấu trúc về ý định, điều kiện thay đổi, đối tượng và thông tin còn thiếu. Backend kiểm tra kết quả rồi mới cập nhật trạng thái hoặc gọi service. LLM không tự thực hiện thay đổi dữ liệu.

Với tìm kiếm, chỉ mô tả nội dung được dịch sang tiếng Anh. Từ khóa OCR, tên địa phương và bộ lọc được giữ nguyên. Backend kiểm tra giới hạn 32 token sau dịch bằng tokenizer của bộ mã hóa văn bản. Nếu quá dài, yêu cầu người dùng rút gọn và không tự cắt bỏ nội dung.

#### 3.1.6. Cấu hình và thông tin bí mật

Các tiến trình máy chủ đọc cấu hình từ biến môi trường. Khi demo trên Windows, có thể nạp biến từ `.env` trên laptop. Tệp thật phải được loại khỏi Git bằng `.gitignore`. Kho mã chỉ lưu `.env.example` với giá trị mẫu.

::: {.spec-table .draft-summary}

| Cấu hình | Nơi sử dụng | Cách lưu |
|---|---|---|
| `OPENAI_API_KEY` | LLM Gateway trong Backend | Biến môi trường trên laptop |
| Giao diện OpenAI API | LLM Gateway trong Backend | Dùng Responses API |
| `LLM_MODEL`, `TRANSLATION_MODEL` | Hội thoại và dịch mô tả | Giá trị là `gpt-6-luna` |
| Mức reasoning cho hội thoại và dịch | LLM Gateway trong Backend | Giá trị khởi đầu là `none` cho cả hai tác vụ |
| `MODEL_SERVICE_URL` | API và Worker | `http://127.0.0.1:8002` |
| `MODEL_CHECKPOINT` | Dịch vụ mô hình | Dùng PE-Core-L14-336 cho cả ảnh và văn bản. Lưu tên và phiên bản checkpoint cùng vector |
| Độ chính xác và chế độ suy luận | Dịch vụ mô hình | Trọng số FP32, autocast FP16 trên CUDA với `cache_enabled=False`, không tính gradient và batch size bằng 1 |
| `SUPABASE_URL` | Backend và Worker khi gọi Storage | URL công khai của dự án, lưu trong cấu hình của từng tiến trình |
| Google OAuth client ID được chấp nhận | Android và Backend | Client ID là thông tin công khai. Backend dùng giá trị đã cấu hình để kiểm tra audience của Google ID token |
| Cấu hình xác minh Google ID token | Backend | Dùng thư viện xác minh chữ ký, issuer, audience và hạn dùng. Khóa công khai được lấy và lưu đệm theo cơ chế của thư viện |
| `RESEND_API_KEY` | Backend | Khóa API Resend lưu trong biến môi trường máy chủ, dùng khi gọi HTTPS API |
| `EMAIL_FROM` | Backend | Địa chỉ gửi thuộc tên miền đã xác minh trên Resend |
| `EMAIL_CODE_SECRET` | Backend | Bí mật máy chủ dùng tạo HMAC của mã email, lưu trong biến môi trường |
| Phiên ứng dụng | Backend | Access token opaque tối thiểu 256 bit có hạn 15 phút. Refresh token có hạn 7 ngày và xoay khi dùng. Session chỉ lưu hash token. Tham chiếu §3.2.12 |
| Mã email và giới hạn gửi | Backend | Mã 6 chữ số, hạn 5 phút, tối đa 5 lần nhập sai mỗi challenge. Gửi lại cách ít nhất 60 giây và vô hiệu mã trước. Tham chiếu §3.2.12 |
| Băm mật khẩu | Backend | Argon2id với `m = 19456 KiB`, `t = 2`, `p = 1`. Salt do thư viện tạo. Tham chiếu §3.2.12 |
| Thông tin kết nối PostgreSQL | API và Worker | Biến môi trường trên laptop. Chọn session pooler nếu mạng chỉ có IPv4 |
| Cấu hình TLS của PostgreSQL | API và Worker | Dùng `sslmode=verify-full` và đường dẫn chứng chỉ gốc phù hợp |
| Khóa bí mật của Storage | Tiến trình máy chủ cần truy cập Storage | Biến môi trường, không đưa vào Android. Nếu cấp service key cho Worker thì chưa có giới hạn chỉ đọc ở mức quyền truy cập |
| Thông tin xác thực ngrok | Ngrok agent | Cấu hình cục bộ của ngrok |
| Địa chỉ HTTPS của Backend | Android | Cấu hình ứng dụng, cập nhật khi địa chỉ thay đổi |

:::

Các biến `LLM_REASONING_EFFORT` và `TRANSLATION_REASONING_EFFORT` lần lượt cấu hình mức reasoning cho hội thoại và dịch mô tả.

Không đưa khóa bí mật của dịch vụ, mật khẩu cơ sở dữ liệu hoặc khóa OpenAI vào Android, Git hay log. Địa chỉ Backend và Google OAuth client ID không được coi là thông tin bí mật. Không ghi mật khẩu, mã xác minh, mã phiên hoặc Google ID token vào log. LLM Gateway chỉ gửi văn bản cần thiết, không gửi ảnh gốc, thông tin xác thực hoặc toàn bộ thư viện.

**Nguồn đối chiếu cấu hình**

- [Thông tin model gpt-6-luna](https://developers.openai.com/api/docs/models/gpt-6-luna)
- [Vòng đời model OpenAI](https://developers.openai.com/api/docs/deprecations)
- [Model card PE-Core-L14-336](https://huggingface.co/facebook/PE-Core-L14-336)
- [Autocast và độ chính xác hỗn hợp trong PyTorch](https://docs.pytorch.org/docs/stable/amp.html)
- [Giới hạn ngrok Free](https://ngrok.com/docs/pricing-limits/free-plan-limits)
- [Gói dịch vụ và hạn mức Supabase](https://supabase.com/pricing)
- [Kết nối PostgreSQL của Supabase](https://supabase.com/docs/guides/database/connecting-to-postgres)
- [Kiểm soát quyền truy cập Storage](https://supabase.com/docs/guides/storage/security/access-control)
- [Xác minh Google ID token tại Backend](https://developers.google.com/identity/sign-in/android/backend-auth)
- [Jetpack Compose và Kotlin](https://developer.android.com/develop/ui/compose/setup)
- [Retrofit](https://github.com/lysine-dev/retrofit)
- [OkHttp SSE](https://github.com/lysine-dev/okhttp/tree/main/okhttp-sse)
- [Resend Free](https://resend.com/pricing)
- [Resend Send Email API](https://resend.com/docs/api-reference/emails/send-email)
- [Điều kiện tên miền gửi của Resend](https://resend.com/docs/knowledge-base/403-error-resend-dev-domain)

### 3.2. Sơ đồ lớp

<!--
Mục 3.2–3.3 là đề xuất thiết kế hoàn chỉnh để leader Đông Quân duyệt nội dung. Agent tự chuẩn bị phương án, lý do và tác động liên phần; không yêu cầu các thành viên biểu quyết để hoàn tất đề xuất.
Các ngưỡng tìm kiếm, số ảnh, hạn đề xuất và giới hạn ngữ cảnh là cấu hình ban đầu,
cần kiểm chứng khi kiểm thử. Hành vi nghiệp vụ giữ theo Template1, đặc biệt U018-6a.
Nguồn sơ đồ: tools/diagrams_template2.py và tools/diagrams_template2_completion.py.
Sửa nội dung sơ đồ cùng đặc tả, dựng SVG/PNG rồi dựng lại HTML/PDF.
-->

Các lớp được chia theo nhóm chức năng của Template1. Hình 3.3 trình bày các lớp chính theo nhóm và phụ thuộc giữa các nhóm. Các hình 3.4 đến 3.6 trình bày chi tiết thuộc tính, phương thức của ba nhóm lớp trọng tâm: tìm kiếm ảnh, tác nhân và hội thoại, album và xác nhận thao tác.

Thiết kế dựa trên ba nguyên tắc:

- **Lớp dịch vụ dùng chung.** Thao tác trực tiếp trên giao diện và thao tác qua tác nhân cùng gọi SearchService, AlbumService. Quy tắc về quyền truy cập, tên album và tình trạng ảnh vì vậy chỉ cài đặt ở một nơi, và tác nhân không thể làm điều mà người dùng không làm được trên giao diện.
- **Mô hình ngôn ngữ chỉ hiểu yêu cầu, không quyết định dữ liệu.** IntentParser chỉ trả về phần người dùng vừa nêu. Việc gộp vào trạng thái hội thoại, kiểm tra điều kiện và gọi chức năng do mã nguồn thực hiện. Nhờ vậy, yêu cầu nối tiếp chỉ thay đổi đúng điều kiện được nêu, hành vi này kiểm thử được bằng các ca cố định và không phụ thuộc vào việc mô hình có nhắc lại đủ điều kiện cũ hay không.
- **Mỗi yêu cầu có mã yêu cầu, mỗi thay đổi qua tác nhân đi qua một đề xuất có phiên bản.** Mã yêu cầu do ứng dụng tạo và giữ nguyên khi gửi lại, nên mất kết nối rồi gửi lại không làm tìm kiếm chạy hai lần hay tạo album thứ hai. Phiên bản đề xuất bảo đảm người dùng chỉ xác nhận đúng nội dung đang nhìn thấy.

#### 3.2.1. Tổng quan các nhóm lớp

![Hình 3.3. Tổng quan sơ đồ lớp](images/diagrams/03-so-do-lop-tong-quan.png){width=16cm}

Mỗi khung là một nhóm lớp theo chức năng. Lớp tiếp nhận yêu cầu (SearchController, AgentController) nằm ngay trong nhóm chức năng của nó. Nhóm Tác nhân phụ thuộc nhóm Tìm kiếm và Thư viện vì tác nhân chỉ gọi lớp dịch vụ của hai nhóm này, không truy cập dữ liệu trực tiếp. Nhóm Dùng chung cung cấp giới hạn gửi, chống thực hiện lặp, URL ảnh, LlmGateway và ModelServiceClient. Các ViewModel và AndroidSessionManager nằm ở ứng dụng khách; các lớp nghiệp vụ còn lại nằm tại Backend hoặc Worker theo §3.1. Client gọi dịch vụ mô hình là lớp phía máy chủ, không phải ứng dụng Android.

::: {.spec-table .class-list}

| Lớp | Nhóm | Trách nhiệm | Use Case liên quan |
|---|---|---|---|
| User | Tài khoản | Chủ sở hữu ảnh, album, lịch sử tìm kiếm và hội thoại. Là căn cứ giới hạn mọi truy cập dữ liệu. | U001–U005 |
| AuthService, AuthGateway, UserService | Tài khoản | Đăng ký, xác thực, liên kết danh tính, quản lý phiên và cập nhật hồ sơ qua giao diện dịch vụ xác thực. | U001–U005 |
| Photo | Thư viện | Ảnh, metadata và trạng thái xử lý riêng cho metadata, embedding, OCR. | U006–U010, U016 |
| PhotoService, UploadService, ImageJob, ImageProcessingWorker, ImageEncoder, StorageQuotaService | Thư viện | Quản lý ảnh, tải từng tệp, xử lý nền và cập nhật dung lượng không lặp. ImageEncoder gửi ảnh đến dịch vụ mô hình dùng chung. | U006–U010, U015 |
| Album, AlbumPhoto | Thư viện | Album và quan hệ ảnh–album không lặp. Xóa album hoặc gỡ ảnh không xóa ảnh gốc. | U011–U014 |
| AlbumService | Thư viện | Tạo, đổi tên album, thêm hoặc gỡ ảnh. Dùng chung cho thao tác trực tiếp và tác nhân. | U011–U014, U018, U021–U023 |
| SearchController | Tìm kiếm | Nhận yêu cầu tìm trực tiếp, xác thực, kiểm tra giới hạn gửi và mã yêu cầu. | U016 |
| SearchCriteria | Tìm kiếm | Điều kiện tìm: mô tả, từ khóa chữ, loại thời gian, khoảng ngày, tỉnh/thành. | U016–U018 |
| SearchService | Tìm kiếm | Điều phối các luồng tìm, tổng hợp kết quả trong thư viện của tài khoản. | U016–U018 |
| SearchMatcher và các lớp con | Tìm kiếm | Chấm điểm ảnh theo nội dung (VectorMatcher), chữ (OcrMatcher) và lọc metadata (MetadataFilter). | U016 |
| SearchRecord, SearchHistoryService | Tìm kiếm | Lưu và quản lý tối đa 10 lượt tìm trực tiếp gần nhất. | U016 |
| Conversation, Message, ConversationService | Tác nhân | Hội thoại theo conversation_id, tin nhắn và danh sách ảnh của phản hồi mới nhất; xem, tiếp tục và xóa lịch sử hội thoại. | U017–U024 |
| AgentController | Tác nhân | Nhận tin nhắn và yêu cầu quản lý hội thoại, xác thực, kiểm tra giới hạn gửi và mã yêu cầu. | U017–U024 |
| ConversationState | Tác nhân | Tác vụ đang làm, điều kiện hiện tại, đối tượng đang chọn, thông tin còn thiếu. | U017–U019 |
| AgentService | Tác nhân | Điều phối một lượt hội thoại: hiểu yêu cầu, hỏi lại, gọi chức năng, lưu kết quả. | U017–U024 |
| IntentParser | Tác nhân | Chuyển câu tiếng Việt thành ý định có cấu trúc; không truy cập dữ liệu. | U017–U024 |
| ToolGateway | Tác nhân | Danh sách chức năng tác nhân được phép gọi, luôn kèm tài khoản hiện tại. | U017–U024 |
| ActionProposal và các lớp con | Tác nhân | Đề xuất thay đổi dữ liệu đang chờ xác nhận, có phiên bản. | U018, U021–U024 |
| ProposalService | Tác nhân | Tạo, sửa, hủy, xác nhận và thực thi đề xuất. | U018, U021–U024 |
| RequestRecord | Dùng chung | Trạng thái của từng mã yêu cầu; chống thực hiện lặp và ghi lại phần không thực hiện được. | U016–U019 |
| RateLimiter, IdempotencyGuard, PhotoUrlSigner | Dùng chung | Giới hạn gửi, xử lý gửi trùng, cấp URL ảnh có thời hạn sau khi kiểm tra quyền. | U016–U019 |
| LlmGateway, ModelServiceClient | Dùng chung | Gateway dùng chung cho hội thoại/dịch mô tả; client gọi dịch vụ mã hóa dùng chung cho ảnh/văn bản. Chạy phía máy chủ, không nạp trọng số trong API hoặc Worker. | U006, U016–U024 |

:::

#### 3.2.2. Sơ đồ lớp nhóm tìm kiếm ảnh

![Hình 3.4. Sơ đồ lớp nhóm tìm kiếm ảnh](images/diagrams/03-so-do-lop-tim-kiem.png){width=16cm}

SearchService giữ các lớp hỗ trợ dưới dạng thuộc tính và điều phối chúng theo thứ tự ở mục 3.2.5. QueryTranslator gọi LlmGateway để dịch; TextEncoder dùng ModelServiceClient để đếm token và mã hóa văn bản tại dịch vụ mô hình (§3.2.13). Mỗi luồng tìm là một lớp con của SearchMatcher, nên có thể thêm hoặc tắt một luồng mà không sửa SearchService. SearchRecord chứa riêng một bản SearchCriteria (quan hệ hợp thành) để lịch sử vẫn đúng khi điều kiện hiện tại thay đổi, và chỉ được tạo cho lượt tìm trực tiếp.

#### 3.2.3. Sơ đồ lớp nhóm tác nhân và hội thoại

![Hình 3.5. Sơ đồ lớp nhóm tác nhân và hội thoại](images/diagrams/03-so-do-lop-hoi-thoai.png){width=16cm}

AgentService không truy cập cơ sở dữ liệu hay kho ảnh: việc đọc thông tin đi qua ToolGateway, việc thay đổi dữ liệu đi qua ProposalService. IntentParser là giao diện; LlmIntentParser hiện thực giao diện bằng cách gọi LlmGateway và kiểm tra ý định trả về, nên có thể thay nhà cung cấp mà không đổi AgentService. ToolGateway giới hạn công cụ nghiệp vụ, còn LlmGateway chỉ giao tiếp với nhà cung cấp LLM; hai lớp có trách nhiệm riêng. Conversation hợp thành các Message và đúng một ConversationState; khi xóa hội thoại, tin nhắn và trạng thái bị xóa theo, còn ảnh và album không bị ảnh hưởng.

#### 3.2.4. Sơ đồ lớp nhóm album và xác nhận thao tác

![Hình 3.6. Sơ đồ lớp nhóm album và xác nhận thao tác](images/diagrams/03-so-do-lop-album-xac-nhan.png){width=16cm}

Mỗi loại thao tác thay đổi dữ liệu qua tác nhân là một lớp con của ActionProposal; hình này chỉ vẽ chi tiết CreateAlbumProposal cho U018. Album và Photo có quan hệ nhiều–nhiều được lưu qua lớp kết hợp AlbumPhoto, nên một ảnh thuộc nhiều album mà không nhân bản tệp. ProposalService và AlbumService cùng dùng IdempotencyGuard để đọc, ghi RequestRecord theo mã yêu cầu, nhờ đó một xác nhận gửi lại không tạo album thứ hai.

#### 3.2.5. Phối hợp khi tìm ảnh

Các hình 3.7 đến 3.9 dùng đúng tên lớp và phương thức của sơ đồ lớp. Số trong vòng tròn trên mỗi hình ứng với số bước trong danh sách đi kèm; khung break chỉ trường hợp dừng sớm, khung opt, alt, loop chỉ phần chạy có điều kiện, rẽ nhánh hoặc lặp.

![Hình 3.7. Sơ đồ tuần tự tìm ảnh](images/diagrams/03-tuan-tu-tim-anh.png){width=16cm}

1. SearchController xác thực tài khoản rồi gọi IdempotencyGuard theo (ownerId, requestId, đầu vào). Mã cũ có cùng đầu vào trả trạng thái/kết quả đã lưu, không tính là lượt tìm mới; cùng mã nhưng đầu vào khác bị từ chối. Chỉ lượt mới mới qua RateLimiter.acquire(): tối đa 10 yêu cầu mới/phút/tài khoản và một yêu cầu đang chạy, dùng chung cho tìm trực tiếp và lượt hội thoại với tác nhân (§3.2.6 bước 1). Chỗ đang chạy được trả bằng release() ở mọi nhánh kết thúc.
2. SearchCriteria kiểm tra có ít nhất một điều kiện và khoảng ngày hợp lệ.
3. SearchService chọn các luồng cần chạy. Chỉ khi có mô tả nội dung mới dịch qua QueryTranslator → LlmGateway, rồi dùng TextEncoder → ModelServiceClient để đếm token bằng tokenizer của bộ mã hóa và tạo vector. Quá 32 token thì báo yêu cầu rút gọn, không tự cắt nội dung. Từ khóa chữ trong ảnh, địa phương và bộ lọc được giữ nguyên, không gửi sang luồng dịch.
4. MetadataFilter giới hạn tập ảnh theo thời gian và địa điểm. VectorMatcher và OcrMatcher chấm điểm trong tập đó, chỉ trên ảnh của tài khoản đã hoàn tất cả metadata, OCR và embedding. Ảnh đang xóa bị loại; metadata thiếu không được thay bằng giá trị đoán.
5. ResultRanker gộp các danh sách, giữ tối đa 100 ảnh và tạo SearchResult với trạng thái hoàn tất, chưa đầy đủ, không có ảnh hoặc lỗi.
6. Với tìm trực tiếp, SearchHistoryService lưu SearchRecord. Với tìm qua tác nhân, danh sách ảnh chỉ được lưu vào hội thoại (mục 3.2.6) và không tạo thêm lịch sử tìm trực tiếp, đúng bước 6 của U016.
7. PhotoUrlSigner cấp URL có thời hạn cho ảnh thu nhỏ theo từng trang 30 ảnh. IdempotencyGuard ghi kết quả vào RequestRecord.

Điểm của luồng nội dung (độ tương đồng cosine) và luồng chữ (độ khớp văn bản) có thang đo khác nhau, nên cộng trực tiếp sẽ làm một luồng lấn át luồng kia. Vì vậy ResultRanker gộp theo thứ hạng bằng phương pháp Reciprocal Rank Fusion: trong mỗi danh sách, ảnh nhận điểm 1/(60 + thứ hạng), sau đó cộng điểm từ các danh sách. Ảnh xuất hiện ở cả hai danh sách tự nhiên có điểm cao hơn, đáp ứng yêu cầu ưu tiên ảnh khớp nhiều tiêu chí của Template1 mà không cần chuẩn hóa điểm. Bộ lọc thời gian, địa điểm là điều kiện bắt buộc nên không tham gia chấm điểm. Khi chỉ dùng bộ lọc, ảnh được xếp từ mới đến cũ theo loại thời gian đã chọn.

Luồng nội dung chỉ giữ ảnh có độ tương đồng từ 0,20 trở lên. Đây là giá trị khởi đầu, sẽ được hiệu chỉnh bằng bộ ảnh và câu truy vấn kiểm thử, nên được lưu dưới dạng cấu hình. Mỗi lượt trả tối đa 100 ảnh vì với thư viện cá nhân, người dùng hiếm khi cần xem nhiều hơn trong một lần tìm. Giới hạn này giữ thời gian xếp hạng và kích thước lịch sử nhỏ, đồng thời là số ảnh tối đa của một đề xuất album (mục 3.2.7).

#### 3.2.6. Phối hợp khi xử lý hội thoại và hỏi lại

![Hình 3.8. Sơ đồ tuần tự xử lý hội thoại và hỏi lại](images/diagrams/03-tuan-tu-hoi-thoai.png){width=16cm}

1. AgentController xác thực tài khoản, kiểm tra mã yêu cầu và cùng đầu vào trước khi tính giới hạn gửi cho lượt mới, rồi gọi AgentService. Theo U017 kịch bản 2a, mỗi lượt hội thoại mới (handleMessage hoặc submitConditions) là một yêu cầu mới trong cùng hạn mức với U016: RateLimiter.acquire() tính một lượt trong cửa sổ 10 yêu cầu/phút và giữ chỗ "một yêu cầu đang chạy" đến khi lượt kết thúc. Lời gọi tìm nội bộ qua ToolGateway chạy dưới chỗ đã giữ đó, không tính thêm lượt và không ghi lịch sử tìm trực tiếp. Gửi lại cùng mã yêu cầu chỉ tra kết quả, không tính lượt.
2. AgentService nạp Conversation và kiểm tra quyền sở hữu. Không tải được trạng thái thì báo lỗi và giữ câu mới, không xử lý như hội thoại mới.
3. ContextBuilder ghép trạng thái, câu mới và các lượt gần nhất trong giới hạn token.
4. LlmIntentParser hiện thực IntentParser, gửi ngữ cảnh qua LlmGateway và kiểm tra cấu trúc ParsedIntent gồm loại tác vụ và phần điều kiện người dùng vừa nêu. Lỗi dịch vụ hoặc kết quả sai cấu trúc phải được báo, không coi là ý định hợp lệ. AgentService ánh xạ tham chiếu vào đối tượng trong cùng hội thoại theo quy tắc bên dưới.
5. ConversationState gộp phần thay đổi vào trạng thái, giữ nguyên các điều kiện còn lại. Nếu loại tác vụ thay đổi, tác vụ đang chờ và đề xuất đang chờ bị hủy.
6. Nếu còn thiếu thông tin hoặc tham chiếu chưa rõ, tác nhân trả câu hỏi lại và lưu các điều kiện đã xác định. Câu trả lời ở lượt sau quay lại bước 3 và chỉ bổ sung phần thiếu. Sau hai lần hỏi lại mà vẫn thiếu, AgentService trả thẻ bổ sung điều kiện gồm các điều kiện đã hiểu và trường còn thiếu; thẻ hiển thị ngay trong màn hội thoại (§5.2.20). Android gửi phần người dùng điền qua AgentService.submitConditions() với mã yêu cầu mới. Backend gộp vào ConversationState, đặt lại số lần hỏi lại rồi tiếp tục bước 7. Kết quả lưu vào cùng hội thoại, không tạo lượt trong lịch sử tìm kiếm trực tiếp.
7. Nếu yêu cầu ngoài phạm vi, thông báo giới hạn. Nếu đủ thông tin cho tác vụ chỉ đọc, gọi chức năng qua ToolGateway, ví dụ tìm ảnh theo mục 3.2.5. Tác vụ thay đổi dữ liệu được xử lý theo mục 3.2.7.
8. Conversation lưu nguyên tử cặp tin nhắn, phản hồi, trạng thái và danh sách ảnh mới nhất theo mã yêu cầu, không tạo bản ghi trùng. Các lượt trong cùng hội thoại được tuần tự hóa bằng khóa/phiên bản; một câu hỏi lại không ghi đè trạng thái của lượt mới. Nếu lưu thất bại, giữ kết quả trong RequestRecord để chỉ thử lưu lại, không gọi lại mô hình hoặc thực thi nghiệp vụ. Cuộc đã đánh dấu xóa không nhận phản hồi đến muộn.

Tham chiếu được hiểu theo thứ tự ưu tiên: trước hết là ảnh hoặc album người dùng đang chọn trên giao diện, sau đó đến danh sách ảnh đang được bàn tới. Khi có đề xuất đang chờ, danh sách này là danh sách ảnh của đề xuất. Nếu không có đề xuất, đó là kết quả tìm gần nhất trong hội thoại. Ví dụ, “bỏ ảnh thứ 3” là bỏ phần tử thứ ba của danh sách đó, còn “album đó” là album đang được nhắc tới trong trạng thái.

Danh sách ảnh đang được bàn tới được lưu riêng trong ConversationState (focusPhotoIds), không dùng chung với danh sách ảnh hiển thị của phản hồi mới nhất. Lý do: một câu hỏi lại hay một câu trả lời không kèm ảnh làm danh sách hiển thị trở thành rỗng (đúng U019 kịch bản 3b), nhưng người dùng vẫn đang nói về các ảnh vừa xem. Danh sách này chỉ thay đổi khi có kết quả tìm mới, khi đề xuất thay đổi, hoặc khi người dùng chuyển sang tác vụ khác. Tác nhân không lấy đối tượng từ hội thoại khác. Nếu không xác định được đối tượng, tác nhân hỏi lại kèm các lựa chọn.

Giới hạn hai lần hỏi lại tránh vòng hỏi đáp kéo dài khi mô hình không hiểu cách diễn đạt của người dùng; lúc đó chọn điều kiện trên giao diện nhanh và chắc chắn hơn. Khi người dùng chuyển sang yêu cầu khác trong lúc đang được hỏi lại, tác vụ cũ bị hủy thay vì giữ lại. Nhờ vậy trạng thái hội thoại chỉ phản ánh một việc đang làm, và đề xuất cũ không bị xác nhận nhầm.

ContextBuilder giới hạn ngữ cảnh ở 4.000 token, gồm trạng thái, câu mới và tối đa 10 tin nhắn gần nhất. Trạng thái đã chứa đủ điều kiện và đối tượng đang chọn, nên các lượt trước chỉ cần để hiểu cách diễn đạt gần đây. Giới hạn này giảm chi phí và độ trễ của mỗi lần gọi mô hình. LlmGateway đọc model và mức reasoning từ cấu hình theo phương án §3.1; AgentService chỉ phụ thuộc giao diện IntentParser.

#### 3.2.7. Phối hợp khi tạo album sau xác nhận

![Hình 3.9. Sơ đồ tuần tự tạo album sau xác nhận](images/diagrams/03-tuan-tu-tao-album.png){width=16cm}

1. Hội thoại được xử lý như §3.2.6 và tìm ảnh theo §3.2.5. Không có ảnh thì chưa lập đề xuất. Kết quả tìm lỗi hoặc chưa đầy đủ phải nêu phạm vi và chỉ tiếp tục nếu người dùng đồng ý.
2. ProposalService lập CreateAlbumProposal, giữ tên, danh sách ảnh có thứ tự và phiên bản 1. Đề xuất đang chờ trước đó hết hiệu lực. Sửa cùng đề xuất giữ mã và tăng phiên bản; tin nhắn cũ giữ bản nội dung đã trình.
3. Người dùng sửa tên, thêm/bỏ ảnh hoặc hủy. Ảnh thêm được chọn từ thư viện U013 hoặc tìm thêm trong cùng hội thoại. Mỗi lần sửa phải kiểm tra chủ sở hữu và expectedVersion, rồi tăng phiên bản và đặt lại hạn. Mỗi phiên bản đã lưu luôn có 1–100 ảnh nên luôn xác nhận được. Thay đổi làm danh sách rỗng không tạo phiên bản mới: ProposalService trả EMPTY_SELECTION, giữ phiên bản hiện tại và để người dùng chọn thêm ảnh hoặc chuyển sang đề xuất tạo album rỗng U021 (U018 kịch bản 4b). Không tự tạo album rỗng theo xác nhận cũ.
4. Ứng dụng gửi proposalId, version và requestId. ProposalService kiểm tra chủ sở hữu, cùng đầu vào và bản thực hiện đã có trước khi kiểm tra trạng thái chờ. Vì vậy gửi lại sau mất mạng vẫn đọc được kết quả của đề xuất đã thực hiện. Một (ownerId, proposalId, version) chỉ có một yêu cầu thực hiện chính thức, kể cả khi thiết bị gửi hai requestId khác nhau.
5. Với xác nhận mới, kiểm tra đề xuất đang chờ, đúng phiên bản, còn hạn; khóa bản đề xuất để việc sửa/hủy đồng thời không thay nội dung đã xác nhận. Kiểm tra lại tên, quyền và ảnh. Nếu phải đổi tên/phạm vi, lưu phiên bản mới và yêu cầu người dùng duyệt lại, chưa tạo album.
6. AlbumService ghi album đúng một lần cùng resultRef trong RequestRecord. Sau đó thêm từng ảnh đã duyệt; mỗi liên kết và kết quả mục được ghi nguyên tử, cặp (albumId, photoId) không lặp. Các mục thành công được giữ lại khi một mục khác lỗi. Nếu còn mục chưa xong, trạng thái là PARTIAL và kết quả chỉ rõ ảnh đã thêm, ảnh lỗi có thể thử lại và ảnh không còn khả dụng. Tạo album thất bại trước khi có resultRef thì không báo album đã tạo.
7. Mất mạng thì tra trạng thái bằng (ownerId, requestId), không gửi một thao tác tạo album mới. Người dùng chọn thử lại phần chưa xong thì gọi retryIncomplete() với yêu cầu gốc; khóa yêu cầu, dùng albumId đã lưu và chỉ xử lý các mục còn lỗi có canRetry=true. Không thêm lại ảnh đã thành công. Ảnh đã xóa/mất quyền được báo không khả dụng; thay danh sách hoặc tên phải trình lại để xác nhận, không âm thầm thay nội dung đã duyệt.
8. Lưu kết quả vào hội thoại theo mã yêu cầu và trả số ảnh đã thêm cùng đường mở album. Lỗi lưu hội thoại không làm thực thi lại nghiệp vụ. Khi mở lại cuộc, cấp URL mới cho ảnh còn khả dụng; chỉ đọc lịch sử, không chạy lại tác vụ.

Đề xuất hết hiệu lực khi người dùng hủy, đổi tác vụ, có đề xuất mới hoặc quá thời hạn cấu hình. Giá trị ban đầu là 30 phút sau lần tạo/sửa gần nhất. Thời hạn chờ xác nhận không được dùng để hủy một thao tác đã bắt đầu; thao tác đang thực hiện hoặc PARTIAL được theo dõi bằng yêu cầu gốc. Chỉnh sửa một đề xuất đang chạy bị từ chối.

U011 trực tiếp tạo album cùng các ảnh đã chọn trong một giao dịch để không tạo album dở dang. U018 cho phép hoàn thành một phần theo kịch bản 6a, nên album và tiến độ phải được lưu trước khi tiếp tục phần ảnh lỗi. Hai luồng dùng cùng kiểm tra quyền, tên và liên kết; khác cách điều phối giao dịch theo yêu cầu của từng Use Case.

#### 3.2.8. Đối chiếu sơ đồ lớp với Use Case

*Bảng dùng để rà soát: mỗi bước chính và kịch bản phụ của Use Case phải có lớp, phương thức xử lý. Bước nào chưa có thì bổ sung thiết kế hoặc ghi vào danh sách cần làm rõ.*

::: {.spec-table .trace-table}

| Use Case | Bước hoặc kịch bản | Lớp và phương thức xử lý |
|---|---|---|
| U001 | Đăng ký, gửi lại mã, xác minh, khởi tạo thư viện | AuthService.register(), verifyRegistration(); AuthGateway.beginChallenge(), verifyChallenge() |
| U002 | Đăng nhập email/Google, liên kết tài khoản, duy trì phiên | AuthService.loginEmail(), loginGoogle(), linkIdentity(), refreshSession(); AuthGateway.verifySession(), rotateRefreshToken() |
| U003 | Quên mật khẩu, mã sai/hết hạn, đặt lại | AuthService.requestPasswordReset(), resetPassword(); AuthGateway.verifyChallenge() |
| U004 | Đăng xuất kể cả mất mạng, xóa cache cá nhân | AndroidSessionManager.logoutLocal(); AuthService.logout() |
| U005 | Đổi hồ sơ, ảnh đại diện, thiết lập/đổi mật khẩu | UserService.updateDisplayName(), updateAvatar(); AuthService.changePassword(), setInitialPassword(); AuthGateway.setPassword() |
| U006 | Kiểm tra tệp, trùng tên, tải một phần, xử lý nền, ảnh thu nhỏ | UploadService.validateFiles(), upload(), retryFailed(); StorageQuotaService.reserve(); ImageProcessingWorker.processNext(); PhotoService.regenerateThumbnail() |
| U007 | Phân trang, chi tiết, yêu thích, kỷ niệm | PhotoService.list(), getDetail(), listMemories(); PhotoUrlSigner.sign() |
| U008 | Đánh dấu/bỏ yêu thích, giữ giá trị cũ khi lỗi | PhotoService.setFavorite() với trạng thái đích |
| U009 | Kiểm tra và đổi tên hiển thị của ảnh | PhotoService.rename(); Photo.rename() |
| U010 | Xóa sau xác nhận, tiếp tục bước lỗi, trừ quota một lần | PhotoService.delete(), resumeIncomplete(); StorageQuotaService.releaseDeletedPhoto(); RequestRecord |
| U011 | Tạo rỗng hoặc cùng ảnh đã chọn, hủy, gửi lại | AlbumService.createAlbum(); IdempotencyGuard |
| U012 | Danh sách, mở album, đổi tên | AlbumService.list(), get(), rename() |
| U013 | Thêm/gỡ, ảnh trùng, hoàn thành một phần, thử lại phần lỗi | AlbumService.addPhotos(), removePhotos(), resumeIncomplete(); RequestRecord |
| U014 | Xóa album và liên kết, giữ ảnh gốc, tiếp tục phần lỗi | AlbumService.delete(), resumeIncomplete(); IdempotencyGuard |
| U015 | Đã dùng, còn lại, giới hạn, tải/xóa đồng thời | StorageQuotaService.getUsage(), reserve(), commitReservation(), releaseDeletedPhoto() |
| U016 | 3, 3c, 3d: xác thực, giới hạn gửi, gửi trùng | RateLimiter.acquire(), release(); IdempotencyGuard.begin() |
| U016 | 3a, 3b: thiếu điều kiện, khoảng ngày sai | SearchCriteria.validate() |
| U016 | 4, 4c, 4d: dịch, tạo embedding, quá 32 token | SearchService.prepareQueryVector() |
| U016 | 4a, 4b: còn ảnh chưa xử lý, một nguồn lỗi | SearchResult.status = PARTIAL |
| U016 | 5, 5a: xếp hạng, không có ảnh phù hợp | ResultRanker.rank(), SearchResult.status = EMPTY |
| U016 | 6, 6c, 1a, 1b: lưu, xem, xóa lịch sử | SearchHistoryService.save(), list(), delete(); SearchRecord.toRetryCriteria() |
| U017 | 2, 2a, 2b: giới hạn gửi, gửi trùng, quyền truy cập hội thoại | AgentController với RateLimiter.acquire() và IdempotencyGuard.begin(); AgentService.handleMessage(), Conversation.belongsTo() |
| U017 | 3, 3d, 6: phân tích, ngữ cảnh dài, yêu cầu nối tiếp | ContextBuilder.build(), IntentParser.parse(), ConversationState.applyIntent() |
| U017 | 3a, 3b: thiếu thông tin, tham chiếu chưa rõ, bổ sung trên giao diện | AgentService.resolveReferences(), submitConditions(); ConversationState.needsClarification(), applyConditions() |
| U017 | 3e: ngoài phạm vi hỗ trợ | ParsedIntent.outOfScope |
| U017 | 4, 4a, 4b: tìm kiếm qua tác nhân | ToolGateway.invoke(), SearchService.search(origin = AGENT) |
| U017 | 5, 5a: lưu hội thoại | Conversation.appendTurn() theo mã yêu cầu |
| U018 | 2, 3, 2b, 2c: tìm ảnh và lập đề xuất | ProposalService.createAlbumProposal() |
| U018 | 4, 4a, 4b: sửa, hủy, bỏ hết ảnh | ProposalService.editProposal() (trả EMPTY_SELECTION khi danh sách sẽ rỗng), cancel(); CreateAlbumProposal.rename(), addPhotos(), removePhotos(), wouldBeEmpty() |
| U018 | 5, 5a: kiểm tra lại trước khi thực hiện | ProposalService.confirm(), AlbumService.validateName(), filterAvailablePhotos() |
| U018 | 6, 6a, 6b: tạo album, thêm một phần, mất mạng | AlbumService.createAlbumWithPhotos(), RequestRecord.markPartial(), ProposalService.getResult(), retryIncomplete(); dùng lại albumId đã lưu |
| U019 | 2, 3, 3c: danh sách, mở hội thoại, ảnh không còn | ConversationService.list(), open(); Conversation.loadMessages(); PhotoUrlSigner.sign() |
| U019 | 4, 5a: tiếp tục hội thoại, xác nhận cũ | ConversationState, ActionProposal.isConfirmable() |
| U019 | 3d, 3e: xóa hội thoại | ConversationService.delete() |
| U020 | Đọc metadata hiện tại; phân biệt thiếu, đã xóa, lỗi | ToolGateway.invoke(); PhotoService.getDetail(); AlbumService.get() |
| U021 | Tạo album rỗng sau xác nhận, gửi lại, thử lại khi chưa tạo | CreateEmptyAlbumProposal; ProposalService.confirm(), retryIncomplete(); AlbumService.createAlbum(), resumeIncomplete(); RequestRecord.canResume() |
| U022 | Hỏi tên/đối tượng còn thiếu, tên cũ đã đổi, xác nhận lại, thử lại sau lỗi | RenameProposal; ProposalService.confirm(), retryIncomplete(); PhotoService.rename(), resumeIncomplete(); AlbumService.rename(), resumeIncomplete() |
| U023 | Phạm vi thay đổi, không có ảnh cần cập nhật, tiếp tục phần lỗi | AlbumPhotosProposal; AlbumService.addPhotos(), removePhotos(); ProposalService.retryIncomplete() → AlbumService.resumeIncomplete() |
| U024 | Phạm vi xóa, hậu quả, đã xóa, lỗi một phần | DeleteProposal; PhotoService.delete(), AlbumService.delete(); ProposalService.retryIncomplete() → PhotoService.resumeIncomplete() hoặc AlbumService.resumeIncomplete() |

:::

#### 3.2.9. Sơ đồ lớp tài khoản và hồ sơ

![Hình 3.10. Sơ đồ lớp tài khoản và hồ sơ](images/diagrams/03-so-do-lop-tai-khoan.png){width=16cm}

AuthService điều phối các luồng U001–U005 qua AuthGateway. BackendAuthAdapter quản lý thông tin xác thực, mã xác minh và phiên trong PostgreSQL; User chỉ giữ hồ sơ nghiệp vụ. GoogleIdTokenVerifier xác minh bằng chứng Google bằng thư viện tin cậy. AndroidSessionManager xóa token, cache theo tài khoản và ngắt SSE khi đăng xuất, kể cả lúc mất mạng.

#### 3.2.10. Sơ đồ lớp thư viện và xử lý ảnh

![Hình 3.11. Sơ đồ lớp thư viện và xử lý ảnh](images/diagrams/03-so-do-lop-thu-vien.png){width=16cm}

UploadService giữ chỗ quota trước khi lưu từng tệp, ghi thông tin ảnh và tạo việc nền sau khi lưu thành công. PhotoService dùng cùng StorageQuotaService khi xóa; worker chỉ xử lý dữ liệu tìm kiếm và không cộng/trừ dung lượng. Các hình chi tiết chỉ liệt kê thành viên chính; chữ ký và ràng buộc đầy đủ nằm ở §3.3.

Ảnh thu nhỏ do Backend tạo. Nếu lỗi khi tải lên, ảnh gốc vẫn được lưu với thumbnailKey rỗng và Android hiển thị ô thay thế. Khi danh sách hoặc chi tiết gặp ảnh thiếu thumbnail, PhotoService.regenerateThumbnail() tạo lại trong thread pool có giới hạn, không chặn REST/SSE và không đổi quota. Khi đánh dấu xóa ảnh, PhotoService chuyển các ImageJob còn hoạt động sang FAILED với PHOTO_DELETING, retryable=false trong cùng giao dịch. Thử lại một bước phân tích đã FAILED là thao tác vận hành phía máy chủ qua ImageJobMaintenance, vì Template1 không có Use Case cho người dùng tự thử lại phân tích ảnh (U006 chỉ cho thử lại phần tải lên).

#### 3.2.11. Lưu trạng thái và phối hợp khi có lỗi

Mỗi API nghiệp vụ lấy ownerId từ phiên đã xác minh, không lấy quyền từ trường người dùng gửi. Kiểm tra chủ sở hữu áp dụng cả tra cứu trạng thái, sửa/hủy đề xuất, cấp URL và các mục của kết quả. Đối tượng lồng nhau phải thuộc cùng tài khoản và hội thoại.

RequestRecord được lưu theo khóa (ownerId, requestId), giữ đầu vào đã xác nhận, kết quả và tiến độ. Ghi nghiệp vụ và tiến độ trong cùng giao dịch cho từng đơn vị công việc; khóa duy nhất theo (ownerId, proposalId, proposalVersion) chống hai requestId thực thi cùng xác nhận. Sửa đề xuất cần expectedVersion và chỉ áp dụng khi còn PENDING; xác nhận cũ trả yêu cầu đang có, không sinh tác vụ mới.

Lỗi trước khi ghi nghiệp vụ được ghi vào yêu cầu và giải phóng lượt tìm đang chạy; mọi nhánh kết thúc, lỗi hoặc hết thời gian phải giải phóng đúng slot đã nhận. Người dùng thử lại rõ ràng mới cho yêu cầu FAILED/PARTIAL chuyển về đang thực hiện dưới khóa yêu cầu gốc, với điều kiện RequestRecord.canResume(): còn mục canRetry hoặc lỗi bước chung tạm thời, kể cả thao tác không có mục như U021. Nếu chưa có albumId thì kiểm tra lại và tạo một lần; nếu đã có thì tiếp tục album đó. Quyền và phạm vi hiện tại không còn khớp nội dung đã duyệt phải được trình lại, không tự sửa đầu vào khi retry.

Tệp ảnh nằm ngoài PostgreSQL nên tải/xóa không thể coi là một giao dịch DB bao trùm Storage. UploadService dùng giữ chỗ quota, tệp tạm và bước dọn khi lỗi. PhotoService giữ lifecycle = DELETING, deletionRequestId và deleteProgress cho đến khi xóa tệp, metadata/liên kết và quota hoàn tất; khi xong, bản ghi ảnh bị xóa hẳn nên không có trạng thái DELETED lưu lại. Worker nhận việc bằng leaseToken mới cho mỗi lần claim; heartbeat và ghi kết quả phải đối chiếu token hiện tại, lease còn hạn và ảnh còn ACTIVE trong cùng giao dịch cập nhật (§3.3.24). Các trạng thái/giữ chỗ này cần được ánh xạ trong mục 4 thay vì chỉ tồn tại trong bộ nhớ.

Lưu lượt hội thoại phải giữ đồng thời tin nhắn, stateVersion và kết quả mới nhất. Xóa hội thoại ghi dấu xóa trước, dọn nội dung theo đúng các mã đã xác nhận và từ chối phản hồi đến muộn. RequestRecord được giữ theo chính sách lưu vết để không thực hiện lại nghiệp vụ đã xong; liên kết hội thoại đã dọn có thể rỗng. Snapshot của tin nhắn giữ phiên bản/nội dung đề xuất cũ, còn ảnh chỉ được mở bằng URL mới sau kiểm tra quyền hiện tại.

Các cấu hình ban đầu gồm RRF k = 60, ngưỡng tương đồng 0,20, tối đa 100 kết quả, trang 30 ảnh, tối đa hai lần hỏi lại, ngữ cảnh 4.000 token/10 tin nhắn và hạn đề xuất 30 phút. Chúng được cấu hình ở Backend, kiểm thử trước khi chốt; không thay đổi hợp đồng nghiệp vụ của Template1. UI phải nhận được trạng thái cần bổ sung điều kiện, hết hạn hoặc phiên bản đã thay đổi để hiển thị đúng hành động tiếp theo.

#### 3.2.12. Hợp đồng xác thực và cấu hình triển khai ban đầu

**Phương án xác thực.** Backend quản lý tài khoản, challenge và phiên, dùng Supabase PostgreSQL/Storage cho lưu trữ. Lý do là U002 bắt buộc xác thực tài khoản hiện có trước khi liên kết Google, trong khi Supabase Auth tự liên kết các danh tính cùng email. Cách này giữ nguyên hành vi Template1 và dùng bộ bảng login_credentials, email_verifications, sessions, session_refresh_tokens của mục 4. BackendAuthAdapter là thành phần xác thực trong Backend. Android chỉ thu thập bằng chứng đăng nhập Google và gọi API Backend; không có hai nguồn quản lý mật khẩu hoặc phiên song song.

GoogleIdTokenVerifier dùng thư viện Google để kiểm tra chữ ký, issuer, audience đã cấu hình và expiry. Tra tài khoản bằng google_sub: đã liên kết thì dùng đúng userId; chưa liên kết và email đã có thì trả LINK_REQUIRED kèm linkChallengeId và email đã che một phần, chưa cấp phiên mới. Challenge liên kết giữ userId của tài khoản hiện có và google_sub đã xác minh, hết hạn sau 5 phút và không muộn hơn hạn của Google ID token đã kiểm tra, tối đa 5 lần nhập sai. Bằng chứng tài khoản hiện có là mật khẩu của tài khoản đó (tài khoản tạo bằng email nên luôn có mật khẩu). Chỉ linkIdentity(linkChallengeId, password) đúng mật khẩu mới ghi google_sub duy nhất trong một giao dịch rồi cấp phiên. Hủy, hết hạn hoặc chứng minh thất bại giữ nguyên tài khoản và thư viện; quên mật khẩu thì khôi phục theo U003 rồi đăng nhập Google lại. Email chưa có chỉ tạo hồ sơ sau khi bằng chứng Google hợp lệ; không dùng email do Android tự khai.

Mật khẩu được băm bằng thư viện Argon2id với salt do thư viện tạo; cấu hình khởi đầu m = 19.456 KiB, t = 2, p = 1 và đo lại trên máy demo. Mã email gồm sáu chữ số sinh ngẫu nhiên an toàn, lưu HMAC/hash kèm bí mật máy chủ, hết hạn sau năm phút, tối đa năm lần nhập sai/challenge; gửi lại cách ít nhất 60 giây và vô hiệu mã trước. Challenge gắn email, mục đích và yêu cầu; dùng mã và đổi mật khẩu phải được ghi nguyên tử. Các con số này là cấu hình thiết kế ban đầu, không phải kết quả kiểm thử.

Backend cấp access token dạng opaque ngẫu nhiên tối thiểu 256 bit, hạn 15 phút, và refresh token hạn bảy ngày được xoay khi dùng; chỉ hash token được lưu. Session giữ hash access token và hạn phiên; mỗi refresh token đã cấp là một RefreshToken riêng. AuthService.refreshSession() đổi refresh token chưa dùng lấy cặp token mới trong một giao dịch; hạn bảy ngày tính từ lúc tạo phiên, không kéo dài khi xoay. Gửi lại refresh token đã dùng làm phiên bị thu hồi. Kiểm tra mỗi API theo phiên còn hạn/chưa thu hồi và userId, không tự tin trường ownerId trong payload. Đăng xuất online thu hồi phiên; offline xóa token/cache và ngắt SSE ngay trên Android. Khôi phục mật khẩu thu hồi mọi phiên của tài khoản. Đổi hoặc thiết lập mật khẩu lần đầu giữ phiên đang thao tác và thu hồi các phiên khác (§5.2.5); token đã thu hồi không truy cập được.

**Các lựa chọn đã đề xuất để triển khai.** Tên album trim đầu/cuối, phân biệt hoa/thường, tối đa 255 ký tự; quota tính ảnh gốc, không tính thumbnail/avatar. Backend tạo thumbnail và giữ chỗ quota, Worker chỉ phân tích tệp. Worker giữ lease 120 giây, heartbeat mỗi 30 giây; thời gian lấy từ DB. Mỗi lần nhận việc có leaseToken mới; heartbeat, complete và fail từ token cũ hoặc lease đã hết hạn đều bị từ chối (§3.3.24).

Theo §3.1.4, mỗi bước xử lý nền được chạy tối đa ba lần tính cả lần đầu trong một đợt tự động. Sau lần lỗi tạm thời thứ nhất, chờ 5 giây; sau lần thứ hai, chờ 15 giây tính từ thời điểm ghi lỗi. ImageJob lưu nextAttemptAt, errorCode và retryable; claim() chỉ nhận việc đã đến hạn và chưa hết số lần chạy. Lỗi tệp hỏng, thiếu quyền hoặc MODEL_OUT_OF_MEMORY không tự thử lại; thiếu VRAM luôn có retryable=false. Hết số lần hoặc lỗi không được tự thử lại thì ghi FAILED. Sau khi xử lý nguyên nhân, người vận hành dùng ImageJobMaintenance.requeueFailed() để tạo job mới cho đúng bước lỗi với attemptCount = 0; job FAILED cũ được giữ làm lịch sử, không chạy lại bước đã thành công.

Giới hạn tìm kiếm, hỏi lại, ngữ cảnh và thời hạn đề xuất được nêu đủ ở §3.2.11. ContextBuilder lấy tối đa 4.000 token nhưng luôn chừa ít nhất 512 token cho phản hồi và không vượt cửa sổ mô hình; ưu tiên trạng thái và câu mới, không cắt mất điều kiện nghiệp vụ. Giới hạn gói và kích thước tệp được đọc từ StoragePlan/cấu hình, không viết cứng vào các lớp.

**Căn cứ kỹ thuật:** [Supabase Identity Linking](https://supabase.com/docs/guides/auth/auth-identity-linking), [Google ID token verification](https://developers.google.com/identity/gsi/web/guides/verify-google-id-token), [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html). Các quy tắc và con số riêng của đồ án ở trên là cấu hình thiết kế ban đầu và được hiệu chỉnh qua kiểm thử.

#### 3.2.13. Các lớp gọi LLM và dịch vụ mô hình

![Hình 3.12. Liên kết lớp với LLM Gateway và dịch vụ mô hình](images/diagrams/03-so-do-lop-tich-hop-mo-hinh.png){width=16cm}

QueryTranslator và LlmIntentParser cùng dùng LlmGateway trong Backend. Gateway giữ cấu hình và khóa dịch vụ ở máy chủ, gọi nhà cung cấp qua HTTPS, kiểm tra phản hồi và trả lỗi rõ ràng khi timeout hoặc sai cấu trúc. Theo phương án §3.1 mới, hội thoại và dịch mô tả dự kiến dùng OpenAI Responses API; tên model và mức reasoning lấy từ cấu hình. Luồng dịch chỉ gửi mô tả nội dung; luồng hội thoại chỉ gửi ngữ cảnh cần thiết, không gửi ảnh gốc hoặc thông tin xác thực. Gateway không thực thi công cụ hoặc tự ghi dữ liệu nghiệp vụ.

TextEncoder và ImageEncoder dùng ModelServiceClient tại API và Worker để gọi HTTP nội bộ đến MODEL_SERVICE_URL, dự kiến là http://127.0.0.1:8002. Chỉ tiến trình dịch vụ mô hình nạp trọng số PE-Core-L14-336 và xử lý lần lượt các yêu cầu ảnh/văn bản. TextEncoder đếm token bằng tokenizer tại dịch vụ này; ImageEncoder gửi byte của một ảnh do Worker đọc từ Storage. Kết quả mã hóa giữ vector 1.024 chiều, tên và phiên bản mô hình; client kiểm tra chúng trước khi cho tìm kiếm hoặc ghi embedding, không dùng vector khác checkpoint. Lỗi dịch vụ được chuyển thành ProcessingError có code, reason và retryable; MODEL_OUT_OF_MEMORY luôn không được tự thử lại. API/Worker không tự nạp mô hình thay thế khi dịch vụ lỗi.

Các lời gọi dịch vụ dùng client bất đồng bộ hoặc thread pool có giới hạn theo §3.1.5, không chặn event loop của REST/SSE. Android chỉ gọi API nghiệp vụ; không truy cập cổng dịch vụ mô hình hoặc giữ khóa LLM. Các chữ ký ở §3.3 mô tả hợp đồng nghiệp vụ, không yêu cầu gọi thư viện đồng bộ trên luồng API.

### 3.3. Đặc tả lớp

Mục này đặc tả các lớp của tài khoản, thư viện ảnh, tìm kiếm và tác nhân. Các lớp hỗ trợ có trách nhiệm hẹp được mô tả gộp ở mục 3.3.16; thuộc tính và phương thức chính của các nhóm bổ sung nằm ở mục 3.3.17–3.3.29.

<!-- Thứ tự: 3.3.1–3.3.16 là ba nhóm trọng tâm (tìm kiếm, tác nhân, album và xác nhận), 3.3.17–3.3.29 là các nhóm bổ sung (tài khoản, thư viện và xử lý ảnh, các lớp con còn lại của ActionProposal). Trong mỗi nhóm, lớp thực thể trước, lớp dịch vụ sau. Tên thuộc tính là dạng camelCase của cột tương ứng ở mục 4. Kiểu dữ liệu ghi sau dấu hai chấm. -->

#### 3.3.1. Lớp Photo

Lớp thực thể đại diện cho một ảnh trong thư viện. Trạng thái metadata, OCR và embedding được theo dõi riêng; ảnh chỉ tham gia tìm kiếm khi cả ba bước đã xử lý thành công theo U006 và §3.1. Metadata không có trong tệp vẫn có thể là kết quả xử lý thành công với giá trị rỗng; không được suy đoán ngày chụp hoặc GPS.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | photoId: UUID | private | Khóa, Not Null | Mã ảnh. |
| 2 | ownerId: UUID | private | Not Null, tham chiếu User | Tài khoản sở hữu ảnh. |
| 3 | name: String | private | Not Null, 1–255 ký tự sau trim, Unique trong tài khoản, phân biệt hoa/thường | Tên ảnh hiển thị. |
| 4 | sizeBytes: long | private | > 0 | Kích thước tệp ảnh gốc (byte), dùng tính dung lượng. |
| 5 | storageKey: String | private | Not Null, Unique | Vị trí tệp trong kho ảnh. Không lưu URL có thời hạn. |
| 6 | uploadedAt: DateTime | private | Not Null | Thời điểm tải lên. |
| 7 | capturedAt: DateTime | private | Có thể rỗng | Thời gian chụp từ metadata. Không thay bằng thời điểm tải lên. |
| 8 | latitude, longitude: double; provinceCode: String | private | Có thể rỗng; tọa độ có hoặc thiếu cùng nhau; provinceCode thuộc danh mục | Tọa độ GPS và tỉnh/thành do PostGIS đối chiếu, dùng cho MetadataFilter. Không suy ra từ cảnh vật. |
| 9 | metadataStatus, embeddingStatus, ocrStatus: ProcessingStatus | private | Chờ, đang xử lý, thành công, thất bại | Trạng thái xử lý của từng phần. |
| 10 | isFavorite: boolean | private | Mặc định false | Ảnh được đánh dấu yêu thích. |
| 11 | lifecycle: PhotoLifecycle; deletionRequestId: UUID; deleteProgress: DeleteProgress | private | ACTIVE hoặc DELETING; hai trường xóa chỉ có giá trị khi DELETING | Ngăn ảnh đang xóa xuất hiện lại hoặc bị worker cập nhật; giữ yêu cầu xóa và tiến độ xóa tệp gốc/thumbnail. Xóa xong thì bản ghi bị xóa hẳn. |
| 12 | thumbnailKey, format: String; width, height: int | private | Kích thước > 0; thumbnailKey có thể rỗng | Thông tin hiển thị ảnh; chi tiết ánh xạ cột tại mục 4. |
| 13 | ocrText, ocrNormalized: String; embedding: Vector | private | Có thể rỗng trước xử lý | Văn bản OCR, dạng chuẩn hóa và vector 1.024 chiều. |
| 14 | modelName, modelVersion: String | private | Đi cùng embedding | Chỉ so khớp vector tương thích với checkpoint bộ mã hóa truy vấn. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | belongsTo(userId): boolean | public | - | Kiểm tra ảnh thuộc tài khoản. |
| 2 | isSearchableBy(mode): boolean | public | - | Trả true khi ảnh đang hoạt động, metadata/OCR/embedding đều thành công và dữ liệu bắt buộc cho mode có sẵn. Thiếu GPS hoặc ngày chụp thì không đạt bộ lọc đó. |
| 3 | rename(newName): void | public | Tên hợp lệ theo thuộc tính name | Đổi tên ảnh. Không chạy lại OCR, embedding. |

:::

#### 3.3.2. Lớp Album

Lớp thực thể đại diện cho một album của tài khoản. Quan hệ với ảnh đi qua AlbumPhoto, nên một ảnh có thể thuộc nhiều album mà không nhân bản tệp.

Tên album được bỏ khoảng trắng đầu/cuối, không rỗng và tối đa 255 ký tự. Kiểm tra trùng trong cùng tài khoản phân biệt chữ hoa/thường và giữ nguyên dấu, khoảng trắng bên trong, đồng bộ quy tắc của bảng albums tại mục 4.2. Tìm đối tượng theo tên trong hội thoại vẫn phải xác định mã album; nếu nhiều lựa chọn gần giống, tác nhân hỏi lại trước khi lập đề xuất.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | albumId: UUID | private | Khóa, Not Null | Mã album. |
| 2 | ownerId: UUID | private | Not Null, tham chiếu User | Tài khoản sở hữu album. |
| 3 | name: String | private | Not Null, 1–255 ký tự sau trim, Unique trong tài khoản, phân biệt hoa/thường | Tên album hiển thị và kiểm tra trùng; không dùng làm khóa đối tượng. |
| 4 | createdAt: DateTime | private | Not Null | Thời điểm tạo. Không yêu cầu cột updatedAt của album để thực hiện các luồng hiện tại. |
| 5 | photos: List\<AlbumPhoto\> | private | Không lặp ảnh | Các ảnh trong album. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | belongsTo(userId): boolean | public | - | Kiểm tra album thuộc tài khoản. |
| 2 | addPhotos(photoIds): AddResult | public | Ảnh thuộc cùng tài khoản | Thêm ảnh, bỏ qua ảnh đã có. Trả danh sách đã thêm và đã bỏ qua. |
| 3 | removePhotos(photoIds): void | public | - | Gỡ ảnh khỏi album, giữ nguyên ảnh gốc. |
| 4 | rename(newName): void | public | Tên hợp lệ | Đổi tên album. |

:::

#### 3.3.3. Lớp AlbumService

Lớp dịch vụ xử lý nghiệp vụ album. Thao tác trực tiếp trên giao diện và thao tác qua tác nhân (sau xác nhận) đều gọi lớp này, nên kiểm tra quyền, tên và ảnh chỉ cài đặt một lần.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | albumRepository | private | Not Null | Truy cập dữ liệu album, AlbumPhoto. |
| 2 | photoRepository | private | Not Null | Kiểm tra ảnh còn tồn tại và thuộc tài khoản. |
| 3 | idempotencyGuard: IdempotencyGuard | private | Not Null | Đọc, ghi RequestRecord theo mã yêu cầu; gửi lại cùng mã không thực hiện lại thao tác. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | validateName(ownerId, name): NameCheck | public | - | Chuẩn hóa tên theo quy tắc ở mục 3.3.2, kiểm tra độ dài và không trùng album khác của tài khoản. |
| 2 | filterAvailablePhotos(ownerId, photoIds): PhotoCheck | public | - | Tách ảnh còn khả dụng và ảnh đã xóa hoặc không thuộc tài khoản. Ảnh chưa xử lý xong vẫn khả dụng, vì album không phụ thuộc việc ảnh đã sẵn sàng cho tìm kiếm hay chưa. |
| 3 | createAlbum(ownerId, name, requestId, photoIds = []): Album | public | Tên hợp lệ | Tạo album cùng ảnh ban đầu trong một giao dịch (U011); photoIds rỗng dùng cho U021. Gửi lại cùng mã không tạo album thứ hai. |
| 4 | createAlbumWithPhotos(ownerId, name, photoIds, requestId): ExecutionResult | public | Gọi sau khi đề xuất được xác nhận; tối đa 100 ảnh | Ghi album và resultRef đúng một lần; lưu tiến độ từng ảnh để trả PARTIAL và tiếp tục trên cùng album. Không dùng giao dịch toàn bộ để xóa kết quả các ảnh đã thành công. |
| 5 | addPhotos(ownerId, albumId, photoIds, requestId): ExecutionResult | public | Album, ảnh thuộc tài khoản | Thêm riêng các liên kết chưa có, ghi kết quả từng mục và cho tiếp tục phần chưa xong; giữ nguyên ảnh đã thêm. Dùng cho U013, U023. |
| 6 | list(ownerId, page), get(ownerId, albumId, page): AlbumPage | public | Phân trang, đúng chủ sở hữu | Danh sách album, số ảnh và thành viên; phân biệt rỗng với lỗi lấy dữ liệu. |
| 7 | rename(ownerId, albumId, name, requestId): Album | public | Tên hợp lệ, không trùng album khác | Chỉ đổi tên, giữ ảnh và dung lượng; lỗi giữ tên cũ. |
| 8 | removePhotos(ownerId, albumId, photoIds, requestId): ExecutionResult | public | Phạm vi đã xác nhận | Gỡ liên kết, giữ tệp và album khác; ghi kết quả từng mục, không xử lý lại phần đã xong. |
| 9 | delete(ownerId, albumIds, requestId): ExecutionResult | public | Đúng các album đã xác nhận | Xóa album cùng liên kết trong giao dịch cho từng album, giữ toàn bộ tệp ảnh và quota. |
| 10 | resumeIncomplete(ownerId, requestId): ExecutionResult | public | Yêu cầu gốc thuộc tài khoản và RequestRecord.canResume() là true | Dùng cho nút Thử lại của thao tác trực tiếp (U013, U014) và được ProposalService.retryIncomplete() gọi cho U018, U021, U022 (album), U023, U024 (album). Khóa yêu cầu gốc; có resultRef thì dùng album đã lưu và chỉ thêm/gỡ/xóa mục chưa xong. Nếu lần trước lỗi ở bước chung trước khi ghi album (kể cả U021 không có mục ảnh), kiểm tra lại tên, quyền và đầu vào đã xác nhận rồi tạo đúng một lần. Với đổi tên album: album đã xóa thì mục không khả dụng và kết thúc; tên hiện tại bằng newName đã xác nhận thì ghi thành công; bằng oldName đã xác nhận thì đổi; khác cả hai thì trả cần xác nhận lại (U022 kịch bản 4b). Tên mới bị trùng hoặc không còn hợp lệ cũng trả cần xác nhận lại; không đổi nội dung được duyệt. |

:::

#### 3.3.4. Lớp SearchCriteria

Lớp giá trị chứa điều kiện của một lượt tìm. Dùng chung cho tìm trực tiếp, lịch sử tìm kiếm và trạng thái hội thoại, nhờ đó yêu cầu nối tiếp chỉ thay đúng điều kiện được nêu.

Mô tả nội dung và từ khóa chữ trong ảnh được tách thành hai thuộc tính vì cách xử lý khác nhau: mô tả được dịch sang tiếng Anh để tạo vector, còn từ khóa phải giữ nguyên để đối chiếu với văn bản OCR. Nếu dịch cả từ khóa, các tên quán hay chữ trên biển hiệu sẽ bị biến đổi và không còn khớp.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | contentText: String | private | Có thể rỗng; tối đa 32 token sau dịch | Mô tả nội dung ảnh. |
| 2 | ocrKeyword: String | private | Có thể rỗng | Chữ cần tìm trong ảnh. Giữ nguyên, không dịch. |
| 3 | timeType: TimeType | private | CAPTURED hoặc UPLOADED; mặc định UPLOADED | Loại thời gian áp dụng cho bộ lọc ngày. |
| 4 | dateFrom, dateTo: Date | private | Có thể rỗng; dateFrom ≤ dateTo | Từ đầu ngày bắt đầu đến hết ngày kết thúc, múi giờ Việt Nam. |
| 5 | provinceCode: String | private | Có thể rỗng; thuộc danh mục hỗ trợ | Tỉnh/thành cần lọc. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | validate(): ValidationResult | public | - | Có ít nhất một điều kiện; khoảng ngày hợp lệ. Trả trường cần sửa. |
| 2 | isFilterOnly(): boolean | public | - | Không có mô tả và từ khóa: bỏ qua dịch, embedding; xếp ảnh mới đến cũ. |
| 3 | mergeWith(changes): SearchCriteria | public | - | Tạo điều kiện mới chỉ thay các trường được nêu, giữ timeType trừ khi được yêu cầu đổi. |
| 4 | describe(): String | public | - | Mô tả điều kiện đang áp dụng để hiển thị cho người dùng. |

:::

#### 3.3.5. Lớp SearchService

Lớp dịch vụ điều phối một lượt tìm. Chọn các luồng cần chạy, chuẩn bị vector truy vấn khi có mô tả nội dung và tổng hợp kết quả. Không kiểm tra giới hạn gửi; việc này thực hiện ở lớp API trước khi gọi.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | matchers: List\<SearchMatcher\> | private | Ít nhất một phần tử | Các luồng chấm điểm: nội dung, chữ, metadata. |
| 2 | translator: QueryTranslator | private | Not Null | Dịch riêng mô tả tiếng Việt qua LlmGateway; không dịch từ khóa OCR hoặc bộ lọc. |
| 3 | textEncoder: TextEncoder | private | Not Null | Dùng ModelServiceClient để đếm token và lấy vector truy vấn; không nạp trọng số trong API. |
| 4 | ranker: ResultRanker | private | Not Null | Tổng hợp và xếp hạng kết quả. |
| 5 | historyService: SearchHistoryService | private | Not Null | Lưu lịch sử tìm trực tiếp. |
| 6 | maxQueryTokens: int | private | Mặc định 32 | Giới hạn token của mô tả sau dịch. |
| 7 | maxResults: int | private | Mặc định 100 | Số ảnh tối đa trả về trong một lượt tìm. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | search(ownerId, criteria, origin): SearchResult | public | criteria hợp lệ; đã qua giới hạn gửi và kiểm tra mã yêu cầu | Chạy các luồng trong phạm vi bộ lọc, tổng hợp kết quả. origin là DIRECT thì lưu SearchRecord; AGENT thì không. |
| 2 | prepareQueryVector(contentText): Vector | private | Chỉ gọi khi có mô tả nội dung | Dịch nếu cần, kiểm tra token, tạo vector 1.024 chiều. Báo lỗi riêng khi quá dài hoặc tạo vector lỗi, không trả kết quả rỗng. |
| 3 | selectMatchers(criteria): List\<SearchMatcher\> | private | - | Chỉ chọn luồng cần thiết theo điều kiện có trong criteria. |

:::

#### 3.3.6. Lớp SearchRecord

Lớp thực thể lưu một lượt tìm trực tiếp theo search_id để người dùng xem lại mà không chạy lại tìm kiếm.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | searchId: UUID | private | Khóa, Not Null | Mã lượt tìm. |
| 2 | ownerId: UUID | private | Not Null, tham chiếu User | Tài khoản thực hiện. |
| 3 | criteria: SearchCriteria | private | Not Null | Truy vấn và bộ lọc đã dùng. |
| 4 | status: SearchStatus | private | Not Null | Hoàn tất, chưa đầy đủ, không có ảnh hoặc lỗi. |
| 5 | photoIds: List\<UUID\> | private | Có thứ tự, có thể rỗng | Kết quả theo thứ tự xếp hạng. Không lưu URL. |
| 6 | createdAt: DateTime | private | Not Null | Thời điểm tìm. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | toRetryCriteria(): SearchCriteria | public | - | Nạp lại điều kiện để tìm lại, giữ khoảng ngày đã lưu. Lượt tìm lại có search_id mới. |

:::

#### 3.3.7. Lớp Conversation

Lớp thực thể đại diện cho một cuộc hội thoại với tác nhân. Gom tin nhắn, trạng thái và danh sách ảnh của phản hồi mới nhất theo conversation_id.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | conversationId: UUID | private | Khóa, Not Null | Mã hội thoại. |
| 2 | ownerId: UUID | private | Not Null, tham chiếu User | Tài khoản sở hữu. |
| 3 | title: String | private | Có thể rỗng | Tiêu đề hiển thị trong danh sách. |
| 4 | state: ConversationState | private | Not Null; rỗng khi tạo mới | Trạng thái hiện tại của hội thoại. |
| 5 | latestPhotoIds: List\<UUID\> | private | Có thứ tự, có thể rỗng | Ảnh của phản hồi mới nhất. Rỗng nếu phản hồi đó không trả ảnh. |
| 6 | createdAt, updatedAt: DateTime | private | Not Null | Dùng để sắp xếp lịch sử hội thoại. |
| 7 | deletedAt: DateTime; stateVersion: long | private | deletedAt có thể rỗng; phiên bản tăng khi lưu lượt | Dấu xóa chặn phản hồi đến muộn; khóa phiên bản bảo vệ cập nhật hội thoại đồng thời. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | belongsTo(userId): boolean | public | - | Kiểm tra hội thoại thuộc tài khoản. |
| 2 | appendTurn(userMessage, reply, newState, photoIds, requestId): void | public | Mã yêu cầu chưa được ghi; nếu đã ghi thì không ghi lại | Lưu tin nhắn, phản hồi, trạng thái mới và thay danh sách ảnh mới nhất. |
| 3 | loadMessages(page): List\<Message\> | public | - | Tải tin nhắn theo từng phần, theo thứ tự thời gian. |

:::

#### 3.3.8. Lớp Message

Lớp thực thể lưu một tin nhắn của người dùng hoặc phản hồi của tác nhân. Loại tin nhắn giúp ứng dụng hiển thị đúng câu hỏi lại, kết quả tìm hoặc đề xuất.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | messageId: UUID | private | Khóa, Not Null | Mã tin nhắn. |
| 2 | conversationId: UUID | private | Not Null, tham chiếu Conversation | Hội thoại chứa tin nhắn. |
| 3 | role: MessageRole | private | USER hoặc ASSISTANT | Người gửi. |
| 4 | kind: MessageKind | private | Not Null | Văn bản, câu hỏi lại, kết quả tìm, đề xuất, kết quả thực hiện hoặc lỗi. |
| 5 | content: String | private | Not Null | Nội dung tin nhắn. |
| 6 | requestId: UUID | private | Not Null; Unique cùng conversationId và role | Mỗi yêu cầu có một tin người dùng và một phản hồi, không áp UNIQUE riêng requestId cho cả hai. |
| 7 | sequenceNo: int | private | > 0, Unique trong hội thoại | Thứ tự tin nhắn để tải theo trang và dựng ngữ cảnh gần nhất. |
| 8 | proposalId: UUID; proposalVersion: int; proposalSnapshot: ProposalView | private | Có thể rỗng, cùng hội thoại | Mã, phiên bản và bản nội dung đã trình; sửa đề xuất không làm tin nhắn cũ hiển thị nội dung mới. |
| 9 | createdAt: DateTime | private | Not Null | Thời điểm tạo. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | toContextLine(): String | public | - | Rút gọn nội dung khi đưa vào ngữ cảnh gửi mô hình ngôn ngữ. |

:::

#### 3.3.9. Lớp ConversationState

Lớp giá trị lưu những gì tác nhân đã hiểu trong hội thoại. Nhờ lớp này, yêu cầu nối tiếp chỉ thay đổi điều kiện được nêu, câu trả lời cho câu hỏi lại được dùng để hoàn thiện tác vụ đang chờ, và không cần gửi toàn bộ lịch sử cho mô hình ngôn ngữ.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | currentTask: TaskType | private | Mặc định NONE | Tác vụ đang thực hiện: tìm ảnh, tạo album từ kết quả, xem thông tin... |
| 2 | criteria: SearchCriteria | private | Có thể rỗng | Điều kiện tìm hiện tại. |
| 3 | selectedPhotoIds: List\<UUID\> | private | Có thể rỗng | Ảnh người dùng đang chọn trên giao diện. |
| 4 | selectedAlbumId: UUID | private | Có thể rỗng | Album đang được nhắc tới. |
| 5 | missingInfo: List\<MissingField\> | private | Có thể rỗng | Thông tin còn thiếu, cần hỏi lại. |
| 6 | pendingProposalId: UUID | private | Có thể rỗng; tối đa một | Đề xuất đang chờ xác nhận. |
| 7 | clarificationCount: int | private | Từ 0 đến 2 | Số lần đã hỏi lại cho tác vụ hiện tại. Khi đã hỏi lại 2 lần (giá trị bằng 2) mà lượt trả lời tiếp theo vẫn thiếu thông tin, AgentService trả thẻ bổ sung điều kiện thay cho câu hỏi lại thứ ba. Đặt lại 0 khi người dùng gửi thẻ hoặc đổi tác vụ. |
| 8 | focusPhotoIds: List\<UUID\> | private | Có thứ tự, có thể rỗng | Danh sách ảnh đang được bàn tới, dùng để hiểu tham chiếu như “ảnh thứ 3”. Giữ nguyên qua các lượt hỏi lại (mục 3.2.6). |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | empty(): ConversationState | public static | - | Trạng thái rỗng cho hội thoại mới; không lấy từ hội thoại khác. |
| 2 | applyIntent(intent): ConversationState | public | Tham chiếu trong intent đã được ánh xạ | Tạo trạng thái mới, chỉ thay trường được nêu. Đổi tác vụ thì đề xuất đang chờ hết hiệu lực. |
| 3 | needsClarification(): boolean | public | - | Trả true khi còn thông tin thiếu. |
| 4 | clarificationQuestion(): String | public | needsClarification() là true | Câu hỏi cho phần còn thiếu, nêu rõ các điều kiện đã giữ lại. |
| 5 | toContext(): String | public | - | Dạng rút gọn của trạng thái để đưa vào ngữ cảnh. |
| 6 | applyConditions(conditions): ConversationState | public | Tác vụ hiện tại đang chờ bổ sung trên giao diện | Gộp các điều kiện người dùng điền trên thẻ, chỉ nhận trường thuộc tác vụ hiện tại và kiểm tra như SearchCriteria. Trường hợp lệ được bỏ khỏi missingInfo; clarificationCount đặt lại 0. Không đổi tác vụ, đề xuất đang chờ hoặc focusPhotoIds. |

:::

#### 3.3.10. Lớp AgentService

Lớp dịch vụ điều phối một lượt hội thoại. Tác vụ chỉ đọc được thực hiện và trả kết quả ngay; tác vụ thay đổi dữ liệu chỉ tạo đề xuất, không thực thi.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | intentParser: IntentParser | private | Not Null | Hiểu yêu cầu tiếng Việt. |
| 2 | contextBuilder: ContextBuilder | private | Not Null | Tạo ngữ cảnh trong giới hạn token. |
| 3 | toolGateway: ToolGateway | private | Not Null | Gọi các chức năng được cấp phép. |
| 4 | proposalService: ProposalService | private | Not Null | Tạo đề xuất thay đổi dữ liệu. |
| 5 | conversationRepository | private | Not Null | Đọc, lưu hội thoại. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | handleMessage(ownerId, conversationId, text, requestId): AgentReply | public | Đã qua giới hạn gửi và kiểm tra mã yêu cầu; hội thoại thuộc tài khoản | Xử lý một lượt theo mục 3.2.6, trả câu hỏi lại, thẻ bổ sung điều kiện (khi đã hỏi lại 2 lần), kết quả, đề xuất hoặc thông báo giới hạn. |
| 2 | resolveReferences(intent, conversation): ParsedIntent | private | - | Ánh xạ tham chiếu vào ảnh, album trong cùng hội thoại: ưu tiên đối tượng đang chọn trên giao diện, sau đó đến focusPhotoIds của trạng thái (mục 3.2.6). Chưa rõ thì thêm vào thông tin còn thiếu. |
| 3 | dispatch(state, ownerId, requestId): AgentReply | private | Đủ thông tin | Tác vụ chỉ đọc thì gọi ToolGateway; tác vụ thay đổi dữ liệu thì gọi ProposalService. |
| 4 | submitConditions(ownerId, conversationId, conditions, requestId): AgentReply | public | Cùng kiểm tra quyền, giới hạn gửi và mã yêu cầu như handleMessage; hội thoại đang chờ thẻ bổ sung | Gộp phần điền qua ConversationState.applyConditions(), không gọi lại IntentParser. Còn thiếu hoặc sai thì trả lại thẻ kèm lỗi từng trường; đủ thì gọi dispatch(). Tìm kiếm chạy với origin = AGENT nên không ghi lịch sử tìm trực tiếp. Lượt được lưu vào Conversation theo mã yêu cầu. |

:::

#### 3.3.11. Lớp IntentParser

Giao diện (interface) chuyển câu tiếng Việt và ngữ cảnh thành ý định có cấu trúc. LlmIntentParser gọi LlmGateway theo cấu hình triển khai ở §3.1, kiểm tra cấu trúc và giá trị trả về trước khi tạo ParsedIntent. Giao diện giữ AgentService độc lập với nhà cung cấp/model; lỗi LLM không được coi là ý định hợp lệ. Lớp này không truy cập cơ sở dữ liệu hay kho ảnh.

- **Kế thừa từ:** Không. Được hiện thực bởi LlmIntentParser.

**Danh sách thuộc tính**

Không có (giao diện).

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | parse(context): ParsedIntent | public | Ngữ cảnh trong giới hạn token | Trả loại tác vụ, phần điều kiện thay đổi, tham chiếu, thông tin còn thiếu và cờ ngoài phạm vi. Chữ người dùng muốn tìm trong ảnh, thường đặt trong ngoặc kép hoặc đứng sau cụm “có chữ”, được đưa vào từ khóa chữ thay vì mô tả nội dung. |

:::

#### 3.3.12. Lớp ActionProposal

Lớp trừu tượng cho mọi đề xuất thay đổi dữ liệu qua tác nhân. Xác nhận gắn với đúng mã và phiên bản đề xuất, nên sửa đề xuất hoặc mở lại hội thoại cũ không làm xác nhận cũ có hiệu lực.

- **Kế thừa từ:** Không. Lớp con: CreateAlbumProposal (U018), CreateEmptyAlbumProposal (U021), RenameProposal (U022), AlbumPhotosProposal (U023) và DeleteProposal (U024).

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | proposalId: UUID | protected | Khóa, Not Null | Mã đề xuất. |
| 2 | conversationId: UUID | protected | Not Null khi tạo; chuyển rỗng khi hội thoại đã xóa được dọn | Hội thoại tạo ra đề xuất. Đề xuất và yêu cầu đã xác nhận vẫn tra cứu được sau khi dọn hội thoại (§3.2.11). |
| 3 | ownerId: UUID | protected | Not Null | Tài khoản sở hữu. |
| 4 | version: int | protected | ≥ 1, tăng sau mỗi lần sửa | Phiên bản người dùng đang xem. Mỗi lần sửa cũng đặt lại thời hạn. |
| 5 | status: ProposalStatus | protected | Not Null | Chờ xác nhận, đã hủy, hết hiệu lực, đang thực hiện, thành công, một phần, lỗi. Sau xác nhận, trạng thái khớp yêu cầu thực hiện chính thức. |
| 6 | createdAt, updatedAt: DateTime | protected | Not Null; updatedAt không trước createdAt | Thời điểm tạo và lần sửa/chuyển trạng thái gần nhất. |
| 7 | expiresAt: DateTime | protected | 30 phút sau lần tạo hoặc sửa gần nhất | Sau thời điểm này không xác nhận được (mục 3.2.7). |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | describeChanges(): String | public abstract | - | Nội dung hiển thị trước khi xác nhận: thao tác, đối tượng, thay đổi. |
| 2 | isConfirmable(version, now): boolean | public | - | Trả true khi đang chờ, đúng phiên bản và chưa hết hạn. |
| 3 | cancel(): void | public | Đang chờ | Hủy đề xuất, không thay đổi dữ liệu. |
| 4 | supersede(): void | public | Đang chờ | Đánh dấu hết hiệu lực khi người dùng chuyển tác vụ hoặc có đề xuất mới. |

:::

#### 3.3.13. Lớp CreateAlbumProposal

Đề xuất tạo album từ ảnh tìm được (U018). Người dùng sửa tên, thêm hoặc bỏ ảnh trước khi xác nhận.

- **Kế thừa từ:** ActionProposal.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | albumName: String | private | Not Null, đã bỏ khoảng trắng đầu cuối | Tên album dự kiến. |
| 2 | photoIds: List\<UUID\> | private | Có thứ tự, không lặp, từ 1 đến 100 ở mọi phiên bản đã lưu | Ảnh dự kiến thêm vào album. Danh sách rỗng không được lưu thành phiên bản (U018 kịch bản 4b). |
| 3 | basedOnPartialSearch: boolean | private | Mặc định false | Đề xuất được lập từ kết quả tìm chưa đầy đủ (U018 kịch bản 2b). |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | rename(newName): void | public | Đang chờ | Đổi tên dự kiến, tăng phiên bản. |
| 2 | addPhotos(photoIds), removePhotos(photoIds): void | public | Đang chờ; sau thay đổi còn 1–100 ảnh | Thêm ảnh từ bộ chọn thư viện hoặc từ kết quả tìm thêm, hoặc bỏ ảnh; loại ảnh trùng và tăng phiên bản. |
| 3 | wouldBeEmpty(changes): boolean | public | - | Kiểm tra trước khi sửa. Nếu bỏ hết ảnh, ProposalService trả EMPTY_SELECTION, giữ phiên bản hiện tại và cho chọn thêm ảnh hoặc chuyển U021. |
| 4 | describeChanges(): String | public | - | Tên album, số ảnh và danh sách ảnh sẽ thêm. |

:::

#### 3.3.14. Lớp ProposalService

Lớp dịch vụ quản lý vòng đời đề xuất: tạo, sửa, hủy, xác nhận, thực thi và tra cứu kết quả. Là nơi duy nhất chuyển đề xuất đã xác nhận thành thao tác thay đổi dữ liệu.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | proposalRepository | private | Not Null | Đọc, lưu đề xuất. |
| 2 | albumService: AlbumService | private | Not Null | Kiểm tra lại và thực thi thao tác album. |
| 3 | idempotencyGuard: IdempotencyGuard | private | Not Null | Trả yêu cầu chính thức khi xác nhận được gửi lại. |
| 4 | photoService: PhotoService | private | Not Null | Đọc, đổi tên và xóa ảnh đã được duyệt; không tự truy cập Storage. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | createAlbumProposal(conversation, name, photoIds): CreateAlbumProposal | public | Hội thoại thuộc tài khoản | Tạo đề xuất phiên bản 1; đề xuất đang chờ trước đó hết hiệu lực. |
| 2 | editProposal(ownerId, proposalId, expectedVersion, changes): ActionProposal | public | Đề xuất đang chờ | Kiểm tra chủ sở hữu và expectedVersion trước khi sửa; chỉ thay bản đang chờ. Ghi thay đổi, tăng phiên bản và hạn dùng nguyên tử; cập nhật đồng thời sai phiên bản bị từ chối. Thay đổi làm CreateAlbumProposal rỗng trả EMPTY_SELECTION, không lưu phiên bản mới. |
| 3 | confirm(ownerId, proposalId, version, requestId): ExecutionResult | public | Xác nhận mới cần isConfirmable(); gửi lại được đọc kết quả cũ | Tra yêu cầu cũ trước, đối chiếu đầu vào và khóa duy nhất theo chủ sở hữu/đề xuất/phiên bản. Chỉ xác nhận mới mới kiểm tra isConfirmable(), khóa phiên bản và thực thi đúng service. Thay nội dung phải duyệt lại; gửi trùng trả yêu cầu chính thức. |
| 4 | cancel(ownerId, proposalId, expectedVersion): void | public | Đúng chủ, phiên bản và đang chờ | Hủy nguyên tử; không hủy lại một tác vụ đã thực hiện. |
| 5 | getResult(ownerId, requestId): ExecutionResult | public | Yêu cầu thuộc tài khoản | Kiểm tra quyền yêu cầu rồi trả trạng thái/kết quả đã lưu, không thực hiện lại. Chỉ trả dữ liệu của ownerId đang đăng nhập. |
| 6 | retryIncomplete(ownerId, requestId): ExecutionResult | public | Yêu cầu gốc thuộc tài khoản và RequestRecord.canResume() là true | Dùng nội dung đã xác nhận và resultRef. Đổi tên ảnh và xóa ảnh chuyển cho PhotoService.resumeIncomplete(); tạo album, đổi tên album, thêm/gỡ ảnh và xóa album chuyển cho AlbumService.resumeIncomplete(). Chỉ thực hiện phần chưa xong, không tạo album thứ hai. |
| 7 | createProposal(ownerId, conversationId, kind, payload): ActionProposal | public | Đã xác định đúng đối tượng và tác động | Lập CreateEmptyAlbumProposal, RenameProposal, AlbumPhotosProposal hoặc DeleteProposal; chỉ trả đề xuất để duyệt, chưa ghi nghiệp vụ. |

:::

#### 3.3.15. Lớp RequestRecord

Lớp thực thể lưu trạng thái của từng mã yêu cầu do ứng dụng tạo. Dùng để trả kết quả cũ khi gửi trùng, kiểm tra kết quả sau mất kết nối và báo lại phần không thực hiện được.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | requestId: UUID | private | Cùng ownerId tạo khóa, Not Null | Mã yêu cầu giữ nguyên khi gửi lại; không coi mã của tài khoản khác là cùng yêu cầu. |
| 2 | ownerId: UUID | private | Not Null | Tài khoản gửi yêu cầu. |
| 3 | requestType: RequestType | private | Not Null | Tìm ảnh, gửi tin nhắn, tải ảnh, tạo album, thêm ảnh..., khớp loại thao tác trong input. |
| 4 | status: RequestStatus | private | Not Null | Đang xử lý, thành công, thất bại hoặc một phần. |
| 5 | resultType: ResultType; resultRef: UUID | private | Cùng có giá trị hoặc cùng rỗng; đã ghi thì không đổi | Loại và mã kết quả: search_id, album_id hoặc message_id; giữ lại dù đối tượng bị xóa. |
| 6 | items: List\<OperationItemResult\>; errorCode: String | private | Đúng một mục cho mỗi đối tượng trong input, giữ thứ tự; errorCode có thể rỗng | Tiến độ từng mục gồm targetId, trạng thái (chờ, thành công, lỗi, không khả dụng), mã lỗi và canRetry; errorCode ghi lỗi ở bước chung như tạo album. |
| 7 | createdAt, updatedAt: DateTime | private | Not Null | Thời điểm tạo và cập nhật. |
| 8 | input: OperationInput; inputHash: String | private | Not Null; không chứa bí mật xác thực | Loại thao tác, đối tượng có thứ tự và tham số đã xác nhận; inputHash dùng phát hiện cùng mã nhưng đầu vào khác. |
| 9 | proposalId: UUID; proposalVersion: int | private | Có thể rỗng; duy nhất khi cùng ownerId, proposalId và version | Một phiên bản xác nhận không được thực hiện lại bằng requestId mới. |
| 10 | conversationId: UUID | private | Có thể rỗng; chuyển rỗng khi hội thoại được dọn | Hội thoại liên quan; yêu cầu vẫn tra cứu được sau khi xóa hội thoại. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | markSucceeded(resultType, resultRef): void | public | Đang xử lý; mọi mục thành công | Ghi thành công và mã kết quả. |
| 2 | markPartial(items): void | public | Đang xử lý | Ghi tiến độ và lỗi từng mục; chỉ mục canRetry được tiếp tục, không mất resultRef hoặc các mục đã thành công. |
| 3 | markFailed(reason): void | public | Đang xử lý | Ghi lỗi và tiến độ thực tế. Chỉ dùng FAILED toàn bộ khi chưa ghi nghiệp vụ; nếu đã có album hoặc mục thành công thì dùng PARTIAL. Lỗi ở bước chung ghi vào errorCode. Gửi lại để tra cứu không tự chạy lại; tiếp tục qua retryIncomplete(). |
| 4 | canResume(): boolean | public | - | True khi trạng thái là FAILED hoặc PARTIAL và có phần còn làm được: còn mục canRetry, hoặc chưa có resultRef do lỗi bước chung tạm thời (errorCode không phải lỗi cần xác nhận lại như tên trùng, mất quyền). Nhờ vậy thao tác không có mục như U021 vẫn thử lại được bằng cùng yêu cầu. |

:::

#### 3.3.16. Các lớp hỗ trợ

<!-- Nếu giảng viên yêu cầu mỗi lớp một bảng đặc tả đầy đủ, tách từng dòng dưới đây thành một mục theo khung 3.3.1. -->

::: {.spec-table .class-list}

| Lớp | Nhóm | Trách nhiệm và phương thức chính | Use Case liên quan |
|---|---|---|---|
| SearchController, AgentController | Tìm kiếm, Tác nhân | Nhận yêu cầu, xác thực, chống lặp theo chủ sở hữu rồi giới hạn lượt mới trước khi chuyển cho lớp dịch vụ. | U016–U024 |
| RateLimiter | Dùng chung | acquire(ownerId): Permit và release(permit): chỉ đếm yêu cầu mới sau chống lặp; tối đa 10 yêu cầu mới/phút và một yêu cầu đang chạy/tài khoản, dùng chung tìm trực tiếp và lượt hội thoại. Tìm nội bộ qua ToolGateway dùng permit của lượt hội thoại, không tính thêm. Mọi nhánh kết thúc, lỗi hoặc hết thời gian đều release. Giá trị là cấu hình. | U016–U019 |
| IdempotencyGuard | Dùng chung | begin(ownerId, requestId, input): nhận quyền xử lý nguyên tử; cùng mã/cùng đầu vào trả trạng thái, khác đầu vào bị từ chối. Khóa thêm theo proposalId/version và ghi tiến độ cùng nghiệp vụ để tránh hai xác nhận đồng thời. | U006, U010–U014, U016–U024 |
| AndroidSessionManager | Android | logoutLocal(): xóa token và cache theo tài khoản, dừng SSE, hủy yêu cầu hiển thị; hoạt động khi mất mạng. Đổi tài khoản không dùng cache của tài khoản cũ. | U002, U004 |
| SearchViewModel | Android | Giữ activeRequestId, điều kiện và trạng thái tải/lỗi; phản hồi cũ không ghi đè lượt mới. Lỗi lưu lịch sử giữ kết quả và chỉ thử lưu lại, không tìm lại. | U016 |
| ConversationViewModel | Android | Giữ conversationId, proposalId, version đang xem, requestId và trạng thái theo dõi; phản hồi cuộc đã xóa không khôi phục cuộc đó. | U017–U024 |
| StorageGateway | Lưu trữ | put(), read(), delete(), sign(): truy cập Storage riêng tư bằng khóa tệp. Không lưu URL có thời hạn như dữ liệu bền vững. | U005–U010 |
| StoragePlan, StorageUsage | Thư viện | Gói có planId, tên và limitBytes; kết quả dung lượng gồm usedBytes, remainingBytes, limitBytes, photoCount. | U006, U015 |
| UploadResult, UploadItem | Thư viện | itemId ổn định, tên đã lưu, photoId, trạng thái và lý do lỗi từng tệp; phân biệt lưu tệp thành công với xử lý nền. | U006 |
| ExecutionResult, OperationItemResult | Dùng chung | requestId, resultRef, trạng thái; từng đối tượng có targetId, trạng thái, lỗi và canRetry. Kết quả lưu bền vững để tra cứu hoặc tiếp tục phần chưa xong. | U010–U014, U018, U021–U024 |
| BackendAuthAdapter | Tài khoản | Hiện thực AuthGateway bằng login_credentials, email_verifications, sessions; dùng thư viện Argon2id và xác minh Google, không tự viết thuật toán mật mã. | U001–U005 |
| GoogleIdTokenVerifier | Tài khoản | verify(idToken): xác minh chữ ký/issuer/audience/expiry theo thư viện Google, trả googleSub và email để đối chiếu; email không thay thế định danh sub. | U002, U005 |
| LoginCredential, VerificationChallenge, Session, RefreshToken | Tài khoản | Credential giữ userId, passwordHash tùy chọn và googleSub duy nhất. Challenge giữ email/purpose, requestId, HMAC mã, hạn dùng, số lần thử, lần gửi gần nhất, dữ liệu chờ theo purpose (đăng ký: tên và passwordHash; liên kết Google: googleSub đã xác minh) và trạng thái vô hiệu. Session giữ userId, hash access token, hạn access token, hạn phiên và trạng thái thu hồi. RefreshToken giữ sessionId, hash token, hạn dùng và usedAt để phát hiện dùng lại. | U001–U005 |
| PhotoUrlSigner | Dùng chung | sign(ownerId, photoId): kiểm tra quyền rồi cấp URL có thời hạn; không lưu URL. | U016, U019 |
| SearchMatcher | Tìm kiếm | Lớp trừu tượng. match(ownerId, criteria, queryVector): chấm điểm theo mã ảnh, chỉ trên ảnh đã xử lý thành công cho luồng đó. | U016 |
| VectorMatcher | Tìm kiếm | Kế thừa SearchMatcher. So sánh cosine giữa vector truy vấn và vector ảnh cùng checkpoint; giữ ảnh có độ tương đồng từ minVectorScore (mặc định 0,20) trở lên. | U016 |
| OcrMatcher | Tìm kiếm | Kế thừa SearchMatcher. Đối chiếu văn bản OCR đã chuẩn hóa, hỗ trợ gõ không dấu. | U016 |
| MetadataFilter | Tìm kiếm | Kế thừa SearchMatcher. Lọc thời gian, tỉnh/thành; ảnh thiếu dữ liệu không đạt bộ lọc. Là điều kiện bắt buộc, không tham gia chấm điểm. | U016 |
| QueryTranslator | Tìm kiếm | Giữ llmGateway: LlmGateway. translate(text): dịch riêng mô tả sang tiếng Anh qua translateDescription(); bỏ qua nếu đã là tiếng Anh. Không dịch OCR/địa phương/bộ lọc, không nạp mô hình dịch cục bộ. | U016 |
| TextEncoder | Tìm kiếm | Giữ modelClient: ModelServiceClient. countTokens(text) gọi countTextTokens(); encode(text) gọi encodeText() và trả vector 1.024 chiều sau kiểm tra tên/phiên bản. Không nạp trọng số trong API. | U016 |
| ImageEncoder | Thư viện | Giữ modelClient: ModelServiceClient. encode(imageBytes): EncodingResult gọi encodeImage() của cùng dịch vụ với TextEncoder; Worker chỉ đọc và gửi byte ảnh, không nạp PE-Core. | U006 |
| ModelServiceClient | Dùng chung | Giữ serviceUrl và timeout từ cấu hình; countTextTokens(text): int, encodeText(text): EncodingResult, encodeImage(imageBytes): EncodingResult. Gọi HTTP loopback đến dịch vụ mô hình dùng chung, kiểm tra phản hồi và trả ProcessingError khi lỗi; không tự suy luận tại API/Worker. | U006, U016–U018 |
| EncodingResult, ProcessingError | Giá trị tích hợp | EncodingResult gồm vector 1.024 chiều, modelName và modelVersion. ProcessingError gồm code, reason và retryable; lỗi MODEL_OUT_OF_MEMORY, tệp hỏng hoặc thiếu quyền không tự thử lại. Không dùng kết quả sai cấu trúc/checkpoint. | U006, U016–U018 |
| ResultRanker | Tìm kiếm | rank(lists, criteria): gộp các danh sách bằng Reciprocal Rank Fusion (k = 60) và giữ tối đa 100 ảnh; chỉ lọc thì xếp mới đến cũ (mục 3.2.5). | U016 |
| SearchResult | Tìm kiếm | Kết quả một lượt: trạng thái, danh sách ảnh và điểm, số ảnh chưa xử lý, nguồn bị lỗi. Phân biệt không có ảnh với lỗi. | U016–U018 |
| SearchHistoryService | Tìm kiếm | save(), list(), delete(): giữ tối đa 10 lượt; chỉ xóa mục cũ nhất sau khi lưu lượt mới thành công. | U016 |
| ContextBuilder | Tác nhân | build(state, text, recentMessages): ưu tiên trạng thái và câu mới, rồi thêm các tin nhắn gần nhất; tối đa 4.000 token và 10 tin nhắn. | U017, U019 |
| ConversationService | Tác nhân | list(ownerId), open(ownerId, conversationId), delete(ownerId, conversationIds): xem, mở và xóa hội thoại sau xác nhận. Chụp danh sách conversationId được xác nhận, đánh dấu xóa trước để phản hồi đến muộn không khôi phục cuộc; hủy đề xuất còn chờ và dọn tin nhắn/trạng thái/kết quả. Tác vụ ghi đã xác nhận có thể hoàn tất nhưng không ghi lại cuộc đã xóa. Giữ RequestRecord đủ để tra kết quả/chống lặp; không xóa ảnh hoặc album. | U019 |
| ParsedIntent | Tác nhân | Kết quả của IntentParser: loại tác vụ, điều kiện thay đổi, tham chiếu, thông tin thiếu, cờ ngoài phạm vi. | U017–U024 |
| LlmIntentParser | Tác nhân | Giữ llmGateway: LlmGateway; hiện thực parse(context) qua parseIntent(), kiểm tra kết quả để tạo ParsedIntent. Không tự gọi SDK nhà cung cấp hoặc thực thi công cụ. | U017–U024 |
| LlmGateway | Dùng chung | parseIntent(context): ParsedIntent, translateDescription(text): String. Quản lý lời gọi HTTPS đến nhà cung cấp LLM cho hai tác vụ, timeout và kiểm tra cấu trúc phản hồi. Dùng OPENAI_API_KEY, LLM_MODEL, TRANSLATION_MODEL và cấu hình reasoning phía Backend; lỗi không trở thành ý định hoặc bản dịch hợp lệ. Không nhận ảnh gốc, thông tin xác thực hay quyền thực thi nghiệp vụ. | U016–U024 |
| ToolGateway | Tác nhân | invoke(tool, ownerId, args): chỉ gọi chức năng trong danh sách cấp phép (allowedTools), luôn dùng tài khoản hiện tại, không truy cập trực tiếp cơ sở dữ liệu. | U017–U024 |
| AlbumPhoto | Thư viện | Quan hệ ảnh–album: albumId, photoId, addedAt; cặp (albumId, photoId) không lặp. | U013, U018, U023 |
| ImageJobMaintenance | Thư viện (vận hành) | requeueFailed(photoId, jobType): ImageJob. Lệnh phía máy chủ do người vận hành chạy sau khi xử lý nguyên nhân lỗi (ví dụ thiếu VRAM); không có API cho Android. Dưới khóa ảnh rồi job, kiểm tra ảnh ACTIVE và bước đang FAILED, tạo job mới với attemptCount = 0, nextAttemptAt = giờ DB và đưa trạng thái bước về chờ trong cùng giao dịch. Giữ job cũ làm lịch sử và kết quả các bước đã thành công. | U006 |
| CreateEmptyAlbumProposal, RenameProposal, AlbumPhotosProposal, DeleteProposal | Tác nhân | Kế thừa ActionProposal; phạm vi, dữ liệu trước thay đổi và phiên bản xác nhận được đặc tả tại §3.3.26–§3.3.29. | U021–U024 |

:::

#### 3.3.17. Lớp User

Thực thể hồ sơ ứng dụng và chủ sở hữu dữ liệu (U001–U005). Danh tính được xác thực bởi AuthGateway và ánh xạ trực tiếp tới userId; User không lưu mật khẩu, mã xác minh hay token.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | userId: UUID | private | Khóa, Not Null | Mã chủ sở hữu thống nhất cho mọi cách đăng nhập đã liên kết; AuthPrincipal.userId ánh xạ trực tiếp vào mã này, không có authSubject riêng. |
| 2 | email, displayName: String | private | Not Null; email tối đa 254 ký tự; displayName 1–100 ký tự sau trim | Email duy nhất; tên bỏ khoảng trắng đầu cuối, không rỗng. Email không được đổi qua cập nhật hồ sơ. |
| 3 | avatarKey: String | private | Có thể rỗng | Khóa tệp ảnh đại diện riêng tư; không lưu URL có thời hạn. |
| 4 | planId: UUID; usedBytes: long | private | Not Null; usedBytes ≥ 0 | Gói dung lượng và số byte của ảnh đã lưu hoàn tất. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | updateProfile(displayName, avatarKey): void | public | Tên hợp lệ | Chỉ thay tên và ảnh đại diện; không sửa hồ sơ Google hay email đăng nhập. |
| 2 | belongsTo(principalUserId): boolean | public | Danh tính đã xác minh | Đối chiếu userId của hồ sơ với mã chủ thể do Backend xác thực, không tin userId do ứng dụng tự khai. |

:::



#### 3.3.18. Lớp AuthService

Điều phối đăng ký, đăng nhập, khôi phục, liên kết danh tính và mật khẩu (U001–U005). AuthGateway tách nghiệp vụ khỏi cơ chế xác thực; BackendAuthAdapter quản lý xác thực ứng dụng và dùng GoogleIdTokenVerifier cho Google. Supabase phục vụ PostgreSQL/Storage; không dùng Supabase Auth trong phương án này. Backend kiểm tra phiên và quyền cho mọi API nghiệp vụ.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | authGateway: AuthGateway | private | Not Null | Đi qua BackendAuthAdapter: băm mật khẩu, xác minh Google, quản lý challenge và phiên của ứng dụng; chỉ có một nguồn dữ liệu xác thực. |
| 2 | userRepository, quotaService | private | Not Null | Khởi tạo hoặc lấy lại đúng hồ sơ và hạn mức; thao tác khởi tạo có thể gửi lại an toàn. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | register(input): VerificationChallenge | public | Tên hợp lệ; email đúng dạng; mật khẩu ≥ 8 ký tự, có hoa, thường, số và xác nhận khớp | Băm mật khẩu trước và giữ pendingRegistration gồm tên, email và passwordHash trong challenge ngắn hạn; không giữ mật khẩu thô. Chỉ tạo tài khoản sau xác minh; gửi lại mã vô hiệu mã trước, hủy/hết hạn dọn dữ liệu chờ. |
| 2 | verifyRegistration(challengeId, code): AuthResult | public | Mã đúng email/mục đích, còn hạn, chưa dùng | Hoàn tất xác minh rồi bảo đảm đúng một hồ sơ và thư viện; lỗi khởi tạo được báo và có thể tiếp tục an toàn. |
| 3 | loginEmail(email, password): AuthResult | public | Dữ liệu hợp lệ | Lỗi chung Email hoặc mật khẩu không đúng; không ghi bí mật vào log. |
| 4 | loginGoogle(identityProof): AuthResult | public | Bằng chứng Google được xác minh qua AuthGateway | Danh tính đã liên kết dùng cùng userId. Email trùng chưa liên kết trả LINK_REQUIRED kèm linkChallengeId và email đã che một phần, chưa cấp phiên; không tự gộp chỉ theo email. |
| 5 | linkIdentity(linkChallengeId, password): AuthResult | public | Challenge liên kết còn hạn, chưa dùng và chưa quá 5 lần nhập sai | Kiểm tra mật khẩu của tài khoản hiện có. Đúng thì ghi google_sub cho userId của challenge trong một giao dịch, đánh dấu challenge đã dùng rồi cấp phiên. Sai thì tăng số lần thử. Hủy hoặc hết hạn không tạo hồ sơ, thư viện hoặc phiên mới. |
| 6 | requestPasswordReset(email), resetPassword(challengeId, code, newPassword): AuthResult | public | Tài khoản có mật khẩu; mã đúng mục đích, một lần | Chỉ thay mật khẩu sau xác minh và kiểm tra hợp lệ; lỗi giữ mật khẩu cũ. Thành công thì thu hồi mọi phiên của tài khoản trong cùng giao dịch. Thiết lập mật khẩu cho tài khoản Google dùng challenge riêng của U005. |
| 7 | changePassword(ownerId, sessionId, currentPassword, newPassword): AuthResult | public | Phiên hiện tại hợp lệ; mật khẩu hiện tại đúng; mật khẩu mới hợp lệ | Cập nhật password_hash trong login_credentials, giữ sessionId đang thao tác và thu hồi các phiên khác trong cùng giao dịch (§5.2.5); không thay mật khẩu Google. |
| 8 | logout(session): void | public | Phiên hiện tại | Thu hồi phiên ứng dụng trong sessions; AndroidSessionManager luôn xóa phiên và dữ liệu cá nhân trên thiết bị kể cả khi mất mạng. |
| 9 | setInitialPassword(ownerId, sessionId, challengeId, code, newPassword): AuthResult | public | Chủ tài khoản Google đã đăng nhập; mã thiết lập gửi đúng email của tài khoản | Xác minh mã và mật khẩu mới trước khi gọi AuthGateway.setPassword(); chỉ thêm phương thức mật khẩu vào cùng tài khoản, giữ phiên đang thao tác và thu hồi các phiên khác. |
| 10 | refreshSession(refreshToken): AuthResult | public | Refresh token chưa dùng, chưa hết hạn; phiên chưa thu hồi | Gọi AuthGateway.rotateRefreshToken(): đánh dấu token cũ đã dùng, cấp refresh token và access token mới trong một giao dịch, giữ sessionId và hạn phiên. Token đã dùng bị gửi lại thì thu hồi phiên và trả lỗi phiên kết thúc. |

:::


#### 3.3.19. Lớp AuthGateway

Giao diện xác thực ứng dụng, hiện thực bởi BackendAuthAdapter. Adapter dùng các repository của login_credentials, email_verifications và sessions; mật khẩu được băm bằng thư viện Argon2id. GoogleIdTokenVerifier kiểm tra chữ ký, issuer, audience và hạn dùng, dùng sub làm định danh Google. Trùng email chỉ tạo trạng thái cần liên kết, chưa cấp phiên hoặc gắn google_sub cho đến khi người dùng chứng minh quyền tài khoản hiện có.

- **Kế thừa từ:** Giao diện (interface).

Giao diện không giữ trạng thái. Adapter và thư viện xác minh chạy trên máy chủ; bí mật băm/mã xác minh, khóa gửi email và token không được đưa vào LLM hoặc nhật ký.

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | verifySession(bearerToken): AuthPrincipal | public | Token phiên còn hiệu lực, chưa thu hồi | Băm bearer token, tìm phiên hợp lệ và trả AuthPrincipal gồm userId/sessionId; kiểm tra quyền bằng userId. |
| 2 | beginChallenge(email, purpose, requestId), verifyChallenge(id, code): VerifiedChallenge | public | Mã gắn email, mục đích và requestId; gửi lại giữ requestId | Phân biệt đăng ký, khôi phục, thiết lập mật khẩu và liên kết Google; mã cũ vô hiệu khi gửi mã mới. Challenge liên kết Google không gửi mã email, chỉ giữ userId, google_sub và số lần nhập sai mật khẩu. |
| 3 | signInEmail(), verifyGoogle(), linkIdentity(): AuthResult | public | Theo hợp đồng AuthService | Backend đối chiếu password_hash; Google được xác minh bằng thư viện, tra google_sub trước rồi mới xét email; bước liên kết kiểm tra mật khẩu của tài khoản hiện có theo challenge liên kết. |
| 4 | setPassword(), revokeSession(): AuthResult | public | Bằng chứng phù hợp thao tác | Cập nhật hash mật khẩu hoặc thu hồi phiên nguyên tử; setPassword() nhận phiên cần giữ (nếu có) và thu hồi các phiên còn lại cùng giao dịch. Token phiên chỉ lưu dạng hash. Không lưu raw token vào RequestRecord. |
| 5 | rotateRefreshToken(refreshToken): SessionTokens | public | Khóa phiên và token cũ; kiểm tra hạn, thu hồi và usedAt | Ghi usedAt, tạo RefreshToken mới và thay hash access token trong một giao dịch; chỉ trả token mới sau khi lưu thành công. Hai yêu cầu dùng cùng token không cùng thành công. |

:::


#### 3.3.20. Lớp UserService

Đọc và cập nhật hồ sơ ứng dụng theo U005. Không đổi email đăng nhập hoặc hồ sơ Google.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | userRepository, storageGateway | private | Not Null | Lưu hồ sơ và ảnh đại diện. |
| 2 | authService: AuthService | private | Not Null | Chuyển các yêu cầu thiết lập/đổi mật khẩu sang luồng xác thực lại. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | getProfile(ownerId): UserProfile | public | Phiên hợp lệ | Chỉ trả hồ sơ của tài khoản hiện tại. |
| 2 | updateDisplayName(ownerId, name): UserProfile | public | Tên sau trim không rỗng | Chỉ trả tên mới khi đã lưu; hủy hoặc lỗi giữ tên cũ. |
| 3 | updateAvatar(ownerId, file, requestId): UserProfile | public | Tệp PNG/JPG/JPEG mở được | Lưu tệp mới trước, cập nhật khóa hồ sơ rồi thu hồi tệp cũ; lỗi ghi hồ sơ dọn tệp mới và giữ khóa cũ. |

:::


#### 3.3.21. Lớp PhotoService

Nghiệp vụ thư viện ảnh dùng chung cho giao diện và tác nhân (U007–U010, U020, U022, U024).

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | photoRepository, albumRepository, jobRepository | private | Not Null | Đọc, ghi ảnh, liên kết và công việc nền trong phạm vi ownerId. |
| 2 | storageGateway, quotaService, idempotencyGuard | private | Not Null | Quản lý tệp, dung lượng và tiến độ thao tác có thể gửi lại. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | list(ownerId, filter, page): PhotoPage | public | Có phân trang | Danh sách thư viện hoặc yêu thích; không tải toàn bộ ảnh gốc. |
| 2 | getDetail(ownerId, photoId): PhotoDetail | public | Kiểm tra lại chủ sở hữu | Trả tên, kích thước, ngày tải lên, ngày chụp/GPS nếu có. Thiếu metadata ghi chưa có thông tin, không thay bằng ngày tải lên. |
| 3 | listMemories(ownerId, localDate, page): PhotoPage | public | Mốc 1, 2, 5, 10 năm | Đối chiếu cùng ngày/tháng theo UTC+7, bỏ ảnh thiếu ngày chụp; không tự dùng ngày tải lên. |
| 4 | setFavorite(ownerId, photoId, value, requestId): Photo | public | Ảnh thuộc tài khoản | Ghi trạng thái đích thay vì lệnh đảo; gửi lại không đảo hai lần. Không đổi dung lượng. |
| 5 | rename(ownerId, photoId, name, requestId): Photo | public | Trim, không rỗng, không trùng ảnh khác; tối đa 255 ký tự | Chỉ đổi tên hiển thị, không đổi storageKey, OCR, embedding hoặc liên kết album. |
| 6 | delete(ownerId, photoIds, requestId): ExecutionResult | public | Đúng danh sách đã xác nhận | Trong một giao dịch: đặt lifecycle = DELETING, deletionRequestId, deleteProgress và chuyển các ImageJob còn hoạt động sang FAILED với PHOTO_DELETING, retryable=false. Sau đó xóa tệp gốc/thumbnail, rồi xóa bản ghi ảnh, liên kết và trừ quota đúng một lần. Ghi tiến độ để tiếp tục bước còn lỗi; chỉ báo xong khi tất cả bước đã xong. |
| 7 | resumeIncomplete(ownerId, requestId): ExecutionResult | public | Yêu cầu xóa hoặc đổi tên ảnh thuộc tài khoản và RequestRecord.canResume() là true | Dùng cho nút thử lại của U010 và được ProposalService.retryIncomplete() gọi cho U022 (ảnh), U024 (ảnh). Khóa yêu cầu gốc. Với xóa: xử lý cả ảnh còn ACTIVE do bước đánh dấu xóa bị lỗi và ảnh đã DELETING theo quy tắc bên dưới; không trừ quota lặp. Với đổi tên: ảnh đã xóa thì mục không khả dụng và kết thúc; tên hiện tại bằng newName đã xác nhận thì ghi thành công; bằng oldName đã xác nhận thì đổi; khác cả hai, tên mới bị trùng hoặc không hợp lệ thì trả cần xác nhận lại (U022 kịch bản 4b). |
| 8 | regenerateThumbnail(ownerId, photoId): void | public | Ảnh ACTIVE, thumbnailKey rỗng | Tạo lại ảnh thu nhỏ từ ảnh gốc trong thread pool có giới hạn. Chỉ ghi thumbnailKey khi ảnh còn ACTIVE và thumbnailKey vẫn rỗng; nếu không ghi được thì xóa tệp vừa tạo. Không đổi quota; lỗi giữ ô thay thế để lần mở sau thử lại. |

:::


**Tiếp tục yêu cầu xóa ảnh.** Dùng đúng requestId và đầu vào đã xác nhận; chỉ xử lý phần chưa thành công. Khóa yêu cầu rồi ảnh, và job nếu cần, theo cùng thứ tự với delete(). Đọc lại quyền, trạng thái ảnh và phạm vi/tác động đã xác nhận trước khi ghi:

- Ảnh còn ACTIVE, chưa gắn yêu cầu xóa: nếu quyền và phạm vi vẫn hợp lệ, thực hiện lại giao dịch đánh dấu xóa của delete(): đặt DELETING, deletionRequestId là yêu cầu gốc, khởi tạo deleteProgress và dừng các job còn hoạt động. Ghi trạng thái yêu cầu đang xử lý cùng giao dịch. Nếu giao dịch lỗi, giữ nguyên ảnh và ghi lỗi tạm thời để vẫn thử lại được.
- Ảnh đã DELETING bởi chính yêu cầu này: dùng lại deleteProgress, không khởi tạo lại hoặc chạy lại bước đã thành công. Nếu ảnh thuộc yêu cầu xóa khác, báo đang được xóa bởi yêu cầu khác, không thay deletionRequestId hoặc tiếp quản tiến độ.
- Ảnh không còn tồn tại: ghi mục đã xóa/không khả dụng, không trừ quota lần nữa. Nếu quyền hoặc phạm vi/tác động đã thay đổi, trả cần xác nhận lại, không tự đổi đầu vào hoặc xóa theo nội dung cũ.

Sau khi giao dịch đánh dấu xóa đã hoàn tất, tiếp tục dọn tệp và hoàn tất dữ liệu/quota như delete(); không giữ khóa DB trong lúc gọi Storage. Kết quả từng mục và tiến độ được ghi nguyên tử với bước nghiệp vụ tương ứng; giữ nguyên các mục đã thành công.

#### 3.3.22. Lớp UploadService

Điều phối U006 theo từng tệp, dùng mã mục tải ổn định trong mã yêu cầu. Một tệp lỗi không làm mất các ảnh đã lưu.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | storageGateway, photoRepository, jobRepository | private | Not Null | Lưu tệp, thông tin ảnh và tạo việc xử lý nền. |
| 2 | quotaService, idempotencyGuard | private | Not Null | Giữ chỗ dung lượng và tránh lưu lặp khi mất kết nối. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | validateFiles(ownerId, files): UploadPlan | public | Quyền truy cập tệp đã được Android cấp | Backend kiểm tra nội dung mở được, PNG/JPG/JPEG và kích thước; ảnh trùng tên được thêm (1), (2)… trước phần mở rộng, không ghi đè. |
| 2 | upload(ownerId, requestId, items): UploadResult | public | Mỗi itemId ổn định, đầu vào không đổi khi gửi lại | Backend tạo thumbnail khi chuẩn bị tệp, lưu tệp gốc/thumbnail trong Storage riêng tư; sau khi tệp gốc lưu thành công, ghi Photo, chuyển quota giữ chỗ sang đã dùng và tạo ImageJob trong một giao dịch DB. Lỗi thumbnail không làm hỏng việc lưu ảnh: thumbnailKey để rỗng, Android hiển thị ô thay thế và PhotoService.regenerateThumbnail() tạo lại sau; lỗi lưu ảnh gốc/DB phải dọn tệp tạm và hoàn trả giữ chỗ. Worker phân tích chỉ đọc tệp. |
| 3 | retryFailed(ownerId, requestId, itemIds): UploadResult | public | Chỉ các mục chưa lưu thành công | Tra kết quả trước; giữ photoId/tệp của mục đã xong, không tải lại hoặc cộng dung lượng lần nữa. |
| 4 | getResult(ownerId, requestId): UploadResult | public | Yêu cầu thuộc tài khoản | Trả tiến độ và lỗi riêng mỗi tệp, phân biệt đã lưu với đang phân tích. |

:::


#### 3.3.23. Lớp StorageQuotaService

Quản lý hạn mức theo byte của tệp ảnh gốc đã lưu cho U006, U010 và U015. Thumbnail và ảnh đại diện là dữ liệu dẫn xuất/hồ sơ, không cộng vào usedBytes của thư viện; chi phí lưu trữ thực tế có thể lớn hơn số hiển thị. Album chỉ chứa liên kết nên thêm/gỡ hoặc xóa album không đổi dung lượng.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | quotaRepository | private | Not Null | Số byte đã dùng và các giữ chỗ đang hiệu lực theo chủ sở hữu. |
| 2 | planRepository | private | Not Null | Giới hạn gói, cấu hình riêng; không có thanh toán trực tuyến. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | getUsage(ownerId): StorageUsage | public | Phiên hợp lệ | Trả usedBytes, remainingBytes, limitBytes và số ảnh đã lưu; giữ chỗ đang tải không được báo là ảnh đã lưu. |
| 2 | reserve(ownerId, itemId, bytes): Reservation | public | bytes > 0; used + reserved + bytes ≤ limit | Kiểm tra và giữ chỗ nguyên tử theo tài khoản; hai lượt tải đồng thời không vượt quota. |
| 3 | commitReservation(ownerId, itemId, photoId): void | public | Tệp và bản ghi ảnh đã lưu | Chuyển giữ chỗ sang usedBytes cùng giao dịch lưu Photo, đúng một lần theo itemId. |
| 4 | releaseReservation(ownerId, itemId), releaseDeletedPhoto(ownerId, photoId): void | public | Đã ghi nhận thất bại hoặc đã xóa tệp thành công | Hoàn trả giữ chỗ khi lỗi tải; chỉ trừ dung lượng ảnh khi đã xóa hoàn tất, không trừ lặp khi gửi lại. |

:::


#### 3.3.24. Lớp ImageJob

Thực thể công việc xử lý một bước metadata, OCR hoặc embedding của một ảnh đã lưu.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | jobId, photoId: UUID; jobType: ProcessingType | private | Not Null | Loại bước; không tạo hai công việc đang hoạt động cho cùng ảnh và bước. |
| 2 | status: ProcessingStatus; attemptCount: int | private | Not Null; 0 ≤ attemptCount ≤ MAX_JOB_ATTEMPTS (3) | Chờ, đang xử lý, thành công hoặc thất bại. attemptCount đếm số lần claim của job này, gồm lần đầu. MAX_JOB_ATTEMPTS là cấu hình chung, không lưu riêng từng job. |
| 3 | leaseToken: UUID; leaseUntil, heartbeatAt: DateTime | private | Có giá trị khi đang xử lý; rỗng khi không giữ lease; leaseUntil = heartbeatAt + 120 giây | Token mới cho mỗi lần nhận việc, lưu bền vững cùng lần heartbeat gần nhất và hạn lease theo đồng hồ DB; không tái sử dụng token cũ. |
| 4 | lastError: String | private | Có thể rỗng | Mô tả lỗi của lần xử lý được chấp nhận gần nhất; worker mất lease không được ghi đè. |
| 5 | nextAttemptAt: DateTime | private | Có giá trị khi chờ; rỗng khi đang chạy hoặc kết thúc | Mốc sớm nhất được nhận việc theo giờ DB, gồm cả thời gian chờ thử lại; ban đầu là thời điểm tạo việc. |
| 6 | errorCode: String; retryable: boolean | private | Mã có thể rỗng; retryable mặc định false | Mã lỗi và phân loại của lần lỗi gần nhất. Thiếu VRAM dùng MODEL_OUT_OF_MEMORY với retryable=false; ảnh bị xóa dùng PHOTO_DELETING với retryable=false. |
| 7 | createdAt, updatedAt: DateTime | private | Not Null | Thời điểm tạo và lần đổi trạng thái gần nhất. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | claim(): UUID [0..1] | public | Ảnh ACTIVE; job chờ; nextAttemptAt ≤ giờ DB; attemptCount < MAX_JOB_ATTEMPTS | Nhận việc nguyên tử: sinh/lưu token mới, tăng attemptCount, xóa nextAttemptAt, đặt đang xử lý, heartbeatAt = giờ DB và leaseUntil = heartbeatAt + 120 giây. Trả token; không nhận được thì trả rỗng. Job hết lease phải qua recoverExpiredLeases() trước. |
| 2 | heartbeat(leaseToken): boolean | public | Token khớp DB; job đang xử lý; leaseUntil > giờ DB; ảnh ACTIVE | Ghi heartbeatAt = giờ DB và gia hạn leaseUntil đến heartbeatAt + 120 giây mà không đổi token. Không thỏa điều kiện thì trả false, không gia hạn hoặc hồi sinh lease cũ. |
| 3 | complete(leaseToken, result): boolean | public | Cùng điều kiện với heartbeat; kết quả hợp lệ, embedding đúng checkpoint | Ghi dữ liệu metadata/OCR/embedding và trạng thái bước tương ứng cùng trạng thái job thành công trong một giao dịch; xóa token/hạn lease và nextAttemptAt. Không đổi quota. |
| 4 | fail(leaseToken, error): boolean | public | Cùng điều kiện với heartbeat; error là ProcessingError | Ghi code/reason/retryable, xóa token/hạn lease. Lỗi tạm còn lượt thì chuyển job/bước về chờ, đặt nextAttemptAt sau 5 hoặc 15 giây và giữ attemptCount; còn lại ghi FAILED và xóa nextAttemptAt. Token sai hoặc lease hết hạn trả false, không ghi gì. |

:::

**Kiểm tra lần nhận việc.** Worker giữ token do claim() trả về cho đến hết lần xử lý và truyền token đó vào mọi heartbeat/complete/fail. Mỗi thao tác cập nhật chạy trong giao dịch ngắn: khóa ảnh rồi job theo cùng thứ tự với luồng xóa, đọc giờ DB sau khi lấy khóa, kiểm tra token/trạng thái/hạn lease và ảnh ACTIVE trước khi ghi. Điều kiện không thỏa thì trả false, không ghi bất kỳ dữ liệu xử lý nào; complete() chỉ trả true sau khi cả dữ liệu ảnh và trạng thái job đã commit. Không kiểm tra lease ở một giao dịch rồi ghi kết quả ở giao dịch khác, và không giữ khóa trong lúc chạy OCR/mô hình.

**Trả kết quả muộn.** A nhận job với token t1 rồi hết lease; hệ thống khôi phục và B nhận lại với token t2 sau thời điểm cho chạy lại. complete(t1, result), fail(t1, error) và heartbeat(t1) đều trả false kể cả khi lease của B còn hạn; dữ liệu, trạng thái và lỗi của B được giữ nguyên. Lease hết hạn nhưng chưa có B cũng không cho A gia hạn hoặc ghi kết quả. Khôi phục phải vô hiệu token cũ; lần claim tiếp theo luôn cấp token mới. Thử lại do người vận hành tạo job mới (ImageJobMaintenance), không mở lại job cũ. Kịch bản kiểm tra còn gồm: B hoàn tất rồi A báo lỗi, hai claim đồng thời, và ảnh chuyển sang DELETING trước khi worker ghi; chỉ lần nhận việc hiện tại trên ảnh ACTIVE mới được cập nhật.

**Lịch thử lại.** Lần chạy thứ nhất có attemptCount=1; lỗi tạm thời với retryable=true đặt nextAttemptAt = giờ DB + 5 giây. Lỗi tương tự ở lần thứ hai đặt mốc +15 giây. Lần thứ ba lỗi thì kết thúc FAILED dù lỗi tạm thời. Lỗi tệp hỏng, thiếu quyền và MODEL_OUT_OF_MEMORY luôn dừng tự động ngay, không có nextAttemptAt. Chỉ bước đang lỗi thay đổi trạng thái, không xóa dữ liệu bước đã thành công. Khôi phục lease hết hạn cũng dùng cùng ngân sách số lần và lịch chờ; không đưa job đã hết lượt trở lại hàng đợi vô hạn.


#### 3.3.25. Lớp ImageProcessingWorker

Worker Python xử lý ảnh nền. Metadata thiếu là kết quả hợp lệ; xử lý thành công không đồng nghĩa phải có EXIF, GPS hay chữ OCR.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | jobRepository, photoRepository, storageGateway | private | Not Null | Nhận việc, đọc tệp và ghi kết quả trong quyền được cấp; không tạo/xóa tệp người dùng. |
| 2 | metadataReader, ocrEngine | private | Not Null | Pillow và PaddleOCR chạy trên CPU của Worker. |
| 3 | imageEncoder: ImageEncoder | private | Not Null | Dùng ModelServiceClient gọi dịch vụ PE-Core-L14-336; không nạp trọng số trong Worker, cùng checkpoint với TextEncoder. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | processNext(): JobResult | public | claim() trả leaseToken | Giữ token; heartbeat mỗi 30 giây và truyền cùng token vào complete/fail. Đọc metadata/OCR trên CPU; embedding qua ImageEncoder. Chuyển lỗi dịch vụ thành ProcessingError; thiếu VRAM không tự thử lại. Mất lease thì bỏ kết quả, không ghi trực tiếp qua photoRepository. |
| 2 | recoverExpiredLeases(): int | public | Job đang xử lý có leaseUntil ≤ giờ DB | Dưới khóa ảnh/job, kiểm tra lại thời hạn và ảnh ACTIVE, vô hiệu token cũ, ghi lỗi WORKER_LEASE_EXPIRED. Áp dụng lịch 5/15 giây nếu còn lượt, hết lượt thì FAILED. Không sửa job đã hoàn tất/nhận lại/gia hạn trước khi lấy khóa. |

:::

Worker không có thao tác thử lại theo yêu cầu: bước FAILED chỉ được mở lại bằng ImageJobMaintenance.requeueFailed() (§3.3.16) sau khi người vận hành xử lý nguyên nhân.


#### 3.3.26. Lớp CreateEmptyAlbumProposal

Đề xuất tạo album rỗng U021. Chuyển từ U018 sau khi bỏ hết ảnh phải hiển thị lại nội dung tạo rỗng và chờ xác nhận mới.

- **Kế thừa từ:** ActionProposal.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | albumName: String | private | Tên hợp lệ theo Album | Tên dự kiến; danh sách ảnh luôn rỗng. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | rename(name): void | public | Đang chờ | Đổi tên dự kiến, tăng phiên bản và đặt lại hạn. |
| 2 | describeChanges(): String | public | - | Nêu tên và việc album chưa chứa ảnh. |

:::


#### 3.3.27. Lớp RenameProposal

Đề xuất đổi tên đúng một ảnh hoặc album U022. Chụp tên cũ để phát hiện đối tượng đã thay đổi sau khi trình.

- **Kế thừa từ:** ActionProposal.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | targetType: TargetType; targetId: UUID | private | PHOTO hoặc ALBUM; thuộc tài khoản | Đối tượng được xác định theo mã, không chỉ theo tên. |
| 2 | oldName, newName: String | private | Not Null; lưu trong tham số của từng phiên bản | Tên cũ đã trình và tên mới đã chuẩn hóa. Cả hai đi vào đầu vào đã xác nhận để kiểm tra U022 kịch bản 4b và ràng buộc "áp dụng đúng tên cũ, tên mới". |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | setNewName(name): void | public | Đang chờ | Sửa tên dự kiến và tăng phiên bản. Tên giống tên hiện tại trả không có thay đổi. |
| 2 | validateCurrent(ownerId): ValidationResult | public | Ngay trước thực hiện | Tên cũ/đối tượng thay đổi thì trình lại và yêu cầu xác nhận mới; đã xóa thì kết thúc. |
| 3 | describeChanges(): String | public | - | Nêu loại, đối tượng, tên cũ và tên mới. |

:::


#### 3.3.28. Lớp AlbumPhotosProposal

Đề xuất thêm/gỡ ảnh U023. Chỉ trình danh sách thực sự thay đổi, gỡ ảnh giữ nguyên tệp gốc.

- **Kế thừa từ:** ActionProposal.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | albumId: UUID; mode: AlbumPhotoMode | private | Album thuộc tài khoản; ADD hoặc REMOVE | Album đích và loại thay đổi. |
| 2 | photoIds: List<UUID> | private | Không lặp, cùng chủ sở hữu | Khi thêm bỏ ảnh đã có; khi gỡ bỏ ảnh không thuộc album. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | editPhotos(photoIds): void | public | Đang chờ | Thay phạm vi và tăng phiên bản; danh sách rỗng trả thông báo không có ảnh cần cập nhật. |
| 2 | validateCurrent(ownerId): ValidationResult | public | Trước thực hiện | Phạm vi thực sự thay đổi khác bản đã duyệt thì trình lại để xác nhận. |
| 3 | describeChanges(): String | public | - | Nêu album, thêm/gỡ, danh sách và việc ảnh gốc được giữ khi gỡ. |

:::


#### 3.3.29. Lớp DeleteProposal

Đề xuất xóa ảnh hoặc album U024. Phạm vi được chụp tại lúc trình; ảnh mới thêm sau xác nhận không tự nằm trong phạm vi xóa.

- **Kế thừa từ:** ActionProposal.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | targetType: TargetType; targetIds: List<UUID> | private | PHOTO hoặc ALBUM; không lặp | Các mã đối tượng đã được hiển thị. |
| 2 | impactSnapshot: DeleteImpact | private | Not Null; lưu trong tham số của từng phiên bản | Với từng đối tượng: tên đã hiển thị, số ảnh của album hoặc số album chứa ảnh, và hậu quả (xóa ảnh mất tệp và liên kết; xóa album giữ ảnh gốc). Dùng để phát hiện "phạm vi đã thay đổi" của U024 kịch bản 5a trước khi xóa. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | editTargets(ids): void | public | Đang chờ | Thay phạm vi, tăng phiên bản và yêu cầu xác nhận mới. |
| 2 | validateCurrent(ownerId): ValidationResult | public | Ngay trước xóa | Kiểm tra lại quyền và đối tượng; thay phạm vi/tác động phải trình lại. |
| 3 | describeChanges(): String | public | - | Hiển thị đúng phạm vi và hậu quả trước khi người dùng xác nhận. |

:::

## 4. Thiết kế dữ liệu

### 4.1. Sơ đồ dữ liệu

*Vẽ sơ đồ dữ liệu của hệ thống, xác định các thành phần dữ liệu cần lưu trữ và mối quan hệ giữa chúng (khóa chính, khóa ngoại, bản số).*

::: {.figure-placeholder}
[Hình 4.1. Sơ đồ dữ liệu — `images/diagrams/04-so-do-du-lieu.png`]
:::

### 4.2. Đặc tả dữ liệu

*Nếu dùng cơ sở dữ liệu, mô tả từng bảng: tên thuộc tính, kiểu dữ liệu, ràng buộc giá trị, ràng buộc khóa và diễn giải. Sao chép khung bên dưới cho từng bảng.*

#### 4.2.1. Bảng [ten_bang_1]

[Mô tả dữ liệu mà bảng lưu trữ.]

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | [ten_thuoc_tinh] | [kiểu] | [Not Null, Auto Increment…] | [Ý nghĩa] |
| FK | [ten_thuoc_tinh] | [kiểu] | [Tham chiếu ten_bang.ten_cot] | [Ý nghĩa] |
|  | [ten_thuoc_tinh] | [kiểu] | [Ràng buộc] | [Ý nghĩa] |

:::

#### 4.2.2. Bảng [ten_bang_2]

[Mô tả dữ liệu mà bảng lưu trữ.]

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | [ten_thuoc_tinh] | [kiểu] | [Ràng buộc] | [Ý nghĩa] |

:::

#### 4.2.3. Dữ liệu lưu ngoài cơ sở dữ liệu

*Nếu lưu dữ liệu bằng tệp, kho lưu trữ đối tượng, chỉ mục tìm kiếm hoặc định dạng tự định nghĩa (JSON, XML…), mô tả cấu trúc, thuộc tính, ràng buộc kiểu dữ liệu và giá trị, kèm ví dụ nội dung. Xóa mục này nếu không áp dụng.*

**[Tên kho dữ liệu]**

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
|  | [ten_truong] | [kiểu] | [Ràng buộc] | [Ý nghĩa] |

:::

Ví dụ nội dung:

```json
{
  "[ten_truong]": "[giá trị ví dụ]"
}
```

## 5. Thiết kế giao diện người dùng

### 5.1. Sơ đồ màn hình

![Hình 5.1. Sơ đồ điều hướng màn hình](images/diagrams/05-so-do-man-hinh.png)

::: {.spec-table .screen-list}

| STT | Màn hình | Mô tả | Use Case liên quan |
|---|---|---|---|
| 1 | Đăng nhập | Truy cập thư viện cá nhân. | U002, U004 |
| 2 | Đăng ký | Tạo tài khoản bằng email. | U001 |
| 3 | Xác minh email | Kiểm tra mã của đúng yêu cầu. | U001, U003, U005 |
| 4 | Khôi phục mật khẩu | Yêu cầu cấp lại quyền truy cập. | U003 |
| 5 | Mật khẩu | Đặt, thiết lập hoặc đổi mật khẩu. | U003, U005 |
| 6 | Tài khoản | Xem hồ sơ và mức sử dụng dung lượng. | U004, U005, U015 |
| 7 | Chỉnh sửa hồ sơ | Cập nhật tên hiển thị và ảnh đại diện. | U005 |
| 8 | Thư viện | Duyệt ảnh, ảnh yêu thích và kỷ niệm. | U006, U007, U008 |
| 9 | Tải ảnh | Chọn tệp và theo dõi kết quả từng ảnh. | U006, U015 |
| 10 | Chi tiết ảnh | Xem ảnh và thao tác trên ảnh gốc. | U007, U008, U009, U010 |
| 11 | Xác nhận xóa ảnh | Kiểm tra ảnh gốc trước khi xóa. | U010 |
| 12 | Danh sách album | Duyệt các album của tài khoản. | U011, U012 |
| 13 | Tạo album | Đặt tên và chọn ảnh ban đầu. | U011 |
| 14 | Chi tiết album | Xem và quản lý các ảnh thuộc album. | U011, U012, U013, U014, U018 |
| 15 | Chọn ảnh cho album | Điều chỉnh danh sách ảnh thuộc album. | U013 |
| 16 | Xác nhận xóa album | Xác nhận đúng album trước khi xóa. | U014 |
| 17 | Điều kiện tìm kiếm | Kết hợp mô tả, chữ trong ảnh và bộ lọc. | U016 |
| 18 | Kết quả tìm kiếm | Xem ảnh phù hợp với điều kiện của lượt tìm. | U016 |
| 19 | Lịch sử tìm kiếm | Xem lại các lượt tìm trực tiếp đã lưu. | U016 |
| 20 | Hội thoại Trợ lý ảnh | Tìm ảnh, hỏi thông tin và yêu cầu thao tác bằng hội thoại. | U017, U018, U019, U020, U021, U022, U023, U024 |
| 21 | Duyệt đề xuất | Kiểm tra và điều chỉnh nội dung trước khi thực hiện. | U018, U021, U022, U023, U024 |
| 22 | Lịch sử hội thoại | Tiếp tục hoặc xóa một cuộc trò chuyện. | U019 |

:::

### 5.2. Đặc tả màn hình

#### 5.2.1. Đăng nhập

::: {.screen-shot}

![Hình 5.2. Màn hình đăng nhập](../Template1/images/prototype/01-tai-khoan/dang-nhap.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Đăng nhập |
| Mô tả | Truy cập thư viện cá nhân. |
| Truy cập từ | Khi mở ứng dụng chưa có phiên, sau đăng xuất hoặc khi phiên bị thu hồi. Khi phát hiện phiên bị thu hồi ở lần truy cập tiếp theo, ứng dụng thông báo phiên đã kết thúc và mở màn hình Đăng nhập. |
| Use Case liên quan | U002, U004 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Email và mật khẩu | Trường nhập | Cho nhập thông tin tài khoản. Nếu xác thực thất bại, hiện lỗi và cho nhập lại. |
| 2 | Đăng nhập | Nút | Gửi email và mật khẩu đã nhập. Khi xác thực thành công, mở Thư viện. |
| 3 | Tiếp tục với Google | Nút | Chọn tài khoản Google. Khi đăng nhập thành công, mở Thư viện. Nếu email đã có tài khoản nhưng chưa liên kết Google, mở hộp thoại liên kết ngay trên màn Đăng nhập. |
| 4 | Liên kết tài khoản | Hộp thoại | Hiển thị email đã che một phần và ô nhập mật khẩu của tài khoản hiện có. Nút Liên kết gửi mật khẩu để xác minh. Nếu sai, báo lỗi và cho nhập lại. Thành công thì mở Thư viện. Nút Hủy hoặc yêu cầu hết hạn đưa người dùng về Đăng nhập, không tạo tài khoản hay thư viện mới. Liên kết Quên mật khẩu mở màn 4. |
| 5 | Tạo tài khoản / Quên mật khẩu | Nút | Mở màn Đăng ký hoặc Khôi phục mật khẩu tương ứng. |

:::

#### 5.2.2. Đăng ký

::: {.screen-shot}

![Hình 5.3. Giao diện đăng ký tài khoản](../Template1/images/prototype/01-tai-khoan/dang-ky.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Đăng ký |
| Mô tả | Tạo tài khoản bằng email. |
| Truy cập từ | Đăng nhập → Tạo tài khoản |
| Use Case liên quan | U001 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Thông tin đăng ký | Biểu mẫu | Nhập tên, email, mật khẩu và xác nhận. Tên không trống sau trim; email đúng định dạng; mật khẩu ít nhất 8 ký tự gồm chữ hoa, chữ thường và số; hai mật khẩu phải khớp. Báo lỗi tại trường, giữ dữ liệu để sửa. |
| 2 | Tạo tài khoản | Nút | Gửi mã đến email. Sang bước xác minh rồi trở về đăng nhập sau khi kích hoạt thành công. |

:::

#### 5.2.3. Xác minh email

::: {.screen-shot}

![Hình 5.4. Nhập mã xác nhận email](../Template1/images/prototype/01-tai-khoan/xac-nhan-email.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Xác minh email |
| Mô tả | Kiểm tra mã của đúng yêu cầu. |
| Truy cập từ | Sau đăng ký, yêu cầu khôi phục hoặc thiết lập mật khẩu |
| Use Case liên quan | U001, U003, U005 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Mã xác thực | Trường nhập | Hiển thị email và mục đích xác minh. Mã gồm 6 chữ số, hiệu lực 5 phút, tối đa 5 lần nhập sai; phân biệt sai, hết hạn và đã dùng. Không dùng mã đăng ký cho khôi phục hoặc thiết lập mật khẩu. |
| 2 | Xác nhận / Gửi lại mã | Nút | Đăng ký thành công thì về Đăng nhập; với khôi phục hoặc thiết lập mật khẩu, mở bước nhập mật khẩu mới. Gửi lại sau ít nhất 60 giây, hiển thị đếm ngược; mã mới vô hiệu mã trước. |

:::

#### 5.2.4. Khôi phục mật khẩu

::: {.screen-shot}

![Hình 5.5. Nhập email để khôi phục mật khẩu](../Template1/images/prototype/01-tai-khoan/quen-mat-khau.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Khôi phục mật khẩu |
| Mô tả | Yêu cầu cấp lại quyền truy cập. |
| Truy cập từ | Đăng nhập → Quên mật khẩu |
| Use Case liên quan | U003 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Email | Trường nhập | Kiểm tra định dạng email trước khi gửi. Nếu sai, báo lỗi tại trường để người dùng sửa. |
| 2 | Gửi mã xác thực | Nút | Chỉ mở Xác minh email khi gửi mã thành công. Nếu gửi lỗi hoặc mất mạng, hiển thị thông báo, giữ email đã nhập và cho gửi lại. |

:::

#### 5.2.5. Mật khẩu

::: {.screen-shot}

![Hình 5.6. Giao diện đặt mật khẩu mới](../Template1/images/prototype/01-tai-khoan/dat-mat-khau-moi.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Mật khẩu |
| Mô tả | Đặt, thiết lập hoặc đổi mật khẩu. |
| Truy cập từ | Sau xác minh hoặc từ Tài khoản |
| Use Case liên quan | U003, U005 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Mật khẩu mới và xác nhận | Trường bảo mật | Mật khẩu mới theo quy tắc đăng ký và xác nhận phải khớp. Đổi mật khẩu đã có yêu cầu mật khẩu hiện tại. Tài khoản chỉ có Google đi qua Xác minh email để thiết lập mật khẩu lần đầu; bước này không yêu cầu mật khẩu cũ. |
| 2 | Lưu | Nút | Nếu lỗi, hiển thị lý do để sửa. Khôi phục mật khẩu thành công thì về Đăng nhập. Đổi mật khẩu thành công thì về Tài khoản, giữ phiên hiện tại và thu hồi các phiên khác. Thiết lập mật khẩu lần đầu thành công cũng về Tài khoản. |

:::

#### 5.2.6. Tài khoản

::: {.screen-shot}

![Hình 5.7. Thông tin dung lượng lưu trữ của tài khoản](../Template1/images/prototype/01-tai-khoan/tai-khoan.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Tài khoản |
| Mô tả | Xem hồ sơ và mức sử dụng dung lượng. |
| Truy cập từ | Thư viện → biểu tượng tài khoản |
| Use Case liên quan | U004, U005, U015 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Dung lượng | Thanh tiến độ | Hiển thị dung lượng ảnh gốc đã dùng, còn lại, hạn mức và số ảnh. Dùng kết quả đã lưu để cập nhật; ảnh thu nhỏ và ảnh đại diện không tính quota. Tải thông tin lỗi thì giữ số liệu cũ kèm trạng thái lỗi, không hiện thành 0. |
| 2 | Hồ sơ / mật khẩu | Tác vụ | Mở màn hình chỉnh sửa tương ứng. |
| 3 | Đăng xuất | Nút | Kết thúc phiên và về Đăng nhập. Kể cả mất mạng vẫn xóa token, dữ liệu đệm theo tài khoản và đóng kết nối nhận cập nhật trên thiết bị; không hiện dữ liệu người trước khi đổi tài khoản. |

:::

#### 5.2.7. Chỉnh sửa hồ sơ

::: {.screen-shot}

![Hình 5.8. Giao diện chỉnh sửa hồ sơ](../Template1/images/prototype/01-tai-khoan/chinh-sua-ho-so.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Chỉnh sửa hồ sơ |
| Mô tả | Cập nhật tên hiển thị và ảnh đại diện. |
| Truy cập từ | Tài khoản → Sửa hồ sơ |
| Use Case liên quan | U005 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Tên hiển thị | Trường nhập | Cho sửa giá trị hiện tại và báo lỗi nếu dữ liệu chưa hợp lệ. |
| 2 | Ảnh đại diện | Bộ chọn ảnh | Xem trước ảnh đã chọn. Khi hủy, giữ ảnh cũ. |
| 3 | Lưu hồ sơ | Nút | Hiện thông tin đã cập nhật khi lưu thành công. Nếu lỗi, giữ phần đang sửa và cho thử lại; hồ sơ đã lưu vẫn hiển thị giá trị cũ đến khi Backend xác nhận thành công. |

:::

#### 5.2.8. Thư viện

::: {.screen-shot}

![Hình 5.9. Giao diện thư viện ảnh](../Template1/images/prototype/02-thu-vien/thu-vien-anh.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Thư viện |
| Mô tả | Duyệt ảnh, ảnh yêu thích và kỷ niệm. |
| Truy cập từ | Sau đăng nhập hoặc từ thanh điều hướng |
| Use Case liên quan | U006, U007, U008 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Lưới ảnh | Danh sách | Chạm ảnh để xem chi tiết, cuộn để tải trang tiếp. Yêu thích lọc ảnh đã đánh dấu; Kỷ niệm dùng ngày chụp, bỏ qua ảnh thiếu ngày chụp. Phân biệt thư viện trống với tải lỗi; tải trang sau lỗi vẫn giữ các ảnh đang xem và cho thử lại. |
| 2 | Tải ảnh | Nút | Mở bộ chọn ảnh để tải lên. |
| 3 | Thanh điều hướng | Thanh tab | Chuyển giữa Thư viện, Album, Tìm kiếm và Trợ lý. |

:::

#### 5.2.9. Tải ảnh

::: {.screen-shot}

![Hình 5.10. Giao diện chọn ảnh tải lên](../Template1/images/prototype/02-thu-vien/tai-anh-len.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Tải ảnh |
| Mô tả | Chọn tệp và theo dõi kết quả từng ảnh. |
| Truy cập từ | Thư viện → Tải ảnh |
| Use Case liên quan | U006, U015 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Ảnh đã chọn | Lưới chọn | Đánh dấu từng ảnh, chấp nhận PNG/JPG/JPEG; báo riêng tệp không hợp lệ và phần vượt dung lượng. Kiểm tra trên màn hình là tạm tính; dùng kết quả kiểm tra và giữ chỗ dung lượng từ Backend khi tải đồng thời. |
| 2 | Tải lên | Nút | Báo đang tải, sau đó tách ảnh thành công và ảnh lỗi. Thử lại chỉ gửi ảnh lỗi, không tải lại ảnh đã lưu. Khi đầy dung lượng, cho quản lý ảnh hoặc quay lại và giữ lựa chọn còn lại. |
| 3 | Kết quả | Danh sách | Cho mở thư viện sau khi lưu. Nếu tên trùng trong thư viện hoặc cùng lượt tải, hiển thị tên đã lưu với hậu tố trước phần mở rộng (ví dụ anh.jpg → anh (1).jpg). Giữ nguyên ảnh đã có. Ảnh đang phân tích vẫn xem được; hiển thị tiến độ/lỗi metadata, OCR và embedding, chỉ tham gia tìm kiếm khi cả ba thành công. Thiếu metadata hoặc ảnh không có chữ không đồng nghĩa xử lý lỗi. |

:::

#### 5.2.10. Chi tiết ảnh

::: {.screen-shot}

![Hình 5.11. Đánh dấu hoặc bỏ yêu thích tại màn hình ảnh](../Template1/images/prototype/02-thu-vien/thong-tin-anh.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Chi tiết ảnh |
| Mô tả | Xem ảnh và thao tác trên ảnh gốc. |
| Truy cập từ | Chạm ảnh trong Thư viện, album, kết quả tìm kiếm hoặc Hội thoại Trợ lý ảnh |
| Use Case liên quan | U007, U008, U009, U010 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Ảnh và thông tin | Vùng hiển thị | Phân biệt ngày chụp với ngày tải lên. Nếu thiếu metadata, ghi rõ trường còn thiếu. |
| 2 | Yêu thích | Nút bật/tắt | Đổi trạng thái đánh dấu và cập nhật danh sách Yêu thích khi lưu thành công. Nếu lỗi, khôi phục trạng thái đã lưu và cho thử lại. |
| 3 | Đổi tên / Xóa khỏi thư viện | Tác vụ | Đổi tên trim hai đầu, dài 1–255 ký tự, duy nhất trong tài khoản và phân biệt hoa/thường; chỉ đổi tên hiển thị, không đổi tệp gốc. Xóa mở bước xác nhận với ảnh đang chọn. |

:::

#### 5.2.11. Xác nhận xóa ảnh

::: {.screen-shot}

![Hình 5.12. Xác nhận xóa ảnh Rừng thông.jpg](../Template1/images/prototype/02-thu-vien/xac-nhan-xoa-anh.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Xác nhận xóa ảnh |
| Mô tả | Kiểm tra ảnh gốc trước khi xóa. |
| Truy cập từ | Chi tiết ảnh → Xóa khỏi thư viện |
| Use Case liên quan | U010 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Ảnh và tên | Vùng xem trước | Nêu rõ ảnh sẽ bị xóa khỏi thư viện và các album chứa ảnh. |
| 2 | Xóa ảnh / Giữ lại | Nút | Trong lúc xóa, hiện tiến độ và chặn gửi lặp. Chỉ khi Backend xác nhận hoàn tất mới về thư viện và cập nhật dung lượng một lần. Nếu lỗi hoặc mất kết nối, hiện trạng thái chưa hoàn tất và tra lại kết quả trước khi thử lại. Hủy thì trở lại ảnh. |

:::

#### 5.2.12. Danh sách album

::: {.screen-shot}

![Hình 5.13. Giao diện danh sách album](../Template1/images/prototype/03-album/danh-sach-album.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Danh sách album |
| Mô tả | Duyệt các album của tài khoản. |
| Truy cập từ | Thanh điều hướng → Album |
| Use Case liên quan | U011, U012 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Thẻ album | Danh sách | Hiện tên, ảnh bìa và số ảnh; cuộn để tải tiếp, chạm để mở nội dung. Phân biệt chưa có album với tải lỗi; lỗi trang sau vẫn giữ các album đã tải. |
| 2 | Tạo album | Nút | Mở biểu mẫu đặt tên và chọn ảnh ban đầu. |

:::

#### 5.2.13. Tạo album

::: {.screen-shot}

![Hình 5.14. Giao diện tạo album](../Template1/images/prototype/03-album/tao-album.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Tạo album |
| Mô tả | Đặt tên và chọn ảnh ban đầu. |
| Truy cập từ | Danh sách album → Tạo album |
| Use Case liên quan | U011 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Tên album | Trường nhập | Trim đầu/cuối, dài 1–255 ký tự, duy nhất trong tài khoản và phân biệt hoa/thường; giữ nguyên khoảng trắng bên trong và dấu tiếng Việt. Tên trùng báo tại trường nhập. |
| 2 | Chọn ảnh | Bộ chọn | Cho phép tạo album rỗng hoặc chọn ảnh có sẵn. |
| 3 | Tạo / Hủy | Nút | Tạo trực tiếp U011 lưu album và ảnh ban đầu trong một giao dịch; thành công mới mở album. Nếu lỗi, không để album dở dang và giữ tên, ảnh đã chọn để sửa hoặc thử lại. Hủy không tạo dữ liệu. |

:::

#### 5.2.14. Chi tiết album

::: {.screen-shot}

![Hình 5.15. Giao diện xem nội dung album](../Template1/images/prototype/03-album/noi-dung-album.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Chi tiết album |
| Mô tả | Xem và quản lý các ảnh thuộc album. |
| Truy cập từ | Danh sách album hoặc kết quả tạo album |
| Use Case liên quan | U011, U012, U013, U014, U018 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Lưới ảnh | Danh sách | Mở ảnh đã chọn. Album rỗng cho thêm ảnh; lỗi tải nội dung hiện thông báo và nút thử lại, không coi là album rỗng. |
| 2 | Thêm / Loại ảnh | Tác vụ | Mở danh sách chọn ảnh. Gỡ ảnh chỉ thay đổi thành phần của album. |
| 3 | Đổi tên / Xóa album | Menu | Đổi tên dùng cùng quy tắc 1–255 ký tự và duy nhất như Tạo album; lỗi giữ tên đã lưu. Xóa yêu cầu xác nhận và giữ ảnh gốc. |

:::

#### 5.2.15. Chọn ảnh cho album

::: {.screen-shot}

![Hình 5.16. Chọn ảnh để thêm vào album](../Template1/images/prototype/03-album/them-anh-vao-album.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Chọn ảnh cho album |
| Mô tả | Điều chỉnh danh sách ảnh thuộc album. |
| Truy cập từ | Chi tiết album → Thêm hoặc loại ảnh |
| Use Case liên quan | U013 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Lưới chọn | Bộ chọn nhiều | Khi thêm, chọn ảnh từ thư viện. Khi gỡ, chỉ chọn trong album đang mở. |
| 2 | Áp dụng / Hủy | Nút | Nếu chỉ thành công một phần, hiển thị riêng ảnh đã thêm/gỡ, ảnh lỗi có thể thử lại và ảnh không còn khả dụng do đã xóa hoặc mất quyền. Nút Thử lại chỉ áp dụng cho ảnh có thể thử lại. Khi hoàn tất cập nhật số lượng và về album. Hủy trước khi gửi giữ danh sách cũ. |

:::

#### 5.2.16. Xác nhận xóa album

::: {.screen-shot}

![Hình 5.17. Giao diện xác nhận xóa album](../Template1/images/prototype/03-album/xac-nhan-xoa-album.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Xác nhận xóa album |
| Mô tả | Xác nhận đúng album trước khi xóa. |
| Truy cập từ | Chi tiết album → Xóa album |
| Use Case liên quan | U014 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Tên và ảnh bìa | Vùng xem trước | Hiện album sắp xóa và giải thích ảnh gốc vẫn nằm trong thư viện. |
| 2 | Xóa / Giữ lại | Nút | Khi người dùng xác nhận xóa, hiện tiến độ và chặn bấm lặp. Chỉ về Danh sách album khi Backend xác nhận đã xóa xong. Nếu lỗi hoặc mất kết nối, báo thao tác chưa hoàn tất và tra lại kết quả trước khi cho thử lại. Xóa album giữ nguyên ảnh gốc và dung lượng đã dùng. Chọn Giữ lại thì trở về album. |

:::

#### 5.2.17. Điều kiện tìm kiếm

::: {.screen-shot}

![Hình 5.18. Giao diện nhập điều kiện tìm kiếm](../Template1/images/prototype/04-tim-kiem/nhap-dieu-kien.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Điều kiện tìm kiếm |
| Mô tả | Kết hợp mô tả, chữ trong ảnh và bộ lọc. |
| Truy cập từ | Thanh điều hướng → Tìm kiếm |
| Use Case liên quan | U016 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Mô tả / chữ trong ảnh | Trường nhập | Nhập mô tả nội dung hoặc từ khóa OCR; ít nhất một điều kiện. Giới hạn mô tả là 32 token sau dịch: nếu vượt, giữ câu đã nhập, giải thích và cho rút gọn; không âm thầm cắt nội dung. OCR không đi qua bước dịch. |
| 2 | Thời gian / địa điểm | Bộ lọc | Mở bộ chọn tương ứng; từ ngày không sau đến ngày, gồm trọn hai ngày theo UTC+7. Khoảng sai giữ dữ liệu để sửa. Áp dụng hiện điều kiện đã chọn, hủy giữ giá trị trước; không thay ngày chụp thiếu bằng ngày tải lên. |
| 3 | Tìm kiếm / Lịch sử | Nút | Gửi điều kiện để xem kết quả hoặc mở lịch sử. Mỗi tài khoản có một lượt tìm đang chạy, tối đa 10 lượt mới/phút dùng chung với Trợ lý; lúc chờ khóa nút gửi, khi bị giới hạn hiện thời gian chờ để thử lại. |

:::

#### 5.2.18. Kết quả tìm kiếm

::: {.screen-shot}

![Hình 5.19. Giao diện kết quả tìm kiếm](../Template1/images/prototype/04-tim-kiem/ket-qua-tim-kiem.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Kết quả tìm kiếm |
| Mô tả | Xem ảnh phù hợp với điều kiện của lượt tìm. |
| Truy cập từ | Gửi điều kiện tìm hoặc mở một lượt đã lưu |
| Use Case liên quan | U016 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Danh sách ảnh | Lưới | Chạm để mở chi tiết. Nếu kết quả chưa đầy đủ, hiển thị phạm vi đã tìm. |
| 2 | Trạng thái tìm | Thông báo | Phân biệt đang tìm, không có ảnh, kết quả một phần và lỗi; chỉ cho tiếp tục với phần đã có sau khi người dùng đồng ý. Giữ điều kiện để sửa hoặc thử lại. Khi đổi lượt tìm, phản hồi cũ không được ghi đè kết quả mới. |
| 3 | Lịch sử | Trạng thái lưu | Lỗi lưu lịch sử vẫn giữ kết quả. Thử lưu lại cùng lượt, không chạy lại truy vấn hoặc tạo bản ghi lịch sử trùng. |

:::

#### 5.2.19. Lịch sử tìm kiếm

::: {.screen-shot}

![Hình 5.20. Giao diện lịch sử tìm kiếm](../Template1/images/prototype/04-tim-kiem/lich-su-tim-kiem.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Lịch sử tìm kiếm |
| Mô tả | Xem lại các lượt tìm trực tiếp đã lưu. |
| Truy cập từ | Tìm kiếm → Lịch sử |
| Use Case liên quan | U016 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Lượt tìm | Danh sách | Hiện tối đa 10 lượt. Mở lượt để xem kết quả theo thứ tự đã lưu. Ảnh đã xóa hoặc mất quyền giữ vị trí trong danh sách, hiển thị “Ảnh không còn khả dụng” và không cho mở chi tiết. Các ảnh còn khả dụng vẫn mở được. Chọn Tìm lại mới chạy truy vấn mới. |
| 2 | Xóa lượt | Tác vụ | Xác nhận trước khi xóa. Hiện trạng thái trống khi đã xóa hết. |

:::

#### 5.2.20. Hội thoại Trợ lý ảnh

::: {.screen-shot}

![Hình 5.21. Giao diện bắt đầu trao đổi với trợ lý](../Template1/images/prototype/05-tro-ly/bat-dau-hoi-thoai.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Hội thoại Trợ lý ảnh |
| Mô tả | Tìm ảnh, hỏi thông tin và yêu cầu thao tác bằng hội thoại. |
| Truy cập từ | Thanh điều hướng → Trợ lý hoặc mở hội thoại cũ |
| Use Case liên quan | U017, U018, U019, U020, U021, U022, U023, U024 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Tin nhắn và ảnh | Danh sách | Kết quả gắn với đúng cuộc trò chuyện. Chạm ảnh còn khả dụng để mở Chi tiết ảnh. Ảnh đã xóa hoặc mất quyền hiện “Ảnh không còn khả dụng” và không mở được. Khi hỏi thông tin ảnh hoặc album, nêu rõ dữ liệu thiếu. |
| 2 | Ô nhập và gửi | Trường nhập và nút | Khi yêu cầu mơ hồ, hỏi lại để bổ sung đối tượng hoặc điều kiện và giữ ảnh đang được nhắc đến. Trong lúc chờ phản hồi, hiện “Đang xử lý” và khóa gửi lặp. Khi mất kết nối, tự kết nối lại và tra trạng thái theo mã yêu cầu, không tự gửi lại câu mới và không hiển thị phản hồi hai lần. |
| 3 | Bổ sung điều kiện | Thẻ trong hội thoại | Sau 2 lần hỏi lại vẫn thiếu, hiển thị ngay trong cuộc trò chuyện các điều kiện đã hiểu và trường còn thiếu để người dùng bổ sung rồi gửi. Lưu kết quả trong cuộc trò chuyện, không chuyển sang màn Điều kiện tìm kiếm và không tạo lượt trong Lịch sử tìm kiếm. Nếu kết quả tìm chưa đầy đủ, chỉ dùng phần đã có để lập đề xuất khi người dùng đồng ý. |
| 4 | Yêu cầu thay đổi | Thẻ đề xuất | Trình tên, đối tượng và phạm vi để người dùng duyệt. |
| 5 | Lịch sử | Nút | Mở Lịch sử hội thoại để chọn và tiếp tục cuộc trò chuyện khác. |

:::

#### 5.2.21. Duyệt đề xuất

::: {.screen-shot}

![Hình 5.22. Giao diện điều chỉnh đề xuất tạo album](../Template1/images/prototype/05-tro-ly/dieu-chinh-de-xuat.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Duyệt đề xuất |
| Mô tả | Kiểm tra và điều chỉnh nội dung trước khi thực hiện. |
| Truy cập từ | Hội thoại → đề xuất thao tác |
| Use Case liên quan | U018, U021, U022, U023, U024 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Nội dung và đối tượng | Thẻ và bộ chọn | Tạo album cho sửa tên và danh sách ảnh; quy tắc tên như Tạo album trực tiếp. Tạo rỗng, đổi tên, thêm, gỡ hoặc xóa phải nêu đúng đối tượng và tác động. Nếu bỏ hết ảnh của U018, chỉ chuyển sang đề xuất tạo rỗng U021 khi người dùng chọn rõ và xác nhận nội dung mới. |
| 2 | Xác nhận / Hủy | Nút | Chỉ thực hiện đúng phiên bản vừa duyệt. Chỉnh sửa phải trình lại và xác nhận lại; đề xuất chờ quá 30 phút hoặc phiên bản cũ phải được làm mới trước khi xác nhận. Không cho sửa/hủy khi thao tác đã chạy. Hủy đề xuất còn chờ giữ nguyên dữ liệu. |
| 3 | Kết quả | Thông báo | Khi tạo album, báo số ảnh đã thêm và cho mở album. Nếu thành công một phần, giữ album vừa tạo và hiển thị riêng ảnh đã thêm, ảnh lỗi có thể thử lại và ảnh không còn khả dụng. Nút Thử lại chỉ thêm tiếp các ảnh có thể thử lại vào album đó. Mất kết nối thì tra trạng thái trước khi gửi lại. |

:::

#### 5.2.22. Lịch sử hội thoại

::: {.screen-shot}

![Hình 5.23. Giao diện lịch sử hội thoại](../Template1/images/prototype/05-tro-ly/lich-su-hoi-thoai.png)

:::

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | Lịch sử hội thoại |
| Mô tả | Tiếp tục hoặc xóa một cuộc trò chuyện. |
| Truy cập từ | Hội thoại → Lịch sử |
| Use Case liên quan | U019 |

:::

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | Danh sách hội thoại | Danh sách | Mở đúng cuộc, khôi phục tin nhắn và ảnh của phản hồi mới nhất. Nếu ảnh đã xóa hoặc mất quyền, hiển thị “Ảnh không còn khả dụng” và không cho mở chi tiết; các ảnh còn khả dụng vẫn mở được. Khi tải lỗi, cho thử lại. |
| 2 | Xóa cuộc trò chuyện | Tác vụ | Yêu cầu xác nhận và nêu rõ xóa một cuộc hay toàn bộ các cuộc đang có lúc xác nhận; Hủy giữ nguyên. Khi xóa thành công, phản hồi đến muộn không được làm cuộc cũ xuất hiện lại. Thao tác album đã xác nhận vẫn có thể hoàn tất, cho tra trạng thái bằng mã yêu cầu độc lập với cuộc đã xóa. |

:::

## 6. Link Figma

[https://www.figma.com/design/wB7utfxWa1BQgDnc7TbQht](https://www.figma.com/design/wB7utfxWa1BQgDnc7TbQht)
