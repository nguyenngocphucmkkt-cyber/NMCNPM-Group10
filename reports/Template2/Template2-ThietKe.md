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

Hệ thống gồm ứng dụng Android, Backend, Worker xử lý ảnh, mô hình truy vấn và các dịch vụ ngoài. Mỗi thành phần được phân rã thành các nhóm chức năng tương ứng trong sơ đồ.

#### 3.1.2. Sơ đồ kiến trúc tổng thể

![Hình 3.2. Sơ đồ kiến trúc tổng thể](images/diagrams/03-kien-truc-tong-the.png)

Hệ thống sử dụng kiến trúc Client–Server. Android tiếp nhận thao tác và hiển thị kết quả. Backend kiểm tra phiên, quyền truy cập và xử lý nghiệp vụ. Worker thực hiện các công việc xử lý ảnh ở nền.

Android gửi yêu cầu đến Backend qua HTTPS. REST được dùng để gửi thao tác và tra cứu trạng thái. SSE truyền cập nhật từ Backend về ứng dụng. Dữ liệu nghiệp vụ được lưu trong PostgreSQL, còn tệp ảnh nằm trong Storage riêng tư.

#### 3.1.3. Thành phần và trách nhiệm

::: {.spec-table .draft-summary}

| Thành phần | Trách nhiệm | Giao tiếp với |
|---|---|---|
| Android | Hiển thị giao diện, giữ trạng thái màn hình và gửi yêu cầu. Theo dõi tiến độ và tra cứu kết quả khi kết nối lại. | Backend qua REST và SSE; Google Identity để lấy ID token khi đăng nhập Google. |
| API và xác thực | Tiếp nhận yêu cầu, kiểm tra phiên do Backend quản lý, đầu vào và giới hạn gửi. BackendAuthAdapter xử lý mật khẩu, mã email và phiên; GoogleIdTokenVerifier kiểm tra ID token bằng thư viện. | Android, Google Identity, dịch vụ gửi email, PostgreSQL và các service trong Backend. |
| Service nghiệp vụ | Xử lý ảnh, album, dung lượng, tìm kiếm, lịch sử, hội thoại và đề xuất. Kiểm tra quyền sở hữu và quản lý trạng thái yêu cầu. | API, Agent, PostgreSQL và adapter Storage. |
| Agent và LLM Gateway | Diễn giải yêu cầu, hỏi lại khi thiếu thông tin và lập đề xuất cho thao tác thay đổi dữ liệu. Chỉ gọi các công cụ được phép. | Service nghiệp vụ và nhà cung cấp LLM. |
| Worker xử lý ảnh | Nhận việc từ hàng đợi PostgreSQL. Dùng Pillow đọc metadata, PaddleOCR nhận dạng chữ và PE-Core-L14-336 tạo embedding ảnh. | PostgreSQL và Storage. |
| Mô hình truy vấn | Dịch riêng mô tả nội dung sang tiếng Anh và kiểm tra giới hạn 32 token sau dịch. Tạo vector văn bản tương thích với vector ảnh. | Service tìm kiếm trong Backend. |
| Adapter Storage và lớp truy cập dữ liệu | Đọc, ghi dữ liệu trong phạm vi quyền được cấp. Quản lý tệp và cấp URL có thời hạn sau khi kiểm tra quyền. | PostgreSQL và Storage riêng tư. |

:::

#### 3.1.4. Các điểm đặc biệt trong kiến trúc

**Tổ chức Android theo MVVM và Repository.** Giao diện được tách khỏi phần quản lý trạng thái và truy cập dữ liệu để dễ bảo trì. Lớp Use Case phối hợp các luồng nhiều bước như gửi xác nhận rồi theo dõi kết quả.

**Backend quản lý xác thực.** Theo thiết kế lớp §3.2.12, BackendAuthAdapter quản lý thông tin đăng nhập, challenge và phiên trong PostgreSQL; Supabase chỉ cung cấp PostgreSQL và Storage. Android lấy Google ID token rồi gửi Backend xác minh chữ ký, issuer, audience và hạn dùng. Nếu email đã có tài khoản nhưng Google sub chưa liên kết, Backend yêu cầu chứng minh tài khoản hiện có trước khi gắn danh tính; không tự liên kết hoặc cấp phiên chỉ vì trùng email. API kiểm tra phiên còn hiệu lực và quyền sở hữu ở mỗi yêu cầu.

**Dùng chung service nghiệp vụ.** Thao tác trực tiếp và thao tác qua tác nhân sử dụng cùng các service. Các quy tắc về quyền sở hữu, tên đối tượng và dung lượng được kiểm tra thống nhất. Agent không truy cập trực tiếp cơ sở dữ liệu.

**Xử lý ảnh ở nền.** Worker chạy riêng để việc phân tích ảnh không giữ luồng tiếp nhận yêu cầu. Metadata, OCR và embedding có trạng thái riêng. Khi một phần thất bại, hệ thống chỉ xử lý lại phần đó. Ảnh đã lưu vẫn xem được trong thư viện nhưng chỉ được tìm kiếm khi cả ba phần xử lý thành công.

