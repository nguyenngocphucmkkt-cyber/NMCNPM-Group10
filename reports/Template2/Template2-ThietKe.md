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

*Trình bày sơ đồ thể hiện các thực thể ngữ nghĩa trong phần mềm, có thể dùng mô hình EER (MySQL Workbench, Power Designer hoặc công cụ tương đương). Nêu ngắn gọn các thực thể chính và mối quan hệ giữa chúng.*

::: {.figure-placeholder}
[Hình 2.1. Mô hình quan niệm — `images/diagrams/02-mo-hinh-quan-niem.png`]
:::

[Mô tả ngắn các thực thể chính và mối quan hệ giữa chúng.]

## 3. Thiết kế kiến trúc

### 3.1. Sơ đồ kiến trúc

#### 3.1.1. Cây phân rã hệ thống

*Trình bày hình vẽ cây phân rã hệ thống, cho biết hệ thống gồm những thành phần nào (phân rã theo chiều dọc).*

::: {.figure-placeholder}
[Hình 3.1. Cây phân rã hệ thống — `images/diagrams/03-cay-phan-ra.png`]
:::

#### 3.1.2. Sơ đồ kiến trúc tổng thể

*Trình bày sơ đồ kiến trúc tổng thể, tham khảo C4 Model (mức Context và Container): các thành phần triển khai, công nghệ của từng thành phần và cách chúng giao tiếp với nhau.*

::: {.figure-placeholder}
[Hình 3.2. Sơ đồ kiến trúc tổng thể — `images/diagrams/03-kien-truc-tong-the.png`]
:::

#### 3.1.3. Thành phần và trách nhiệm

::: {.spec-table .component-table}

| Thành phần | Trách nhiệm | Giao tiếp với |
|---|---|---|
| [Tên thành phần] | [Trách nhiệm chính] | [Thành phần liên quan, giao thức] |
| [Tên thành phần] | [Trách nhiệm chính] | [Thành phần liên quan, giao thức] |

:::

#### 3.1.4. Các điểm đặc biệt trong kiến trúc

*Trình bày các điểm đặc biệt trong kiến trúc, ví dụ mẫu thiết kế (Design Pattern) được áp dụng, kiến trúc Client–Server/Tier/MVC, cơ chế plug-in… Với mỗi điểm, nêu lý do lựa chọn.*

- **[Điểm đặc biệt]:** [Mô tả và lý do lựa chọn.]
- **[Điểm đặc biệt]:** [Mô tả và lý do lựa chọn.]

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
