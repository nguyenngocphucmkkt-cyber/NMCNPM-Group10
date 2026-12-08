---
lang: vi
---

<!--
- Cấu trúc bám mẫu Template3 của giảng viên: bảng thành viên, kế hoạch kiểm thử, danh sách ca, đặc tả ca.
- Phần nằm giữa các cặp dấu cases:... do tools/template3_cases.py điền từ tệp kết quả. Không sửa tay.
- Dựng lại: python tests/e2e/acceptance.py → python tools/template3_cases.py → python tools/build_report.py --template 3
-->

# TÀI LIỆU KIỂM THỬ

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

## 2. Kế hoạch kiểm thử

### 2.1. Phạm vi

Đối tượng là bản trình diễn gồm ứng dụng Android, API FastAPI, worker phân tích ảnh, dịch vụ mô hình và cơ sở dữ liệu PostgreSQL. Nhóm đặc tả 25 test case cho năm chức năng, mỗi chức năng năm ca: đăng nhập bằng email (U002), tải ảnh lên (U006), tạo album trực tiếp (U011), tìm kiếm trực tiếp (U016) và tạo album qua tác nhân (U018).

Bản trình diễn dùng hai tài khoản tạo sẵn. Đăng ký, khôi phục mật khẩu, đăng nhập Google và các thao tác U019–U024 của tác nhân nằm ngoài phạm vi kiểm thử này.

### 2.2. Kỹ thuật áp dụng cho từng đối tượng

::: {.spec-table .technique-table}

| Kỹ thuật | Đối tượng áp dụng | Nội dung kiểm |
|---|---|---|
| Review tài liệu | Template1, Template2, hợp đồng OpenAPI | Đối chiếu mỗi test case với Use case và điều kiện đạt trong đặc tả. |
| Kiểm thử hợp đồng | API FastAPI và ứng dụng Android | Đặc tả OpenAPI hợp lệ; ví dụ trong đặc tả khớp dữ liệu mà ứng dụng đọc được. |
| Phân hoạch tương đương | U002, U006, U011, U016 | Nhóm hợp lệ và không hợp lệ: mật khẩu, tệp ảnh hỏng, tên album trống, ảnh của người khác. |
| Phân tích giá trị biên | U006, U016 | Hạn mức dung lượng vừa đủ và vượt 1 byte; mô tả 32 và 33 token. |
| Chuyển trạng thái | U018, hàng đợi phân tích ảnh | Đề xuất chờ, hủy, sửa phiên bản, thực hiện một phần, thử lại; nhận việc và hết hạn giữ việc. |
| Kiểm thử cạnh tranh | U006, U018 | Hai yêu cầu giữ chỗ cùng lúc; hai lần xác nhận cùng lúc. |
| Tiêm lỗi | U006, U011, U018 | Nơi lưu tệp lỗi một lần; cơ sở dữ liệu lỗi ở một ảnh; mất phản hồi rồi gửi lại cùng mã yêu cầu. |
| Kiểm thử phân quyền | Ảnh, album, hội thoại, đề xuất, lượt tìm, yêu cầu | Tài khoản B không đọc hoặc dùng được dữ liệu của tài khoản A. |
| Kiểm thử đầu cuối | Ứng dụng Android và toàn bộ dịch vụ | Đăng nhập, tải ảnh, chờ phân tích, tìm, trò chuyện, xác nhận đề xuất. |

:::

### 2.3. Môi trường và cách ghi kết quả

Kết quả trong tài liệu này lấy từ một lượt chạy trên máy phát triển. Một số dịch vụ bên ngoài được thay bằng bản nội bộ như bảng sau.

<!-- cases:environment -->

::: {.spec-table .case-spec}

| Mục | Giá trị |
|---|---|
| Phiên bản mã | `e15c8362a4ee` kèm thay đổi chưa commit |
| Hoàn tất lúc | 2026-12-08T03:00:48+07:00 |
| Cơ sở dữ liệu | PostgreSQL 17.6, postgis 3.3.7, vector 0.8.2 |
| Thành phần thật | FastAPI qua HTTP; PostgreSQL 001-007; worker; PaddleOCR; ranh giới 34 tỉnh HDX |
| Thành phần thay thế | Storage: thư mục trên đĩa thay Supabase Storage; LLM: mẫu câu cố định thay OpenAI; Encoder: vector theo màu thay PE-Core-L14-336 |

