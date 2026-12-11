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
| 24120505 | Ngô Nguyễn Đông Quân | 25% | Quan |
| 24120499 | Nguyễn Phạm Xuân Cương | 25% | Cuong |
| 24120501 | Nguyễn Lê Thanh Huy | 25% | Huy |
| 24120214 | Nguyễn Ngọc Phúc | 25% | Phuc |

## 2. Kế hoạch kiểm thử

### 2.1. Mục tiêu kiểm thử

- Xác nhận năm chức năng chính hoạt động đúng đặc tả Use case.
- Bảo đảm ảnh và album của một tài khoản không lộ sang tài khoản khác.
- Bảo đảm thao tác bị gửi lại, do mất mạng hoặc bấm hai lần, không ghi dữ liệu hai lần.
- Phát hiện và sửa lỗi khi ghép ứng dụng, Backend và các dịch vụ bên ngoài.

### 2.2. Phạm vi kiểm thử

Hệ thống được kiểm thử gồm ứng dụng Android, API Backend, tiến trình phân tích ảnh, dịch vụ mã hóa ảnh và cơ sở dữ liệu. Nhóm viết 25 test case cho năm chức năng, mỗi chức năng năm ca:

- U002 – Đăng nhập bằng email;
- U006 – Tải ảnh lên;
- U011 – Tạo album trực tiếp;
- U016 – Tìm kiếm trực tiếp;
- U018 – Tạo album qua tác nhân.

Đăng ký, khôi phục mật khẩu, đăng nhập Google và các thao tác U019–U024 của tác nhân nằm ngoài phạm vi.

### 2.3. Kỹ thuật kiểm thử

::: {.spec-table .technique-table}

| Kỹ thuật | Đối tượng áp dụng | Nội dung kiểm |
|---|---|---|
| Rà soát tài liệu | Đặc tả Use case, bản thiết kế, đặc tả API | Đối chiếu mỗi test case với Use case và điều kiện đạt. |
| Kiểm thử giao tiếp API | Backend và ứng dụng Android | Đặc tả API hợp lệ; dữ liệu Backend trả về đúng dạng ứng dụng đọc được. |
| Phân hoạch tương đương | U002, U006, U011, U016 | Nhóm hợp lệ và không hợp lệ: mật khẩu, tệp ảnh hỏng, tên album trống, ảnh của người khác. |
| Phân tích giá trị biên | U006, U016 | Hạn mức dung lượng vừa đủ và vượt 1 byte; mô tả 32 và 33 token. |
| Chuyển trạng thái | U018, hàng đợi phân tích ảnh | Đề xuất chờ, hủy, sửa phiên bản, thực hiện một phần, thử lại; nhận việc và hết hạn giữ việc. |
| Kiểm thử cạnh tranh | U006, U018 | Hai yêu cầu giữ chỗ cùng lúc; hai lần xác nhận cùng lúc. |
| Giả lập lỗi | U006, U011, U018 | Nơi lưu tệp lỗi một lần; cơ sở dữ liệu lỗi ở một ảnh; mất phản hồi rồi gửi lại cùng mã yêu cầu. |
| Kiểm thử phân quyền | Ảnh, album, hội thoại, đề xuất, lượt tìm, yêu cầu | Tài khoản B không đọc hoặc dùng được dữ liệu của tài khoản A. |
| Kiểm thử đầu cuối | Ứng dụng Android và toàn bộ dịch vụ | Đăng nhập, tải ảnh, chờ phân tích, tìm, trò chuyện, xác nhận đề xuất. |

:::

### 2.4. Môi trường kiểm thử

Nhóm kiểm thử trên hai môi trường. Môi trường tích hợp chạy trên máy phát triển, dùng dịch vụ giả lập thay cho các dịch vụ bên ngoài để kiểm tra nghiệp vụ và các tình huống lỗi. Môi trường demo dùng điện thoại và dịch vụ thật.

**Môi trường tích hợp**

<!-- cases:environment -->

::: {.spec-table .case-spec}

