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

*Trình bày sơ đồ lớp của hệ thống, thể hiện thuộc tính, phương thức chính và quan hệ giữa các lớp (kế thừa, kết hợp, phụ thuộc).*

::: {.figure-placeholder}
[Hình 3.3. Sơ đồ lớp — `images/diagrams/03-so-do-lop.png`]
:::

### 3.3. Đặc tả lớp

*Mỗi lớp trong sơ đồ lớp có một mục đặc tả. Sao chép khung bên dưới cho từng lớp.*

#### 3.3.1. Lớp [TênLớp1]

[Mô tả vai trò của lớp trong hệ thống.]

- **Kế thừa từ:** [Tên lớp cha hoặc Không].

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | [tenThuocTinh] | [private] | [Not Null, Unique…] | [Ý nghĩa của thuộc tính] |
| 2 | [tenThuocTinh] | [private] | [Ràng buộc] | [Ý nghĩa của thuộc tính] |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | [tenPhuongThuc(thamSo)] | [public] | [Điều kiện gọi hoặc -] | [Chức năng, đầu vào, đầu ra] |
| 2 | [tenPhuongThuc(thamSo)] | [public] | [Điều kiện gọi hoặc -] | [Chức năng, đầu vào, đầu ra] |

:::

#### 3.3.2. Lớp [TênLớp2]

[Mô tả vai trò của lớp trong hệ thống.]

- **Kế thừa từ:** [Tên lớp cha hoặc Không].

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | [tenThuocTinh] | [private] | [Ràng buộc] | [Ý nghĩa của thuộc tính] |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | [tenPhuongThuc(thamSo)] | [public] | [Điều kiện gọi hoặc -] | [Chức năng, đầu vào, đầu ra] |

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