:::

<!-- /cases:environment -->

Cách ghi cột Result:

- **Passed / Failed:** script kiểm trực tiếp điều kiện đạt của ca, hoặc người chạy quan sát trên màn hình.
- **Chờ PE-Core:** ca đã chạy nhưng kết quả phụ thuộc mô hình PE-Core hoặc bộ tách token thật. Nhóm chưa kết luận cho đến khi chạy lại trên máy có GPU.

Các ca Passed ở đây xác nhận nghiệp vụ của hệ thống. Chúng không xác nhận kết nối với Supabase Storage, chất lượng hiểu câu của OpenAI hay chất lượng xếp hạng ảnh của PE-Core.

### 2.4. Kết quả tổng hợp

<!-- cases:summary -->

::: {.spec-table .case-summary}

| Chức năng | Số ca | Passed | Chờ PE-Core |
|---|:---:|:---:|:---:|
| U002 Đăng nhập bằng email | 5 | 5 | 0 |
| U006 Tải ảnh lên | 5 | 5 | 0 |
| U011 Tạo album trực tiếp | 5 | 5 | 0 |
| U016 Tìm kiếm trực tiếp | 5 | 3 | 2 |
| U018 Tạo album qua tác nhân | 5 | 5 | 0 |
| **Tổng** | **25** | **23** | **2** |

:::

<!-- /cases:summary -->

Ngoài 25 ca trên, nhóm có bộ kiểm thử tự động. Các ca cần cơ sở dữ liệu chạy trên PostgreSQL thật có vector và PostGIS.

::: {.spec-table .regression-table}

| Bộ kiểm thử | Đạt | Bỏ qua | Lý do bỏ qua |
|---|:---:|:---:|---|
| Nền Backend và tài khoản | 66 | 0 | |
| Album | 139 | 0 | |
| Trợ lý | 128 | 1 | Cần khóa OpenAI |
| Thư viện | 55 | 1 | Cần Supabase Storage |
| Tìm kiếm | 28 | 0 | |
| Hợp đồng và liên module | 111 | 2 | API Google chưa triển khai |
| Worker, có PaddleOCR thật | 99 | 1 | Cần PE-Core |
| Nạp ranh giới tỉnh | 13 | 0 | |
| Android, unit test | 52 | 0 | |
| Android, chạy trên emulator API 36 | 4 | 1 | Cần API có dữ liệu riêng |

:::

### 2.5. Lỗi phát hiện khi tích hợp

::: {.spec-table .bug-table}

| Lỗi quan sát được | Nguyên nhân | Xử lý và kiểm lại |
|---|---|---|
| Ảnh điện thoại 12 MP mất khoảng 17 phút để nhận dạng chữ, rồi bị xử lý lại từ đầu. | OCR chạy trên ảnh nguyên cỡ, làm worker không kịp gia hạn quyền giữ việc. | Thu ảnh về cạnh dài tối đa 1280 điểm ảnh và đổi mô hình. Cùng ảnh còn khoảng 11 giây. |
| Không nạp được ranh giới 34 tỉnh vào PostGIS. | Dữ liệu An Giang có đường biên tự chạm nên không qua ràng buộc hợp lệ. | Chỉ sửa hình khi diện tích không đổi; hình sai thật vẫn bị từ chối. Đã nạp đủ và tra GPS ra Khánh Hòa. |
| Ảnh tải từ ứng dụng không có tỉnh và mất tên gốc. | Trình chọn ảnh Photo Picker của Android xóa GPS và đổi tên tệp. | Dùng trình chọn tệp của hệ thống. Cùng ảnh đó giữ tên gốc và được gán Khánh Hòa trên emulator API 36. |
| Ảnh chụp dọc nhiều chi tiết hoặc ảnh trên 40 MP có thể không bao giờ tìm được. | Worker gửi ảnh vượt giới hạn 20 MiB hoặc 40 triệu điểm ảnh của dịch vụ mô hình. | Thu ảnh phải mã hóa lại về cạnh dài 2048. Kiểm thử tự động với ảnh 12 MP chụp dọc và 48 MP đạt. |
| Đang dùng thì bị đăng xuất khi máy chủ bận lúc gia hạn phiên. | Ứng dụng xóa phiên với mọi lỗi gia hạn. | Chỉ xóa phiên khi máy chủ từ chối mã gia hạn (401), thêm kiểm thử. |
| Trợ lý kẹt ở “Đang tạo album…” nếu máy chủ dừng giữa chừng. | Màn hình chỉ tra trạng thái, không cho tiếp tục. | Sau khoảng 20 giây hiện nút tiếp tục bằng mã yêu cầu gốc, thêm kiểm thử. |
| Bỏ trống mật khẩu nhưng màn hình báo thiếu cả email và mật khẩu. | Màn hình đăng nhập dùng một thông báo chung. | Báo riêng dưới từng trường; chạy lại TC-U002-04 đạt. |
| Worker không kết nối được cơ sở dữ liệu khi cấu hình dùng `${DATABASE_URL}`. | Tệp `.env` được đọc nhưng biến lồng nhau không được thay giá trị. | Thay giá trị khi nạp cấu hình, thêm kiểm thử. |