**Kiểm soát thay đổi qua đề xuất.** Các thao tác ghi do tác nhân đề xuất phải được người dùng xác nhận trước khi thực hiện. Backend kiểm tra mã đề xuất và phiên bản đã xác nhận. Nếu nội dung cần thay đổi, hệ thống tăng phiên bản và yêu cầu xác nhận lại.

**Theo dõi bằng mã yêu cầu.** Trạng thái và kết quả được lưu trong PostgreSQL, độc lập với kết nối SSE. Khi mất mạng, Android tra cứu bằng mã yêu cầu. Gửi lại cùng yêu cầu không tạo thêm album hoặc thực hiện lại phần đã thành công. Backend cũng kiểm soát việc thực hiện trùng theo mã đề xuất và phiên bản. Khi xóa hội thoại, Backend đánh dấu đã xóa trước để chặn phản hồi đến muộn; trạng thái thao tác đã xác nhận được giữ độc lập để tra cứu và tránh chạy lại. Chi tiết giao dịch và khôi phục theo §3.2.11.

**Tách dữ liệu nghiệp vụ và tệp ảnh.** PostgreSQL lưu thông tin ảnh, album, hội thoại, đề xuất và yêu cầu xử lý. Storage riêng tư lưu ảnh gốc, ảnh thu nhỏ và ảnh đại diện. Backend giữ chỗ dung lượng theo byte ảnh gốc trước khi nhận tệp, tạo ảnh thu nhỏ và chịu trách nhiệm ghi, xóa, cấp đường dẫn sau khi kiểm tra quyền. Ảnh thu nhỏ và ảnh đại diện không tính vào quota. Worker chỉ đọc và phân tích tệp.

**Sử dụng mô hình mã hóa tương thích.** Bộ mã hóa ảnh và văn bản dùng PE-Core-L14-336 với cùng checkpoint. Vector ảnh có 1.024 chiều và được lưu kèm tên, phiên bản mô hình. Từ khóa OCR và bộ lọc không qua bước dịch.

**Triển khai demo.** Backend và Worker chạy trên máy của một thành viên. PostgreSQL và Storage của Supabase nằm trên cloud; xác thực ứng dụng do Backend quản lý. Các kết nối được mã hóa. Cần kiểm chứng các luồng xác thực và đo tài nguyên khi tải ảnh, tìm kiếm và xử lý nền chạy đồng thời. Nhà cung cấp LLM, điểm vào HTTPS và vị trí chạy mô hình truy vấn chưa được chốt.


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

*Vẽ sơ đồ chuyển đổi giữa các màn hình và hộp thoại; ghi thao tác gây chuyển màn hình trên mũi tên. Danh sách màn hình lấy từ bản Figma của Template1.*

::: {.figure-placeholder}
[Hình 5.1. Sơ đồ màn hình — `images/diagrams/05-so-do-man-hinh.png`]
:::

::: {.spec-table .screen-list}

| STT | Màn hình | Mô tả | Use Case liên quan |
|---|---|---|---|
| 1 | [Tên màn hình] | [Mục đích của màn hình] | [U00x] |
| 2 | [Tên màn hình] | [Mục đích của màn hình] | [U00x] |

:::

### 5.2. Đặc tả màn hình

*Mỗi màn hình trong danh sách ở mục 5.1 có một mục đặc tả, đánh số theo cùng thứ tự. Sao chép khung bên dưới cho từng màn hình. Màn hình nhiều phần tử có thể chia bảng theo vùng (ví dụ: A. Thanh tiêu đề, B. Danh sách ảnh).*

#### 5.2.1. Màn hình [Tên màn hình 1]

::: {.figure-placeholder}
[Hình 5.2. Màn hình [Tên màn hình 1] — `images/screens/[nhom]/[ten-man-hinh].png`]
:::

**Thông tin chung**

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | [Tên màn hình] |
| Mô tả | [Mục đích và nội dung chính của màn hình] |
| Truy cập từ | [Màn hình hoặc thao tác dẫn tới màn hình này] |
| Use Case liên quan | [U00x] |

:::

**Danh sách phần tử**

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | [Tên phần tử] | [Button, Text Field, Image…] | [Dữ liệu hiển thị, kiểm tra hợp lệ, hành động khi chạm] |
| 2 | [Tên phần tử] | [Loại] | [Quy tắc] |

:::

#### 5.2.2. Màn hình [Tên màn hình 2]

::: {.figure-placeholder}
[Hình 5.3. Màn hình [Tên màn hình 2] — `images/screens/[nhom]/[ten-man-hinh].png`]
:::

**Thông tin chung**

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | [Tên màn hình] |
| Mô tả | [Mục đích và nội dung chính của màn hình] |
| Truy cập từ | [Màn hình hoặc thao tác dẫn tới màn hình này] |
| Use Case liên quan | [U00x] |

:::

**Danh sách phần tử**

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | [Tên phần tử] | [Loại] | [Quy tắc] |

:::

## 6. Link Figma

[https://www.figma.com/design/wB7utfxWa1BQgDnc7TbQht](https://www.figma.com/design/wB7utfxWa1BQgDnc7TbQht)