| Mục | Giá trị |
|---|---|
| Phiên bản mã | Nhánh dev, commit `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Thời gian chạy | 11/12/2026, 19:04 |
| Cơ sở dữ liệu | PostgreSQL 17.6, PostGIS 3.3.7, pgvector 0.8.2 |
| Thành phần thật | API Backend, cơ sở dữ liệu, tiến trình phân tích ảnh, PaddleOCR, ranh giới 34 tỉnh |
| Dịch vụ giả lập | Lưu ảnh: thư mục trên đĩa thay Supabase Storage. Hiểu câu và dịch: mẫu câu cố định thay OpenAI. Mã hóa ảnh: vector theo màu thay PE-Core-L14-336. |

:::

<!-- /cases:environment -->

**Môi trường demo**

::: {.spec-table .case-spec}

| Mục | Giá trị |
|---|---|
| Thiết bị | Điện thoại OPPO CPH2743, Android 16 |
| Máy chủ | Laptop có GPU RTX 2050, điện thoại truy cập qua HTTPS |
| Thời gian chạy | 10/12/2026 và 11/12/2026 |
| Dịch vụ thật | Supabase (cơ sở dữ liệu và lưu ảnh), OpenAI (hiểu câu và dịch), PE-Core-L14-336 (mã hóa ảnh) |

:::

**Phân bổ test case**

::: {.spec-table .case-spec}

| Mục | Giá trị |
|---|---|
| Điện thoại và dịch vụ thật | TC-U016-01, TC-U016-03, TC-U016-05 |
| Mô hình thật trên GPU | TC-U016-04, chạy trên RTX 2050 và RTX 3050 ngày 08/12/2026, dùng câu tiếng Anh cố định |
| Ứng dụng trên máy ảo Android | TC-U002-04, TC-U002-05, chạy ngày 08/12/2026 |
| Môi trường tích hợp | 19 ca còn lại |

:::

### 2.5. Tiêu chí chấp nhận

Một test case được ghi **Passed** khi kết quả thực tế khớp toàn bộ kết quả mong đợi, ngược lại ghi **Failed**. Hệ thống đạt yêu cầu khi:

- cả 25 test case có kết quả Passed;
- không còn lỗi làm lộ dữ liệu giữa hai tài khoản, mất ảnh hoặc ghi dữ liệu hai lần.

### 2.6. Phân công kiểm thử

::: {.spec-table .technique-table}

| Chức năng | Người viết và chạy chính | Người kiểm tra chéo |
|---|---|---|
| U002 Đăng nhập bằng email | Nguyễn Phạm Xuân Cương | Nguyễn Lê Thanh Huy |
| U006 Tải ảnh lên | Nguyễn Ngọc Phúc | Nguyễn Phạm Xuân Cương |
| U011 Tạo album trực tiếp | Ngô Nguyễn Đông Quân | Nguyễn Lê Thanh Huy |
| U016 Tìm kiếm trực tiếp | Nguyễn Lê Thanh Huy | Nguyễn Ngọc Phúc |
| U018 Tạo album qua tác nhân | Ngô Nguyễn Đông Quân | Nguyễn Phạm Xuân Cương |

:::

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
| Actual Output | HTTP 200; /me là Demo A; thư viện có 0 ảnh, không có ảnh của B. |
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
| Actual Output | Đã dùng tăng 1833 byte, bằng kích thước tệp; byte tải về khớp bản gốc. |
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
| Actual Output | Hai mã khác nhau; tên “bien 430867.jpg” và “bien 430867 (1).jpg”; dung lượng tăng 3662 byte, bằng tổng hai tệp. |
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
| Actual Output | HTTP 200 và 507; đã dùng + giữ chỗ = 62915292 ≤ 104857600 byte. |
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
| Actual Output | Mục hai: HTTP 503 STORAGE_UNAVAILABLE, gửi lại được HTTP 200; mục một giữ mã cũ; dung lượng tăng 3664 byte, bằng tổng hai tệp. |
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
| Context | A đã đăng nhập; thư viện có năm ảnh đã phân tích xong, trong đó có một ảnh biển và một ảnh thác nước. |
| Input Data | Mô tả “biển”. |
| Expected Output | Ảnh biển đứng trước ảnh thác. |
| Test steps | 1. Mở màn hình Tìm kiếm.<br>2. Nhập mô tả “biển”.<br>3. Bấm Tìm.<br>4. Đọc thứ tự ảnh. |
| Actual Output | Kết quả có một ảnh là ảnh biển, đứng hạng 1. Ảnh thác không xuất hiện. |
| Result | **Passed** |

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
| Context | A có năm ảnh không có thông tin ngày chụp, đều tải lên ngày 10/12/2026. |
| Input Data | Ngày 10/12/2026, lần lượt theo ngày tải lên và theo ngày chụp. |
| Expected Output | Có trong kết quả theo ngày tải lên; bị loại khi lọc theo ngày chụp. |
| Test steps | 1. Mở màn hình Tìm kiếm.<br>2. Lọc theo ngày tải lên.<br>3. Lọc theo ngày chụp.<br>4. So hai kết quả. |
| Actual Output | Theo ngày tải lên: có đủ 5 ảnh. Theo ngày chụp: báo “Không có ảnh phù hợp”. |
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
| Actual Output | Mô tả 32 token được nhận (HTTP 200). Mô tả 33 token bị từ chối với yêu cầu rút gọn (HTTP 422 QUERY_TOO_LONG). Hai máy RTX 2050 và RTX 3050 cho kết quả như nhau. |
| Result | **Passed** |

:::

::: {.spec-table .case-spec}

| Mục | Nội dung |
|---|---|
| Test case | **TC-U016-05** – Không có ảnh phù hợp |
| Related Use case | U016 – Tìm kiếm trực tiếp |
| Context | A có ảnh đã phân tích; không ảnh nào có chữ cần tìm. |
| Input Data | Từ khóa chữ “zqxjvkw90417”. |
| Expected Output | Kết quả rỗng hợp lệ, không phải lỗi dịch vụ. |
| Test steps | 1. Mở màn hình Tìm kiếm.<br>2. Nhập từ khóa.<br>3. Bấm Tìm.<br>4. Đọc thông báo. |
| Actual Output | Màn hình báo “Không có ảnh phù hợp”. API trả HTTP 200, trạng thái EMPTY, 0 ảnh. |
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

## 5. Kết quả kiểm thử

### 5.1. Kết quả tổng hợp

Cả 25 test case đều đạt.

<!-- cases:summary -->

::: {.spec-table .case-summary}

| Chức năng | Số ca | Passed |
|---|:---:|:---:|
| U002 Đăng nhập bằng email | 5 | 5 |
| U006 Tải ảnh lên | 5 | 5 |
| U011 Tạo album trực tiếp | 5 | 5 |
| U016 Tìm kiếm trực tiếp | 5 | 5 |
| U018 Tạo album qua tác nhân | 5 | 5 |
| **Tổng** | **25** | **25** |

:::

<!-- /cases:summary -->

### 5.2. Kiểm thử tự động

Ngoài 25 test case, nhóm viết các bộ kiểm thử tự động. Các bộ này được chạy lại ngày 11/12/2026, trừ bộ chạy trên máy ảo. Không có kiểm thử nào thất bại.

::: {.spec-table .regression-table}

| Bộ kiểm thử | Đạt | Bỏ qua | Lý do bỏ qua |
|---|:---:|:---:|---|
| Nền Backend và tài khoản | 66 | 0 | |
| Album | 139 | 0 | |
| Trợ lý | 138 | 1 | Cần khóa OpenAI |
| Thư viện | 61 | 1 | Cần Supabase Storage |
| Tìm kiếm | 28 | 0 | |
| Giao tiếp API và liên module | 111 | 2 | Đăng nhập Google nằm ngoài phạm vi |
| Phân tích ảnh | 100 | 1 | Cần PE-Core |
| Dịch vụ mã hóa ảnh | 3 | 0 | |
| Nạp ranh giới tỉnh | 18 | 0 | |
| Android, kiểm thử đơn vị | 81 | 0 | |
| Android, trên máy ảo (08/12) | 4 | 1 | Cần API có dữ liệu riêng |

:::

### 5.3. Lỗi đã phát hiện và sửa

::: {.spec-table .bug-table}

| Lỗi | Nguyên nhân | Cách sửa và kết quả |
|---|---|---|
| Nhận dạng chữ trong một ảnh điện thoại 12 MP mất khoảng 17 phút. | Hệ thống nhận dạng trên ảnh nguyên cỡ. | Thu nhỏ ảnh trước khi nhận dạng. Cùng ảnh đó còn khoảng 11 giây. |
| Tìm ảnh bằng mô tả có lúc bỏ sót ảnh đúng. Trong chín lượt tìm “biển”, một lượt không ra ảnh. | Ngưỡng tương đồng 0,20 quá cao với mô hình PE-Core. | Đo lại trên 911 ảnh có nhãn và hạ ngưỡng xuống 0,16. Tỷ lệ tìm thấy ảnh đúng tăng từ 26% lên 74%. |
| Ảnh chụp dọc nhiều chi tiết hoặc ảnh trên 40 MP không bao giờ tìm được. | Ảnh gửi đi vượt giới hạn của dịch vụ mã hóa ảnh. | Thu nhỏ ảnh trước khi gửi. Ảnh 12 MP chụp dọc và ảnh 48 MP đã xử lý được. |
| Không tải lên được một số ảnh .jpg chụp bằng điện thoại. | Tệp chứa thêm một ảnh phụ nên hệ thống không nhận ra là JPEG. | Đọc ảnh chính và bỏ qua ảnh phụ. Đã thêm kiểm thử. |
| Ảnh tải từ ứng dụng mất tên gốc và không xác định được tỉnh. | Trình chọn ảnh của Android xóa vị trí và đổi tên tệp. | Chuyển sang trình chọn tệp của hệ thống. Ảnh thử giữ được tên và nhận đúng tỉnh Khánh Hòa. |
| Không nạp được ranh giới 34 tỉnh. | Đường biên của An Giang trong dữ liệu gốc tự cắt nhau. | Sửa hình khi nạp dữ liệu. Đã nạp đủ 34 tỉnh. |
| Người dùng bị đăng xuất khi máy chủ bận. | Ứng dụng xóa phiên với mọi lỗi khi gia hạn. | Chỉ xóa phiên khi máy chủ từ chối gia hạn. Đã thêm kiểm thử. |
| Đổi tài khoản khi đang tải ảnh thì ảnh còn lại có thể vào nhầm tài khoản mới. | Ứng dụng không kiểm tra phiên đã đổi giữa chừng. | Dừng tải khi đổi tài khoản và báo cho người dùng. Đã thêm kiểm thử. |
| Ảnh nguồn đã bị xóa nhưng ứng dụng chỉ báo lỗi chung và vẫn cho thử lại. | Ứng dụng không phân biệt lỗi đọc tệp với lỗi tạm thời. | Báo riêng lỗi không đọc được ảnh, chỉ cho thử lại với lỗi tạm thời. Đã thêm kiểm thử. |
| Bỏ trống mật khẩu nhưng màn hình báo thiếu cả email. | Hai trường dùng chung một thông báo. | Báo lỗi riêng từng trường. TC-U002-04 đạt. |
| Thông báo lỗi cũ vẫn hiện sau khi người dùng sửa trường đăng nhập. | Trạng thái lỗi không được xóa khi nhập lại. | Xóa lỗi khi sửa trường và khóa trường khi đang gửi. Đã kiểm tra trên điện thoại. |
| Câu “tạo album Biển từ ảnh này” có lúc bị hiểu thành thêm ảnh vào album có sẵn. | Mô hình ngôn ngữ trả kết quả lệch. | Máy chủ kiểm tra lại ý định theo câu người dùng. Đã thêm kiểm thử. |
| Hỏi tiếp “chỉ lấy ảnh có chữ” sau khi tìm “đồ ăn” có lúc làm mất điều kiện “đồ ăn”. | Mô hình ngôn ngữ xóa điều kiện dù người dùng không yêu cầu. | Chỉ xóa điều kiện khi câu có ý bỏ. Thử lại tám lượt đều giữ đúng điều kiện. |
| Khi tạo album mới, trợ lý hỏi cả “Chọn album” lẫn “Tên album”. | Trợ lý không lọc câu hỏi theo thao tác. | Chỉ hỏi thông tin thao tác đó cần. Đã thêm kiểm thử. |
| Trợ lý kẹt ở “Đang tạo album…” nếu máy chủ dừng giữa chừng. | Màn hình không có cách tiếp tục. | Sau khoảng 20 giây hiện nút tiếp tục, không tạo trùng album. Đã thêm kiểm thử. |
| Tiến trình phân tích ảnh không kết nối được cơ sở dữ liệu. | Biến lồng nhau trong tệp cấu hình không được thay giá trị. | Thay giá trị khi nạp cấu hình. Đã thêm kiểm thử. |

:::

### 5.4. Giới hạn của hệ thống

- Chữ nhỏ hoặc mờ trong ảnh có thể bị nhận dạng sai dấu, nên tìm theo từ khóa có thể bỏ sót ảnh.
- Trợ lý có thể hiểu khác nhau với cùng một câu, nhất là câu gõ không dấu. Với thao tác tạo album, người dùng luôn xem lại và xác nhận trước khi hệ thống thực hiện.
- Khi tìm bằng cả mô tả và từ khóa chữ, ảnh khớp một trong hai vẫn được trả về; ảnh khớp cả hai được xếp trước.
- Ảnh không còn ngày chụp hoặc vị trí, như ảnh gửi qua ứng dụng nhắn tin, không lọc được theo ngày chụp hoặc tỉnh.
- Khi Android đóng ứng dụng chạy nền, người dùng phải đăng nhập lại.

## 6. Ảnh màn hình kết quả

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

::: {.screen-shot}

![TC-U016-01: tìm “biển”](evidence/TC-U016-01/phone-search-bien-20261210.png)

:::

::: {.screen-shot}

![TC-U016-03: lọc theo ngày tải lên](evidence/demo-phone-20261211/tc-u016-03-ngay-tai-len.png)

:::

::: {.screen-shot}

![TC-U016-03: lọc theo ngày chụp](evidence/demo-phone-20261211/tc-u016-03-ngay-chup.png)

:::

::: {.screen-shot}

![TC-U016-05: không có ảnh phù hợp](evidence/demo-phone-20261211/tc-u016-05-khong-co-anh.png)

:::

::: {.screen-shot}

![Trợ lý tìm ảnh biển](evidence/demo-phone-20261211/tro-ly-tim-anh-bien.png)

:::