:::

### 2.6. Giới hạn đã biết

- OCR có thể bỏ sót dấu hoặc ký tự tiếng Việt, nhất là chữ nhỏ; ví dụ “Hội An” có lúc đọc thành “Hi An”. Ảnh như vậy sẽ không xuất hiện khi tìm bằng từ khóa đúng.
- Mỗi tài khoản chỉ xử lý một lượt tìm hoặc một lượt trò chuyện tại một thời điểm. Yêu cầu gửi thêm nhận thông báo thử lại sau.

## 3. Danh sách test case

<!-- cases:list -->

::: {.spec-table .case-list}

| STT | Tên test case | Đối tượng | Ý nghĩa |
|:---:|---|---|---|
| 1 | TC-U002-01 Đăng nhập đúng tài khoản A | U002 Đăng nhập bằng email | Cấp phiên mới; thư viện mở ra là của A, không có ảnh của B. |
| 2 | TC-U002-02 Sai mật khẩu | U002 Đăng nhập bằng email | Báo “Email hoặc mật khẩu không đúng”; không cấp phiên. |
| 3 | TC-U002-03 Email chưa đăng ký | U002 Đăng nhập bằng email | Cùng mã lỗi và thông báo với ca sai mật khẩu; không tạo người dùng. |
| 4 | TC-U002-04 Bỏ trống trường bắt buộc | U002 Đăng nhập bằng email | Chỉ ra trường cần bổ sung và không gửi yêu cầu đăng nhập. |
| 5 | TC-U002-05 Mất mạng trước khi nhận phản hồi đăng nhập | U002 Đăng nhập bằng email | Báo mất kết nối, cho thử lại, không mở thư viện; có mạng lại thì đăng nhập được. |
| 6 | TC-U006-01 Tải một JPEG hợp lệ | U006 Tải ảnh lên | Lưu một ảnh; dung lượng đã dùng tăng đúng số byte; tải về đúng byte gốc. |
| 7 | TC-U006-02 Tệp đuôi JPG bị hỏng | U006 Tải ảnh lên | Báo lỗi ở mục đó; không có ảnh hoàn tất; dung lượng đã dùng không đổi. |
| 8 | TC-U006-03 Hai ảnh cùng tên | U006 Tải ảnh lên | Hai mã ảnh khác nhau; ảnh sau có “ (1)” trước đuôi; dung lượng tăng bằng tổng hai tệp. |
| 9 | TC-U006-04 Hai yêu cầu đồng thời vượt phần còn lại | U006 Tải ảnh lên | Một lô được nhận, lô kia bị từ chối; đã dùng + giữ chỗ không vượt hạn mức. |
| 10 | TC-U006-05 Một mục trong lô lỗi tạm thời rồi thử lại | U006 Tải ảnh lên | Mục một giữ nguyên mã ảnh; thử lại mục hai thành công; mỗi ảnh chỉ tính dung lượng một lần. |
| 11 | TC-U011-01 Tạo album với ảnh của mình | U011 Tạo album trực tiếp | Một album đúng tên, đúng hai ảnh đã chọn; dung lượng không đổi. |
| 12 | TC-U011-02 Tên chỉ có khoảng trắng | U011 Tạo album trực tiếp | Từ chối tên; không tạo album. |
| 13 | TC-U011-03 Trùng tên sau khi bỏ khoảng trắng | U011 Tạo album trực tiếp | Báo trùng tên; không tạo album thứ hai. |
| 14 | TC-U011-04 Chọn lẫn ảnh của tài khoản khác | U011 Tạo album trực tiếp | Từ chối; không có album hay liên kết dở dang; không lộ ảnh thuộc ai. |
| 15 | TC-U011-05 Mất phản hồi sau khi đã tạo, gửi lại cùng mã | U011 Tạo album trực tiếp | Cùng một album; không có album thứ hai. |
| 16 | TC-U016-01 Tìm bằng mô tả tiếng Việt | U016 Tìm kiếm trực tiếp | Ảnh biển đứng trước ảnh thác. |
| 17 | TC-U016-02 Chữ tiếng Việt kết hợp tỉnh và ngày | U016 Tìm kiếm trực tiếp | Mỗi bộ lọc chỉ trả ảnh thỏa điều kiện; khi kết hợp không tự bỏ điều kiện nào. |
| 18 | TC-U016-03 Lọc ngày chụp với ảnh thiếu EXIF | U016 Tìm kiếm trực tiếp | Có trong kết quả theo ngày tải lên; bị loại khi lọc theo ngày chụp. |
| 19 | TC-U016-04 Mô tả vượt 32 token sau khi dịch | U016 Tìm kiếm trực tiếp | 32 token được nhận; 33 token bị yêu cầu rút gọn, không tự cắt. |
| 20 | TC-U016-05 Không có ảnh phù hợp | U016 Tìm kiếm trực tiếp | Kết quả rỗng hợp lệ, không phải lỗi dịch vụ. |
| 21 | TC-U018-01 Xác nhận phiên bản hiện hành | U018 Tạo album qua tác nhân | Trước xác nhận không có album; sau xác nhận có đúng album và danh sách đã duyệt. |
| 22 | TC-U018-02 Hủy đề xuất | U018 Tạo album qua tác nhân | Không có album mới; đề xuất đã hủy không xác nhận được nữa. |
| 23 | TC-U018-03 Sửa danh sách rồi xác nhận phiên bản cũ | U018 Tạo album qua tác nhân | Phiên bản 1 bị từ chối; phiên bản 2 tạo album chỉ có ảnh đã giữ. |
| 24 | TC-U018-04 Lỗi tạm thời ở một ảnh sau khi tạo album | U018 Tạo album qua tác nhân | Trả PARTIAL và giữ ảnh đã thêm; thử lại thêm ảnh còn thiếu vào đúng album đó. |
| 25 | TC-U018-05 Mất phản hồi xác nhận, gửi lại và bấm hai lần | U018 Tạo album qua tác nhân | Mọi mã đều trỏ về một yêu cầu chính thức; chỉ có một album. |

:::

<!-- /cases:list -->

## 4. Đặc tả test case

<!-- cases:specs -->

### 4.1. U002 – Đăng nhập bằng email

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U002-01** – Đăng nhập đúng tài khoản A |
| Related Use case | U002 – Đăng nhập bằng email |
| Context | Tài khoản A và B đã được tạo; B vừa tải một ảnh. |
| Input Data | Email và mật khẩu đúng của A. |
| Expected Output | Cấp phiên mới; thư viện mở ra là của A, không có ảnh của B. |
| Test steps | 1. B tải một ảnh.<br>2. Đăng nhập A.<br>3. Đọc /me.<br>4. Mở toàn bộ thư viện và đối chiếu. |
| Actual Output | HTTP 200; /me là Demo A; thư viện có 72 ảnh, không có ảnh của B. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U002-02** – Sai mật khẩu |
| Related Use case | U002 – Đăng nhập bằng email |
| Context | Tài khoản A tồn tại. |
| Input Data | Email đúng của A, mật khẩu sai. |
| Expected Output | Báo “Email hoặc mật khẩu không đúng”; không cấp phiên. |
| Test steps | 1. Đếm phiên trong CSDL.<br>2. Đăng nhập với mật khẩu sai.<br>3. Đếm lại. |
| Actual Output | HTTP 401 INVALID_CREDENTIALS: “Email hoặc mật khẩu không đúng.”; số phiên không đổi. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U002-03** – Email chưa đăng ký |
| Related Use case | U002 – Đăng nhập bằng email |
| Context | Không có tài khoản nào dùng email thử. |
| Input Data | Email lạ, mật khẩu bất kỳ. |
| Expected Output | Cùng mã lỗi và thông báo với ca sai mật khẩu; không tạo người dùng. |
| Test steps | 1. Đăng nhập bằng email lạ.<br>2. So phản hồi với ca sai mật khẩu.<br>3. Đếm người dùng. |
| Actual Output | HTTP 401 INVALID_CREDENTIALS, nội dung giống hệt ca sai mật khẩu; số người dùng không đổi. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U002-04** – Bỏ trống trường bắt buộc |
| Related Use case | U002 – Đăng nhập bằng email |
| Context | Ứng dụng ở màn hình đăng nhập. |
| Input Data | Để trống cả hai trường; sau đó chỉ điền email. |
| Expected Output | Chỉ ra trường cần bổ sung và không gửi yêu cầu đăng nhập. |
| Test steps | 1. Bấm Đăng nhập khi để trống.<br>2. Đọc thông báo tại từng trường.<br>3. Điền email, bấm lại. |
| Actual Output | Để trống cả hai: báo “Vui lòng nhập email.” và “Vui lòng nhập mật khẩu.” ngay dưới từng trường. Chỉ điền email: chỉ còn báo ở trường mật khẩu. Ca chạy khi đã ngắt đường tới máy chủ mà không hiện lỗi kết nối, nên ứng dụng không gửi yêu cầu. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U002-05** – Mất mạng trước khi nhận phản hồi đăng nhập |
| Related Use case | U002 – Đăng nhập bằng email |
| Context | Ứng dụng ở màn hình đăng nhập; đường tới máy chủ bị ngắt. |
| Input Data | Email và mật khẩu đúng của A. |
| Expected Output | Báo mất kết nối, cho thử lại, không mở thư viện; có mạng lại thì đăng nhập được. |
| Test steps | 1. Ngắt kết nối.<br>2. Đăng nhập.<br>3. Đọc thông báo.<br>4. Nối lại.<br>5. Bấm Đăng nhập lần nữa. |
| Actual Output | Khi ngắt đường tới máy chủ: báo “Mất kết nối. Bạn có thể thử lại.”, vẫn ở màn hình đăng nhập, số phiên trong CSDL không đổi. Nối lại và bấm Đăng nhập: mở thư viện của A, số phiên tăng 1. |
| Result | **Passed** |

:::

### 4.2. U006 – Tải ảnh lên

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U006-01** – Tải một JPEG hợp lệ |
| Related Use case | U006 – Tải ảnh lên |
| Context | A đã đăng nhập, còn hạn mức. |
| Input Data | Một tệp JPEG hợp lệ tạo ngay trước khi chạy. |
| Expected Output | Lưu một ảnh; dung lượng đã dùng tăng đúng số byte; tải về đúng byte gốc. |
| Test steps | 1. Ghi hạn mức.<br>2. Tải ảnh.<br>3. Ghi lại hạn mức.<br>4. Mở URL ký và so byte. |
| Actual Output | Đã dùng tăng 1831 byte, bằng kích thước tệp; byte tải về khớp bản gốc. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U006-02** – Tệp đuôi JPG bị hỏng |
| Related Use case | U006 – Tải ảnh lên |
| Context | A đã đăng nhập, còn hạn mức. |
| Input Data | `demo/fixtures/images/invalid/corrupt.jpg`. |
| Expected Output | Báo lỗi ở mục đó; không có ảnh hoàn tất; dung lượng đã dùng không đổi. |
| Test steps | 1. Ghi dung lượng và số ảnh.<br>2. Giữ chỗ, gửi tệp hỏng.<br>3. Đọc lại. |
| Actual Output | HTTP 422 INVALID_IMAGE: “Không nhận dạng được ảnh JPEG/PNG.”; số ảnh và dung lượng đã dùng không đổi. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U006-03** – Hai ảnh cùng tên |
| Related Use case | U006 – Tải ảnh lên |
| Context | A đã đăng nhập; tên thử chưa có trong thư viện. |
| Input Data | Hai JPEG khác byte, cùng tên. |
| Expected Output | Hai mã ảnh khác nhau; ảnh sau có “ (1)” trước đuôi; dung lượng tăng bằng tổng hai tệp. |
| Test steps | 1. Tải lần lượt hai tệp cùng tên.<br>2. Đọc tên, mã ảnh và dung lượng. |
| Actual Output | Hai mã khác nhau; tên “bien be5403.jpg” và “bien be5403 (1).jpg”; dung lượng tăng 3665 byte, bằng tổng hai tệp. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U006-04** – Hai yêu cầu đồng thời vượt phần còn lại |
| Related Use case | U006 – Tải ảnh lên |
| Context | B đã đăng nhập; phần còn lại đủ cho một lô, không đủ cho hai. |
| Input Data | Hai lô gửi cùng lúc, mỗi lô chiếm khoảng 60% phần còn lại. |
| Expected Output | Một lô được nhận, lô kia bị từ chối; đã dùng + giữ chỗ không vượt hạn mức. |
| Test steps | 1. Đọc hạn mức.<br>2. Hai luồng giữ chỗ cùng lúc.<br>3. Đọc lại hạn mức. |
| Actual Output | HTTP 200 và 507; đã dùng + giữ chỗ = 62919688 ≤ 104857600 byte. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U006-05** – Một mục trong lô lỗi tạm thời rồi thử lại |
| Related Use case | U006 – Tải ảnh lên |
| Context | A đã đăng nhập; nơi lưu tệp được cấu hình lỗi đúng một lần khi ghi mục hai. |
| Input Data | Lô gồm hai JPEG. |
| Expected Output | Mục một giữ nguyên mã ảnh; thử lại mục hai thành công; mỗi ảnh chỉ tính dung lượng một lần. |
| Test steps | 1. Giữ chỗ.<br>2. Gửi mục một.<br>3. Gửi mục hai khi bị lỗi.<br>4. Gửi lại cả hai mục. |
| Actual Output | Mục hai: HTTP 503 STORAGE_UNAVAILABLE, gửi lại được HTTP 200; mục một giữ mã cũ; dung lượng tăng 3665 byte, bằng tổng hai tệp. |
| Result | **Passed** |

:::

### 4.3. U011 – Tạo album trực tiếp

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U011-01** – Tạo album với ảnh của mình |
| Related Use case | U011 – Tạo album trực tiếp |
| Context | A có hai ảnh. |
| Input Data | Tên chưa dùng và hai mã ảnh của A. |
| Expected Output | Một album đúng tên, đúng hai ảnh đã chọn; dung lượng không đổi. |
| Test steps | 1. Tải hai ảnh.<br>2. Ghi dung lượng.<br>3. Tạo album.<br>4. Mở album. |
| Actual Output | HTTP 201; album đúng tên, đúng 2 ảnh đã chọn; dung lượng không đổi. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U011-02** – Tên chỉ có khoảng trắng |
| Related Use case | U011 – Tạo album trực tiếp |
| Context | A đã đăng nhập. |
| Input Data | Tên gồm ba dấu cách. |
| Expected Output | Từ chối tên; không tạo album. |
| Test steps | 1. Đếm album.<br>2. Gửi tên toàn khoảng trắng.<br>3. Đếm lại. |
| Actual Output | HTTP 422 INVALID_ALBUM_NAME: “Tên album phải có 1–255 ký tự sau trim.”; số album không đổi. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U011-03** – Trùng tên sau khi bỏ khoảng trắng |
| Related Use case | U011 – Tạo album trực tiếp |
| Context | A có sẵn một album. |
| Input Data | Cùng tên, thêm dấu cách ở đầu và cuối. |
| Expected Output | Báo trùng tên; không tạo album thứ hai. |
| Test steps | 1. Tạo album.<br>2. Gửi tên có khoảng trắng thừa bằng mã yêu cầu mới.<br>3. Đếm album. |
| Actual Output | HTTP 409 ALBUM_NAME_EXISTS: “Tên album đã tồn tại.”; số album không đổi. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U011-04** – Chọn lẫn ảnh của tài khoản khác |
| Related Use case | U011 – Tạo album trực tiếp |
| Context | A và B mỗi người có một ảnh. |
| Input Data | Danh sách gồm ảnh của A và ảnh của B. |
| Expected Output | Từ chối; không có album hay liên kết dở dang; không lộ ảnh thuộc ai. |
| Test steps | 1. Tải ảnh cho A và B.<br>2. A tạo album với cả hai mã.<br>3. So với mã không tồn tại.<br>4. Đếm. |
| Actual Output | HTTP 404 PHOTO_UNAVAILABLE, giống hệt phản hồi với mã ảnh không tồn tại; không thêm album hay liên kết. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U011-05** – Mất phản hồi sau khi đã tạo, gửi lại cùng mã |
| Related Use case | U011 – Tạo album trực tiếp |
| Context | A đã đăng nhập; phản hồi lần đầu bị bỏ. |
| Input Data | Cùng mã yêu cầu và cùng nội dung, gửi hai lần. |
| Expected Output | Cùng một album; không có album thứ hai. |
| Test steps | 1. Gửi yêu cầu, bỏ phản hồi.<br>2. Gửi lại nguyên yêu cầu.<br>3. Đếm album. |
| Actual Output | Hai lần trả cùng một album; số album tăng đúng 1. |
| Result | **Passed** |

:::

### 4.4. U016 – Tìm kiếm trực tiếp

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U016-01** – Tìm bằng mô tả tiếng Việt |
| Related Use case | U016 – Tìm kiếm trực tiếp |
| Context | A có ảnh biển Nha Trang và ảnh thác Datanla đã phân tích xong. |
| Input Data | Mô tả “biển”. |
| Expected Output | Ảnh biển đứng trước ảnh thác. |
| Test steps | 1. Tải hai ảnh thật.<br>2. Chờ worker.<br>3. Tìm.<br>4. Ghi hạng từng ảnh. |
| Actual Output | Ảnh biển hạng 55/58; ảnh thác không có trong kết quả. |
| Result | **Chờ PE-Core** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U016-02** – Chữ tiếng Việt kết hợp tỉnh và ngày |
| Related Use case | U016 – Tìm kiếm trực tiếp |
| Context | A có ảnh chữ “ĐÀ LẠT 2026” không GPS và ảnh biển có GPS ở Khánh Hòa, chụp ngày 27/01/2024. |
| Input Data | Từ khóa “Đà Lạt”; rồi tỉnh Khánh Hòa với ngày chụp 27/01/2024; rồi cả hai. |
| Expected Output | Mỗi bộ lọc chỉ trả ảnh thỏa điều kiện; khi kết hợp không tự bỏ điều kiện nào. |
| Test steps | 1. Tải hai ảnh.<br>2. Chờ OCR và tra tỉnh từ GPS.<br>3. Tìm ba lượt. |
| Actual Output | Từ khóa: có ảnh chữ, không có ảnh biển. Tỉnh và ngày: có ảnh biển, không có ảnh chữ. Kết hợp: 0 ảnh. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U016-03** – Lọc ngày chụp với ảnh thiếu EXIF |
| Related Use case | U016 – Tìm kiếm trực tiếp |
| Context | A có ảnh không có EXIF, vừa tải hôm nay. |
| Input Data | Ngày hôm nay, lần lượt theo ngày tải lên và theo ngày chụp. |
| Expected Output | Có trong kết quả theo ngày tải lên; bị loại khi lọc theo ngày chụp. |
| Test steps | 1. Tải ảnh thiếu EXIF.<br>2. Chờ worker.<br>3. Tìm theo hai loại ngày. |
| Actual Output | Có trong kết quả theo ngày tải lên, không có trong kết quả theo ngày chụp. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U016-04** – Mô tả vượt 32 token sau khi dịch |
| Related Use case | U016 – Tìm kiếm trực tiếp |
| Context | Dịch vụ mô hình đang chạy. |
| Input Data | Mô tả 32 token và 33 token. |
| Expected Output | 32 token được nhận; 33 token bị yêu cầu rút gọn, không tự cắt. |
| Test steps | 1. Tìm với hai mô tả.<br>2. So phản hồi. |
| Actual Output | Theo bộ đếm thay thế: 32 token HTTP 200; 33 token HTTP 422 QUERY_TOO_LONG: “Hãy rút gọn mô tả.”. |
| Result | **Chờ PE-Core** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U016-05** – Không có ảnh phù hợp |
| Related Use case | U016 – Tìm kiếm trực tiếp |
| Context | A có ảnh đã phân tích; không ảnh nào có chữ cần tìm. |
| Input Data | Một chuỗi ngẫu nhiên làm từ khóa chữ. |
| Expected Output | Kết quả rỗng hợp lệ, không phải lỗi dịch vụ. |
| Test steps | 1. Tìm bằng chuỗi ngẫu nhiên.<br>2. Đọc trạng thái. |
| Actual Output | HTTP 200, trạng thái EMPTY, 0 ảnh. |
| Result | **Passed** |

:::

### 4.5. U018 – Tạo album qua tác nhân

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U018-01** – Xác nhận phiên bản hiện hành |
| Related Use case | U018 – Tạo album qua tác nhân |
| Context | A có hai ảnh và một đề xuất đang chờ. |
| Input Data | Câu “Tạo album … từ các ảnh đã chọn” cùng hai ảnh đã chọn. |
| Expected Output | Trước xác nhận không có album; sau xác nhận có đúng album và danh sách đã duyệt. |
| Test steps | 1. Nhắn trợ lý.<br>2. Đếm album.<br>3. Xác nhận.<br>4. Mở album. |
| Actual Output | Trước xác nhận: không có album mới. Sau xác nhận: SUCCEEDED, đúng tên và 2 ảnh đã duyệt. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U018-02** – Hủy đề xuất |
| Related Use case | U018 – Tạo album qua tác nhân |
| Context | A có đề xuất đang chờ. |
| Input Data | Hủy đúng phiên bản; sau đó thử xác nhận. |
| Expected Output | Không có album mới; đề xuất đã hủy không xác nhận được nữa. |
| Test steps | 1. Lập đề xuất.<br>2. Hủy.<br>3. Thử xác nhận.<br>4. Đếm album. |
| Actual Output | Đề xuất CANCELLED; xác nhận sau đó bị từ chối (HTTP 409 PROPOSAL_NOT_PENDING); không có album mới. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U018-03** – Sửa danh sách rồi xác nhận phiên bản cũ |
| Related Use case | U018 – Tạo album qua tác nhân |
| Context | A có đề xuất phiên bản 1 gồm hai ảnh. |
| Input Data | Sửa còn một ảnh; xác nhận phiên bản 1 rồi phiên bản 2. |
| Expected Output | Phiên bản 1 bị từ chối; phiên bản 2 tạo album chỉ có ảnh đã giữ. |
| Test steps | 1. Lập đề xuất.<br>2. Sửa.<br>3. Xác nhận bản cũ.<br>4. Xác nhận bản mới.<br>5. Mở album. |
| Actual Output | Phiên bản 1 bị từ chối (HTTP 409 PROPOSAL_VERSION_CONFLICT), chưa có album. Phiên bản 2: album có đúng 1 ảnh đã giữ. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U018-04** – Lỗi tạm thời ở một ảnh sau khi tạo album |
| Related Use case | U018 – Tạo album qua tác nhân |
| Context | Cơ sở dữ liệu được cấu hình lỗi khi thêm ảnh thứ hai. |
| Input Data | Đề xuất hai ảnh; sau đó thử lại bằng mã yêu cầu gốc. |
| Expected Output | Trả PARTIAL và giữ ảnh đã thêm; thử lại thêm ảnh còn thiếu vào đúng album đó. |
| Test steps | 1. Gắn lỗi.<br>2. Xác nhận.<br>3. Gỡ lỗi.<br>4. Thử lại.<br>5. Đếm album và ảnh. |
| Actual Output | PARTIAL: ảnh 1 xong, ảnh 2 lỗi. Thử lại: SUCCEEDED, cùng album, đủ 2 ảnh; số album tăng đúng 1. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U018-05** – Mất phản hồi xác nhận, gửi lại và bấm hai lần |
| Related Use case | U018 – Tạo album qua tác nhân |
| Context | A có đề xuất đang chờ; phản hồi đầu tiên bị bỏ. |
| Input Data | Hai xác nhận đồng thời khác mã yêu cầu, rồi gửi lại mã đầu tiên. |
| Expected Output | Mọi mã đều trỏ về một yêu cầu chính thức; chỉ có một album. |
| Test steps | 1. Hai luồng xác nhận cùng lúc.<br>2. Tra từng mã.<br>3. Gửi lại.<br>4. Đếm album. |
| Actual Output | Hai mã tra ra cùng yêu cầu và cùng album, SUCCEEDED; gửi lại không đổi; số album tăng đúng 1. |
| Result | **Passed** |

:::

<!-- /cases:specs -->

## 5. Ảnh màn hình khi chạy

::: {.screen-shot}

![TC-U002-04: báo từng trường còn thiếu](evidence/local-stack/screens/TC-U002-04-a.png)

:::

::: {.screen-shot}

![TC-U002-05: mất kết nối khi đăng nhập](evidence/local-stack/screens/TC-U002-05-a.png)

:::

::: {.screen-shot}

![Tải ảnh từ ứng dụng](evidence/local-stack/screens/tai-anh.png)

:::

::: {.screen-shot}

![Đề xuất album chờ xác nhận](evidence/local-stack/screens/de-xuat-album.png)

:::
