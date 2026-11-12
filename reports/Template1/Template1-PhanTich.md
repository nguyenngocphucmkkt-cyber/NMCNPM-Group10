---
lang: vi
---

*KHÔNG SỬA TRỰC TIẾP FILE NÀY, VUI LÒNG ĐỌC & SO SÁNH TEMPLATE BẢN PDF VỚI NHIỆM VỤ BẢN THÂN TRƯỚC ĐỂ XÁC ĐỊNH CÁCH TRÌNH BÀY PHÙ HỢP CHỨ ĐỪNG PROMPT AI THẲNG VỚI TEMPLATE NÀY. NẾU CÓ CONFLICT/MODIFY --> BÁO LÊN NHÓM ĐỂ SỬA*

# PHÂN TÍCH YÊU CẦU

**Tên đề tài:** HỆ THỐNG LƯU TRỮ HÌNH ẢNH TÍCH HỢP TÁC NHÂN THÔNG MINH PHỤC VỤ TRUY VẤN DỮ LIỆU

**Môn học:** Nhập môn Công nghệ phần mềm

**Nhóm:** 10

## Hướng dẫn điền
Các phần placeholder chỉ để gợi ý, có thể thay thế tùy ý, miễn là phù hợp.

## 1. Bảng đánh giá thành viên

| MSSV | Họ tên | % đóng góp (tối đa 100%) | Chữ ký |
|---|---|:---:|---|
| 24120505 | Ngô Nguyễn Đông Quân | [Điền tỷ lệ] | [Điền chữ ký] |
| 24120499 | Nguyễn Phạm Xuân Cương | [Điền tỷ lệ] | [Điền chữ ký] |
| 24120501 | Nguyễn Lê Thanh Huy | [Điền tỷ lệ] | [Điền chữ ký] |
| 24120214 | Nguyễn Ngọc Phúc | [Điền tỷ lệ] | [Điền chữ ký] |

## 2. Mô tả bài toán

*Nhóm sinh viên phát biểu bài toán tại đây, mô tả khoảng 1 - 2 trang nghiệp vụ bài toán của phần mềm, bao gồm cả môi trường hoạt động (Ví dụ: Web browser hỗ trợ HTML5, server: Apache...) và các ràng buộc về thiết kế & triển khai (Ví dụ: ngôn ngữ lập trình Java, cơ sở dữ liệu Oracle, chuẩn tài liệu...).*

[Nội dung mô tả bài toán]

## 3. Tổng quan yêu cầu

::: {#stakeholder-table .stakeholders}

### 3.1. Danh sách các stakeholder

*Nhóm sinh viên liệt kê (hoặc vẽ Context Diagram) và giải thích vai trò của từng Stakeholder của phần mềm.*

<!-- Grid Table: ô Stakeholder ở tiêu đề và ô của hai hàng đầu gộp 2 cột;
     ô Nhóm phát triển phần mềm gộp 5 hàng. Giữ các đường biên thẳng cột. -->

+------+---------------------------+------------------------------------------------------------+
| STT  | Stakeholder               | Mô tả                                                      |
+======+===========================+============================================================+
| 1    | [Chủ dự án]               | [Mô tả vai trò của stakeholder]                            |
+------+---------------------------+------------------------------------------------------------+
| 2    | [Supervisor]              | [Mô tả vai trò của stakeholder]                            |
+------+------------+--------------+------------------------------------------------------------+
| 3    | [Nhóm phát | [Project     | [Mô tả vai trò]                                            |
|      | triển phần | manager]     |                                                            |
|      | mềm]       |              |                                                            |
+------+            +--------------+------------------------------------------------------------+
| 4    |            | [Business    | [Mô tả vai trò]                                            |
|      |            | analyst]     |                                                            |
+------+            +--------------+------------------------------------------------------------+
| 5    |            | [Designer]   | [Mô tả vai trò]                                            |
+------+            +--------------+------------------------------------------------------------+
| 6    |            | [Developer]  | [Mô tả vai trò]                                            |
+------+            +--------------+------------------------------------------------------------+
| 7    |            | [Tester]     | [Mô tả vai trò]                                            |
+------+------------+--------------+------------------------------------------------------------+
:::

### 3.2. Danh sách yêu cầu

#### 3.2.1. Đặc tả yêu cầu chức năng

[Mô tả các yêu cầu chức năng của hệ thống bằng ngôn ngữ tự nhiên. Có thể sử dụng kết hợp các biểu mẫu, quy định. **Đánh số và phân nhóm các yêu cầu.**]

<!-- Nhóm các chức năng liên quan trong cùng ô gộp; số 1, 2, 3 là thứ tự trình bày.
     Chỉ thêm mã yêu cầu riêng khi cần tham chiếu đến từng yêu cầu từ đặc tả/kiểm thử. -->

::: {#functional-table .functional}
+---------------------+-------------------------+--------------------------------------------------------+
| Nhóm                | Chức năng               | Chi tiết                                               |
+=====================+=========================+========================================================+
| [Tên nhóm chức      | 1\. [Tên chức năng]     | [Mô tả yêu cầu của chức năng]                          |
| năng]               |                         |                                                        |
|                     |                         | [Điều kiện, kết quả hoặc quy định liên quan]           |
|                     +-------------------------+--------------------------------------------------------+
|                     | 2\. [Tên chức năng]     | [Mô tả yêu cầu tiếp theo trong cùng nhóm]              |
+---------------------+-------------------------+--------------------------------------------------------+
| [Tên nhóm tiếp      | 3\. [Tên chức năng]     | [Mô tả yêu cầu của nhóm tiếp theo]                     |
| theo]               |                         |                                                        |
+---------------------+-------------------------+--------------------------------------------------------+
:::


::: {#functional-table .functional}
+---------------------+-------------------------+--------------------------------------------------------+
| Nhóm                | Chức năng               | Chi tiết                                               |
+=====================+=========================+========================================================+
| Quản lý tài khoản   | 1\. Đăng ký tài khoản   | - Người dùng nhập email và mật khẩu. Hệ thống kiểm tra |
| và quyền truy cập   |                         |   thông tin bắt buộc, định dạng email, email chưa được |
|                     |                         |   sử dụng và mật khẩu đáp ứng quy tắc đã quy định.     |
|                     |                         |                                                        |
|                     |                         | - Khi thông tin hợp lệ, hệ thống tạo tài khoản và      |
|                     |                         |   thiết lập thư viện ảnh, hạn mức lưu trữ riêng; mật   |
|                     |                         |   khẩu phải được bảo vệ, không lưu dưới dạng văn bản   |
|                     |                         |   thuần.                                               |
|                     |                         |                                                        |
|                     |                         | - Hệ thống thông báo kết quả; nếu thiết lập chưa hoàn  |
|                     |                         |   tất, thông báo và xử lý để tránh dữ liệu tài khoản   |
|                     |                         |   không nhất quán hoặc tạo trùng tài khoản.            |
|                     +-------------------------+--------------------------------------------------------+
|                     | 2\. Đăng nhập và khôi   | - Đăng nhập: người dùng nhập email và mật khẩu; hệ     |
|                     | phục mật khẩu           |   thống xác thực và cho phép sử dụng các chức năng     |
|                     |                         |   theo quyền của tài khoản khi thành công.             |
|                     |                         |                                                        |
|                     |                         | - Nếu đăng nhập thất bại, hệ thống thông báo phù hợp,  |
|                     |                         |   không tiết lộ cụ thể email hay mật khẩu bị sai.      |
|                     |                         |                                                        |
|                     |                         | - Quên mật khẩu: người dùng yêu cầu khôi phục qua      |
|                     |                         |   email đã đăng ký. Hệ thống gửi liên kết đặt lại mật  |
|                     |                         |   khẩu có thời hạn, chỉ dùng một lần.                  |
|                     |                         |                                                        |
|                     |                         | - Người dùng đặt mật khẩu mới theo quy tắc của hệ      |
|                     |                         |   thống qua liên kết hợp lệ; sau khi cập nhật thành    |
|                     |                         |   công, đăng nhập lại bằng mật khẩu mới.               |
|                     +-------------------------+--------------------------------------------------------+
|                     | 3\. Đăng xuất           | - Khi người dùng chọn đăng xuất, ứng dụng kết thúc     |
|                     |                         |   trạng thái đăng nhập trên thiết bị hiện tại và xóa   |
|                     |                         |   thông tin xác thực đã lưu theo cơ chế quản lý phiên. |
|                     |                         |                                                        |
|                     |                         | - Ứng dụng chuyển về màn hình đăng nhập và yêu cầu     |
|                     |                         |   đăng nhập lại trước khi truy cập dữ liệu cá nhân;    |
|                     |                         |   ảnh, album và thông tin tài khoản vẫn được giữ       |
|                     |                         |   nguyên.                                              |
|                     +-------------------------+--------------------------------------------------------+
|                     | 4\. Kiểm tra quyền truy | - Khi người dùng gửi yêu cầu truy cập dữ liệu cá nhân, |
|                     | cập                     |   Backend kiểm tra thông tin xác thực để xác định tài  |
|                     |                         |   khoản; nếu thông tin không hợp lệ, từ chối yêu cầu.  |
|                     |                         |                                                        |
|                     |                         | - Backend chỉ cho phép người dùng xem hoặc quản lý     |
|                     |                         |   ảnh, album và thông tin dung lượng thuộc tài khoản   |
|                     |                         |   của mình. Người dùng không được truy cập dữ liệu tài |
|                     |                         |   khoản khác, kể cả khi biết mã ảnh hoặc album.        |
|                     |                         |                                                        |
|                     |                         | - Quy tắc này áp dụng cho cả thao tác trực tiếp và qua |
|                     |                         |   tác nhân thông minh. Tác nhân phải gọi các chức năng |
|                     |                         |   Backend được cho phép và không được truy cập trực    |
|                     |                         |   tiếp kho dữ liệu.                                    |
|                     +-------------------------+--------------------------------------------------------+
|                     | 5\. Quản lý tài khoản   | Người dùng đã đăng nhập có thể cập nhật tài khoản của  |
|                     |                         | mình:                                                  |
|                     |                         |                                                        |
|                     |                         | - Đổi tên hiển thị: nhập tên mới đáp ứng quy tắc của   |
|                     |                         |   hệ thống; việc đổi tên không thay đổi email đăng     |
|                     |                         |   nhập.                                                |
|                     |                         |                                                        |
|                     |                         | - Đổi mật khẩu: xác thực lại bằng mật khẩu hiện tại    |
|                     |                         |   trước khi cập nhật mật khẩu mới đáp ứng quy tắc của  |
|                     |                         |   hệ thống.                                            |
|                     |                         |                                                        |
|                     |                         | - Đổi ảnh đại diện: chọn ảnh PNG, JPG hoặc JPEG trong  |
|                     |                         |   giới hạn kích thước cho phép để thay thế ảnh hiện    |
|                     |                         |   tại.                                                 |
|                     |                         |                                                        |
|                     |                         | - Hệ thống kiểm tra và thông báo kết quả từng thao     |
|                     |                         |   tác; chỉ hiển thị thay đổi thành công khi đã lưu     |
|                     |                         |   hoàn tất.                                            |
|                     |                         |                                                        |
+---------------------+-------------------------+--------------------------------------------------------+
| Lưu trữ và quản lý  | 1\. Tải ảnh lên         | - Người dùng chọn một hoặc nhiều ảnh từ thiết bị       |
| thư viện ảnh        |                         |   Android. Hệ thống kiểm tra quyền truy cập, định      |
|                     |                         |   dạng, kích thước tệp và dung lượng còn lại trước khi |
|                     |                         |   lưu từng ảnh.                                        |
|                     |                         |                                                        |
|                     |                         | - Hệ thống chỉ chấp nhận ảnh PNG, JPG và JPEG; từ chối |
|                     |                         |   và thông báo nếu tệp thuộc định dạng khác.           |
|                     |                         |                                                        |
|                     |                         | - Với ảnh hợp lệ, hệ thống hiển thị trạng thái tải     |
|                     |                         |   lên, lưu tệp và thông tin ảnh tương ứng; chỉ ghi     |
|                     |                         |   nhận thành công khi lưu hoàn tất.                    |
|                     |                         |                                                        |
|                     |                         | - Hệ thống thông báo kết quả riêng từng ảnh; nêu lý do |
|                     |                         |   nếu tệp không hợp lệ, thiếu dung lượng hoặc tải lên  |
|                     |                         |   thất bại.                                            |
|                     |                         |                                                        |
|                     |                         | - Ảnh đã lưu nhưng chưa xử lý xong cho tìm kiếm được   |
|                     |                         |   hiển thị trạng thái riêng; chỉ báo sẵn sàng tìm kiếm |
|                     |                         |   sau khi xử lý hoàn tất.                              |
|                     +-------------------------+--------------------------------------------------------+
|                     | 2\. Xem ảnh và thông    | - Hệ thống hiển thị danh sách ảnh đã lưu thành công    |
|                     | tin                     |   của tài khoản hiện tại, gồm ảnh xem trước và tên     |
|                     |                         |   ảnh.                                                 |
|                     |                         |                                                        |
|                     |                         | - Khi người dùng chọn ảnh, hệ thống hiển thị nội dung  |
|                     |                         |   cùng tên, dung lượng và thời điểm tải lên; bổ sung   |
|                     |                         |   thời gian chụp, địa điểm nếu có metadata.            |
|                     |                         |                                                        |
|                     |                         | - Hệ thống phân biệt thời gian chụp với thời gian tải  |
|                     |                         |   lên, không suy đoán hoặc thay thế metadata còn       |
|                     |                         |   thiếu; thông báo lỗi nếu ảnh không tồn tại hoặc      |
|                     |                         |   không tải được.                                      |
|                     |                         |                                                        |
|                     |                         | - Yêu thích: người dùng có thể đánh dấu hoặc bỏ đánh   |
|                     |                         |   dấu ảnh yêu thích và xem các ảnh đã đánh dấu trong   |
|                     |                         |   danh mục riêng; thao tác này không tạo bản sao hoặc  |
|                     |                         |   xóa ảnh gốc.                                         |
|                     |                         |                                                        |
|                     |                         | - Kỷ niệm: hệ thống hiển thị ảnh chụp cùng ngày, tháng |
|                     |                         |   với ngày hiện tại vào 1, 2, 5 hoặc 10 năm trước,     |
|                     |                         |   phân nhóm theo từng mốc năm.                         |
|                     |                         |                                                        |
|                     |                         | - Danh mục Kỷ niệm chỉ sử dụng ảnh có thông tin ngày   |
|                     |                         |   chụp; không dùng ngày tải lên để thay thế. Nếu không |
|                     |                         |   có ảnh phù hợp, hiển thị trạng thái chưa có kỷ niệm. |
|                     +-------------------------+--------------------------------------------------------+
|                     | 3\. Quản lý ảnh         | - Đổi tên: người dùng nhập tên mới; hệ thống loại bỏ   |
|                     |                         |   khoảng trắng đầu, cuối và kiểm tra tên hợp lệ, không |
|                     |                         |   trống. Khi thành công, chỉ cập nhật tên, giữ nguyên  |
|                     |                         |   nội dung và vị trí lưu tệp; nếu thất bại, báo lỗi và |
|                     |                         |   giữ tên cũ.                                          |
|                     |                         |                                                        |
|                     |                         | - Xóa ảnh: hệ thống hiển thị ảnh được chọn và yêu cầu  |
|                     |                         |   xác nhận. Nếu người dùng hủy, dữ liệu được giữ       |
|                     |                         |   nguyên; nếu xác nhận, hệ thống kiểm tra quyền rồi    |
|                     |                         |   xóa ảnh và các quan hệ album liên quan.              |
|                     |                         |                                                        |
|                     |                         | - Chỉ thông báo xóa thành công và cập nhật dung lượng  |
|                     |                         |   khi đã xóa hoàn tất cả tệp và dữ liệu liên quan; nếu |
|                     |                         |   thất bại, thông báo trạng thái chưa hoàn tất và bảo  |
|                     |                         |   đảm dữ liệu nhất quán.                               |
|                     +-------------------------+--------------------------------------------------------+
|                     | 4\. Quản lý album       | - Tạo hoặc đổi tên: người dùng nhập tên album hợp lệ.  |
|                     |                         |   Hệ thống tạo album thuộc tài khoản hiện tại hoặc cập |
|                     |                         |   nhật tên album đã chọn; nếu thất bại, báo lỗi và giữ |
|                     |                         |   nguyên dữ liệu trước thao tác.                       |
|                     |                         |                                                        |
|                     |                         | - Xem album: hệ thống hiển thị danh sách album và ảnh  |
|                     |                         |   trong album được chọn; hiển thị trạng thái trống nếu |
|                     |                         |   album chưa có ảnh.                                   |
|                     |                         |                                                        |
|                     |                         | - Thêm ảnh: người dùng chọn ảnh đã lưu trong thư viện; |
|                     |                         |   hệ thống kiểm tra album và ảnh thuộc cùng tài khoản  |
|                     |                         |   rồi tạo quan hệ ảnh–album, bỏ qua ảnh đã có trong    |
|                     |                         |   album.                                               |
|                     |                         |                                                        |
|                     |                         | - Gỡ ảnh: hệ thống kiểm tra quyền sở hữu album, ảnh và |
|                     |                         |   quan hệ giữa chúng rồi xóa quan hệ đó. Nếu ảnh không |
|                     |                         |   thuộc album, thông báo và không thay đổi dữ liệu.    |
|                     |                         |                                                        |
|                     |                         | - Xóa album: hệ thống yêu cầu xác nhận rồi kiểm tra    |
|                     |                         |   quyền và xóa thông tin album cùng các quan hệ        |
|                     |                         |   ảnh–album; giữ nguyên dữ liệu nếu người dùng hủy.    |
|                     |                         |                                                        |
|                     |                         | - Thêm ảnh không sao chép tệp gốc; gỡ ảnh hoặc xóa     |
|                     |                         |   album không xóa ảnh gốc hay thay đổi dung lượng. Một |
|                     |                         |   ảnh có thể thuộc nhiều album.                        |
|                     |                         |                                                        |
|                     |                         | - Sau mỗi thao tác, hệ thống thông báo kết quả và cập  |
|                     |                         |   nhật danh sách theo dữ liệu đã lưu; nếu thất bại,    |
|                     |                         |   báo lỗi và bảo đảm dữ liệu nhất quán.                |
|                     +-------------------------+--------------------------------------------------------+
|                     | 5\. Quản lý dung lượng  | - Hệ thống hiển thị dung lượng đã dùng, còn lại và     |
|                     | lưu trữ                 |   giới hạn gói của tài khoản hiện tại; cập nhật khi    |
|                     |                         |   tải lên hoặc xóa ảnh thành công.                     |
|                     |                         |                                                        |
|                     |                         | - Khi dung lượng còn lại không đủ để lưu ảnh, hệ thống |
|                     |                         |   từ chối ảnh đó và thông báo cần giải phóng dung      |
|                     |                         |   lượng.                                               |
|                     |                         |                                                        |
|                     |                         | - Đổi tên ảnh hoặc tổ chức album không làm thay đổi    |
|                     |                         |   dung lượng ảnh gốc; chỉ giải phóng dung lượng khi    |
|                     |                         |   xóa ảnh khỏi thư viện thành công.                    |
|                     |                         |                                                        |
|                     |                         | - Khi phát hiện sai lệch, hệ thống đối chiếu dung      |
|                     |                         |   lượng với dữ liệu ảnh thực tế và cập nhật lại số     |
|                     |                         |   liệu.                                                |
|                     |                         |                                                        |
+---------------------+-------------------------+--------------------------------------------------------+
:::

#### 3.2.2. Đặc tả yêu cầu phi chức năng

[Mô tả các yêu cầu phi chức năng của hệ thống bằng ngôn ngữ tự nhiên.]

**[Tên nhóm yêu cầu, ví dụ: hiệu năng hoặc bảo mật]**

- [Nội dung yêu cầu và điều kiện áp dụng]
- [Yêu cầu tiếp theo; nêu tiêu chí có thể kiểm tra khi phù hợp]

<!-- Lặp lại nhóm trên khi cần; chỉ điền ngưỡng hoặc giới hạn đã thống nhất.
     Chưa cần mã riêng nếu vẫn có thể tham chiếu rõ bằng tên nhóm và nội dung. -->

## 4. Đặc tả yêu cầu

### 4.1. Sơ đồ Use Case

*Sơ đồ Use Case của hệ thống (sinh viên có thể vẽ bằng các phần mềm: StarUML, Visio, Rational Rose, ...).*

[Hình sơ đồ Use Case]

<!-- Nếu sơ đồ lớn, chia theo nhóm chức năng ở mục 3.2.1; giữ thống nhất tên Use Case. -->

### 4.2. Đặc tả Use Case

#### 4.2.1. Đăng ký tài khoản

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U001                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Đăng ký tài khoản                                                      |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng mới tạo tài khoản để sử dụng ứng dụng và sở hữu    |
|                            | một không gian lưu trữ ảnh cá nhân trên hệ thống.                      |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng mới.                                                        |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng chưa đăng nhập vào hệ thống.                              |
|                            |                                                                        |
|                            | - Thiết bị có kết nối Internet.                                        |
|                            |                                                                        |
|                            | - Người dùng có thể truy cập chức năng đăng ký tài khoản.              |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Tài khoản mới được tạo và lưu trữ thành công.                        |
|                            |                                                                        |
|                            | - Tài khoản có không gian lưu trữ riêng để quản lý ảnh và album.       |
|                            |                                                                        |
|                            | - Người dùng nhận được thông báo về kết quả đăng ký.                   |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Tại màn hình Đăng nhập, người dùng nhấn “Tạo tài khoản”.            |
|                            |                                                                        |
|                            | 2. Hệ thống mở màn hình Tạo tài khoản với các trường “Họ và tên”,      |
|                            |    “Email”, “Mật khẩu”, “Nhập lại mật khẩu”.                           |
|                            |                                                                        |
|                            | 3. Người dùng nhập thông tin, nhập lại mật khẩu trùng với mật khẩu đã  |
|                            |    chọn rồi nhấn “Tạo tài khoản”.                                      |
|                            |                                                                        |
|                            | 4. Hệ thống kiểm tra các trường bắt buộc, email, quy tắc mật khẩu và   |
|                            |    phần nhập lại mật khẩu.                                             |
|                            |                                                                        |
|                            | 5. Hệ thống kiểm tra email chưa được sử dụng, sau đó tạo tài khoản và  |
|                            |    bảo vệ mật khẩu.                                                    |
|                            |                                                                        |
|                            | 6. Hệ thống thiết lập thư viện, hạn mức lưu trữ riêng và thông báo kết |
|                            |    quả khi hoàn tất.                                                   |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a. Người dùng chọn “Đã có tài khoản”: quay lại Đăng nhập, không gửi   |
|                            |    yêu cầu tạo tài khoản.                                              |
|                            |                                                                        |
|                            | 4a. Dữ liệu không hợp lệ: hiển thị “Thông tin chưa hợp lệ”, hướng dẫn  |
|                            |    kiểm tra email và mật khẩu nhập lại; người dùng sửa tại bước 3.     |
|                            |                                                                        |
|                            | 5a. Email trùng: hiển thị “Email đã được sử dụng”; người dùng đổi      |
|                            |    email hoặc chọn “Đã có tài khoản” để đăng nhập.                     |
|                            |                                                                        |
|                            | 5b. Tạo tài khoản hoặc kết nối thất bại: hiển thị “Chưa tạo được tài   |
|                            |    khoản”; giữ màn hình để người dùng thử lại, không báo thành công.   |
|                            |                                                                        |
|                            | 6a. Tài khoản đã tạo nhưng thiết lập chưa xong: thông báo chưa hoàn    |
|                            |    tất và xử lý trạng thái trước khi thử lại để tránh tài khoản trùng  |
|                            |    hoặc thư viện không nhất quán.                                      |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: thông tin đăng ký được truyền qua kết nối mã hóa; mật khẩu  |
|                            |   được băm bằng cơ chế dành cho mật khẩu, không lưu hoặc ghi log dưới  |
|                            |   dạng văn bản thuần.                                                  |
|                            |                                                                        |
|                            | - Tính nhất quán: tài khoản, thư viện và hạn mức được liên kết đúng;   |
|                            |   yêu cầu gửi lại không tạo tài khoản trùng email hoặc bỏ sót trạng    |
|                            |   thái thiết lập chưa hoàn tất.                                        |
|                            |                                                                        |
|                            | - Khả năng sử dụng: lỗi được chỉ rõ tại trường cần sửa; không yêu cầu  |
|                            |   người dùng nhập lại mật khẩu trong thông báo lỗi.                    |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.2. Đăng nhập

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U002                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Đăng nhập                                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng xác thực bằng email, mật khẩu để truy cập thư viện |
|                            | cá nhân và các chức năng được cấp quyền.                               |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng ký tài khoản.                                       |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã có tài khoản hợp lệ trên hệ thống.                     |
|                            |                                                                        |
|                            | - Người dùng chưa đăng nhập hoặc phiên đăng nhập hiện tại không còn    |
|                            |   hiệu lực.                                                            |
|                            |                                                                        |
|                            | - Thiết bị có kết nối Internet.                                        |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Người dùng được xác thực thành công.                                 |
|                            |                                                                        |
|                            | - Hệ thống thiết lập phiên đăng nhập và xác định tài khoản đang sử     |
|                            |   dụng.                                                                |
|                            |                                                                        |
|                            | - Người dùng có thể truy cập các chức năng được cấp quyền.             |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở màn hình Đăng nhập, thấy các trường “Email”, “Mật     |
|                            |    khẩu” và nút “Đăng nhập”, “Tạo tài khoản”.                          |
|                            |                                                                        |
|                            | 2. Người dùng nhập email, mật khẩu rồi nhấn “Đăng nhập”.               |
|                            |                                                                        |
|                            | 3. Hệ thống kiểm tra thông tin bắt buộc và xác thực tài khoản.         |
|                            |                                                                        |
|                            | 4. Khi hợp lệ, hệ thống thiết lập trạng thái đăng nhập và mở Thư viện. |
|                            |                                                                        |
|                            | 5. Người dùng duyệt ảnh hoặc chọn các tab “Thư viện”, “Album”, “Tìm    |
|                            |    kiếm”, “Trợ lý”; mọi yêu cầu dữ liệu vẫn phải kiểm tra quyền.       |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 1a. Người dùng chưa có tài khoản và nhấn “Tạo tài khoản”: chuyển sang  |
|                            |    U001.                                                               |
|                            |                                                                        |
|                            | 2a. Người dùng quên mật khẩu: thực hiện U003; điểm truy cập Quên mật   |
|                            |    khẩu chưa thể hiện trong PDF prototype.                             |
|                            |                                                                        |
|                            | 3a. Thiếu thông tin: yêu cầu bổ sung tại bước 2.                       |
|                            |                                                                        |
|                            | 3b. Xác thực thất bại: giữ màn hình, hiển thị “Chưa đăng nhập được” và |
|                            |    hướng dẫn kiểm tra lại email, mật khẩu; không chỉ rõ trường bị sai. |
|                            |                                                                        |
|                            | 3c. Lỗi kết nối: thông báo chưa thể đăng nhập, cho phép thử lại khi    |
|                            |    kết nối khôi phục.                                                  |
|                            |                                                                        |
|                            | 5a. Phiên hết hạn: hiển thị “Phiên đăng nhập đã hết hạn”; người dùng   |
|                            |    nhấn “Đăng nhập lại” để quay về bước 1.                             |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: thông tin đăng nhập được truyền qua kết nối mã hóa; mật     |
|                            |   khẩu được che mặc định và không xuất hiện trong log hoặc thông báo.  |
|                            |                                                                        |
|                            | - Quyền riêng tư: thông báo xác thực thất bại không cho biết email có  |
|                            |   tồn tại hay mật khẩu là trường bị sai.                               |
|                            |                                                                        |
|                            | - Quản lý phiên: thông tin xác thực lưu trên thiết bị phải được bảo    |
|                            |   vệ; yêu cầu dữ liệu tiếp theo vẫn được Backend kiểm tra, không chỉ   |
|                            |   dựa vào trạng thái giao diện.                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.3. Khôi phục mật khẩu

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U003                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Khôi phục mật khẩu                                                     |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép đặt lại mật khẩu qua liên kết gửi đến email đã đăng ký.       |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng quên mật khẩu.                                              |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng truy cập được chức năng Quên mật khẩu và email đăng ký.   |
|                            |                                                                        |
|                            | - Thiết bị có kết nối Internet.                                        |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Mật khẩu mới được lưu khi liên kết và dữ liệu hợp lệ; liên kết đã    |
|                            |   dùng không được sử dụng lại.                                         |
|                            |                                                                        |
|                            | - Nếu thất bại, mật khẩu hiện tại không thay đổi.                      |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng chọn Quên mật khẩu trên màn hình đăng nhập.              |
|                            |                                                                        |
|                            | 2. Người dùng nhập email và gửi yêu cầu.                               |
|                            |                                                                        |
|                            | 3. Hệ thống kiểm tra dữ liệu; với email đã đăng ký, gửi liên kết có    |
|                            |    thời hạn, chỉ dùng một lần.                                         |
|                            |                                                                        |
|                            | 4. Người dùng mở liên kết và nhập mật khẩu mới theo quy tắc hệ thống.  |
|                            |                                                                        |
|                            | 5. Hệ thống kiểm tra liên kết còn hiệu lực, chưa sử dụng và mật khẩu   |
|                            |    hợp lệ.                                                             |
|                            |                                                                        |
|                            | 6. Hệ thống cập nhật mật khẩu, đánh dấu liên kết đã dùng và thông báo  |
|                            |    người dùng đăng nhập lại qua U002.                                  |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 2a. Email trống hoặc sai định dạng: thông báo để sửa, quay lại bước 2. |
|                            |                                                                        |
|                            | 3a. Email không gắn với tài khoản: không tạo tài khoản hoặc đặt lại    |
|                            |    mật khẩu; phản hồi không tiết lộ tài khoản có tồn tại hay không.    |
|                            |                                                                        |
|                            | 3b. Gửi email thất bại: thông báo chưa hoàn tất, cho phép yêu cầu lại. |
|                            |                                                                        |
|                            | 5a. Liên kết sai, hết hạn hoặc đã dùng: từ chối, hướng dẫn yêu cầu     |
|                            |    liên kết mới.                                                       |
|                            |                                                                        |
|                            | 5b. Mật khẩu mới không hợp lệ: yêu cầu nhập lại, không thay đổi mật    |
|                            |    khẩu.                                                               |
|                            |                                                                        |
|                            | 6a. Cập nhật thất bại: báo lỗi, không thông báo thành công.            |
|                            |                                                                        |
|                            | 4a. Người dùng đóng trang: mật khẩu không thay đổi.                    |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: liên kết khôi phục phải khó đoán, có thời hạn và chỉ dùng   |
|                            |   một lần; kiểm tra hiệu lực ở phía máy chủ. Thời hạn cụ thể được xác  |
|                            |   định khi thiết kế.                                                   |
|                            |                                                                        |
|                            | - Quyền riêng tư: phản hồi yêu cầu khôi phục không tiết lộ email có    |
|                            |   gắn với tài khoản hay không; không ghi mật khẩu hoặc liên kết chứa   |
|                            |   thông tin xác thực vào log.                                          |
|                            |                                                                        |
|                            | - Tính nhất quán: chỉ cập nhật mật khẩu khi kiểm tra hợp lệ; việc ghi  |
|                            |   mật khẩu mới và vô hiệu hóa liên kết phải ngăn liên kết đã dùng tiếp |
|                            |   tục được chấp nhận.                                                  |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.4. Đăng xuất

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U004                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Đăng xuất                                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng kết thúc phiên đăng nhập hiện tại nhằm ngăn người  |
|                            | khác tiếp tục truy cập dữ liệu cá nhân thông qua phiên đó.             |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | Ứng dụng đang lưu trạng thái đăng nhập của người dùng trên thiết bị    |
|                            | hiện tại.                                                              |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Trạng thái đăng nhập và thông tin xác thực đã lưu trên thiết bị được |
|                            |   xóa theo cơ chế quản lý phiên.                                       |
|                            |                                                                        |
|                            | - Ứng dụng trở về màn hình đăng nhập; dữ liệu tài khoản, ảnh và album  |
|                            |   được giữ nguyên.                                                     |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở màn hình “Tài khoản”, thấy thông tin cá nhân, dung    |
|                            |    lượng và nút “Quản lý thư viện”, “Đăng xuất”.                       |
|                            |                                                                        |
|                            | 2. Người dùng nhấn “Đăng xuất”.                                        |
|                            |                                                                        |
|                            | 3. Ứng dụng kết thúc trạng thái đăng nhập trên thiết bị hiện tại, xóa  |
|                            |    thông tin xác thực đã lưu theo cơ chế quản lý phiên và ngừng hiển   |
|                            |    thị dữ liệu cá nhân.                                                |
|                            |                                                                        |
|                            | 4. Ứng dụng trở về màn hình Đăng nhập; muốn xem thư viện, người dùng   |
|                            |    phải đăng nhập lại.                                                 |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 1a. Người dùng chọn “Quản lý thư viện”: trở về thư viện, không đăng    |
|                            |    xuất.                                                               |
|                            |                                                                        |
|                            | 3a. Không thể liên hệ dịch vụ quản lý phiên: vẫn xóa trạng thái đăng   |
|                            |    nhập trên thiết bị; thông báo nếu bước xử lý phía máy chủ chưa hoàn |
|                            |    tất, không báo đã thu hồi phiên phía máy chủ.                       |
|                            |                                                                        |
|                            | 3b. Phiên đã hết hạn: xóa thông tin phiên cũ và chuyển về Đăng nhập.   |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: sau đăng xuất, thông tin xác thực lưu trên thiết bị phải    |
|                            |   được xóa theo cơ chế quản lý phiên; mở lại ứng dụng hoặc quay lại    |
|                            |   màn hình trước không được làm lộ dữ liệu cá nhân.                    |
|                            |                                                                        |
|                            | - Độ tin cậy: kết thúc trạng thái đăng nhập trên thiết bị không phụ    |
|                            |   thuộc việc kết nối máy chủ thành công; thông báo phải phân biệt nếu  |
|                            |   thu hồi phiên phía máy chủ chưa hoàn tất.                            |
|                            |                                                                        |
|                            | - Toàn vẹn dữ liệu: đăng xuất không làm mất hoặc thay đổi tài khoản,   |
|                            |   ảnh và album đã lưu trên hệ thống.                                   |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.5. Cập nhật thông tin tài khoản

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U005                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Cập nhật thông tin tài khoản                                           |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép thay đổi tên hiển thị, mật khẩu hoặc ảnh đại diện của tài     |
|                            | khoản hiện tại.                                                        |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có kết nối Internet.                      |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Thông tin được lưu và giao diện cập nhật khi thao tác thành công.    |
|                            |                                                                        |
|                            | - Thay đổi tên hiển thị không đổi email đăng nhập; không hỗ trợ đổi    |
|                            |   email.                                                               |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Đổi tên hiển thị.                                                   |
|                            |                                                                        |
|                            | 1.1. Người dùng mở quản lý tài khoản và chọn đổi tên.                  |
|                            |                                                                        |
|                            | 1.2. Hệ thống hiển thị tên hiện tại; người dùng nhập tên mới và lưu.   |
|                            |                                                                        |
|                            | 1.3. Hệ thống kiểm tra xác thực, quy tắc đặt tên rồi lưu và thông báo  |
|                            |    kết quả.                                                            |
|                            |                                                                        |
|                            | 2. Đổi mật khẩu.                                                       |
|                            |                                                                        |
|                            | 2.1. Người dùng chọn đổi mật khẩu, nhập mật khẩu hiện tại, mật khẩu    |
|                            |    mới và xác nhận mật khẩu mới.                                       |
|                            |                                                                        |
|                            | 2.2. Hệ thống xác thực lại bằng mật khẩu hiện tại, kiểm tra quy tắc    |
|                            |    mật khẩu mới và phần xác nhận.                                      |
|                            |                                                                        |
|                            | 2.3. Hệ thống lưu mật khẩu mới và thông báo thành công.                |
|                            |                                                                        |
|                            | 3. Đổi ảnh đại diện.                                                   |
|                            |                                                                        |
|                            | 3.1. Người dùng chọn ảnh mới từ thiết bị và xác nhận cập nhật.         |
|                            |                                                                        |
|                            | 3.2. Hệ thống kiểm tra xác thực, định dạng PNG, JPG hoặc JPEG và giới  |
|                            |    hạn kích thước cho phép.                                            |
|                            |                                                                        |
|                            | 3.3. Hệ thống lưu tệp và thông tin ảnh đại diện, hiển thị ảnh mới khi  |
|                            |    lưu hoàn tất.                                                       |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 1.3a. Tên không hợp lệ: thông báo để sửa, giữ tên đã lưu và quay lại   |
|                            |    bước 1.2.                                                           |
|                            |                                                                        |
|                            | 2.2a. Mật khẩu hiện tại sai: từ chối; người dùng nhập lại hoặc dùng    |
|                            |    U003 nếu quên mật khẩu.                                             |
|                            |                                                                        |
|                            | 2.2b. Mật khẩu mới không hợp lệ hoặc xác nhận không khớp: yêu cầu sửa  |
|                            |    tại bước 2.1; giữ mật khẩu cũ.                                      |
|                            |                                                                        |
|                            | 3.1a. Người dùng hủy hoặc không có quyền chọn ảnh: giữ ảnh đại diện    |
|                            |    hiện tại.                                                           |
|                            |                                                                        |
|                            | 3.2a. Tệp sai định dạng hoặc vượt kích thước: từ chối, hướng dẫn chọn  |
|                            |    ảnh khác.                                                           |
|                            |                                                                        |
|                            | 1.3b, 2.2c, 3.2b. Xác thực không hợp lệ: từ chối và yêu cầu đăng nhập  |
|                            |    lại.                                                                |
|                            |                                                                        |
|                            | 1.3c, 2.3a, 3.3a. Lưu hoặc kết nối thất bại: thông báo chưa hoàn tất,  |
|                            |    không hiển thị thành công; giữ thông tin cũ nếu chưa cập nhật. Nếu  |
|                            |    tệp ảnh đã lưu nhưng hồ sơ thất bại, xử lý tệp lưu dở để bảo đảm    |
|                            |    nhất quán.                                                          |
|                            |                                                                        |
|                            | 1.2a, 2.1a. Người dùng hủy trước khi lưu: giữ nguyên thông tin hiện    |
|                            |    tại.                                                                |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: cập nhật hồ sơ phải được xác thực; đổi mật khẩu cần xác     |
|                            |   thực lại. Mật khẩu được truyền an toàn, che mặc định và không ghi    |
|                            |   vào log.                                                             |
|                            |                                                                        |
|                            | - Tính nhất quán: giao diện chỉ phản ánh thông tin đã lưu; lỗi giữa    |
|                            |   lưu ảnh đại diện và cập nhật hồ sơ không được để hồ sơ tham chiếu    |
|                            |   đến tệp chưa tồn tại.                                                |
|                            |                                                                        |
|                            | - Khả năng sử dụng: lỗi gắn với thao tác hoặc trường cần sửa; hủy      |
|                            |   trước khi lưu không thay đổi thông tin hiện tại.                     |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.6. Tải ảnh lên

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U006                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Tải ảnh lên                                                            |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Lưu một hoặc nhiều ảnh PNG, JPG hoặc JPEG từ thiết bị Android lên thư  |
|                            | viện cá nhân; phân biệt trạng thái lưu trữ và xử lý tìm kiếm.          |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Thiết bị có kết nối Internet.                                        |
|                            |                                                                        |
|                            | - Người dùng có quyền truy cập thư viện ảnh trên thiết bị.             |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Ảnh được lưu hoàn chỉnh trong kho lưu trữ và có thông tin tương ứng  |
|                            |   trong hệ thống.                                                      |
|                            |                                                                        |
|                            | - Dung lượng đã sử dụng được cập nhật sau khi lưu thành công.          |
|                            |                                                                        |
|                            | - Người dùng nhận được kết quả tải lên của từng ảnh.                   |
|                            |                                                                        |
|                            | - Trạng thái xử lý ảnh phục vụ tìm kiếm được thể hiện riêng nếu quá    |
|                            |   trình này chưa hoàn tất.                                             |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Tại Thư viện, người dùng nhấn biểu tượng tải lên để mở màn hình     |
|                            |    “Tải ảnh lên”.                                                      |
|                            |                                                                        |
|                            | 2. Hệ thống hiển thị “Ảnh trên thiết bị”; người dùng chọn một hoặc     |
|                            |    nhiều ảnh. Ảnh được chọn có dấu tích; màn hình cập nhật số ảnh,     |
|                            |    tổng kích thước và dung lượng còn lại.                              |
|                            |                                                                        |
|                            | 3. Hệ thống kiểm tra quyền, định dạng PNG/JPG/JPEG, giới hạn kích      |
|                            |    thước và dung lượng tài khoản; hiển thị khả năng tải lên của các    |
|                            |    ảnh đã chọn.                                                        |
|                            |                                                                        |
|                            | 4. Người dùng nhấn “Tải N ảnh lên”, với N là số ảnh đã chọn; hệ thống  |
|                            |    tải từng ảnh và hiển thị trạng thái xử lý.                          |
|                            |                                                                        |
|                            | 5. Với từng ảnh hợp lệ, hệ thống lưu tệp và thông tin ảnh, cập nhật    |
|                            |    dung lượng khi lưu hoàn tất rồi xử lý phục vụ tìm kiếm.             |
|                            |                                                                        |
|                            | 6. Hệ thống mở “Kết quả tải lên”, hiển thị số ảnh đã lưu và trạng thái |
|                            |    riêng từng ảnh; ảnh đang chuẩn bị tìm kiếm có trạng thái “Đang xử   |
|                            |    lý tìm kiếm”.                                                       |
|                            |                                                                        |
|                            | 7. Người dùng nhấn “Xem thư viện” để xem ảnh theo U007 hoặc “Tải thêm  |
|                            |    ảnh” để quay lại chọn ảnh.                                          |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 2a. Người dùng nhấn “Hủy chọn”: xóa lựa chọn, không xóa ảnh trên thiết |
|                            |    bị; có thể chọn lại hoặc quay lại thư viện.                         |
|                            |                                                                        |
|                            | 2b. Không có quyền chọn ảnh: thông báo, hướng dẫn cấp quyền hoặc chọn  |
|                            |    lại; không bắt đầu tải.                                             |
|                            |                                                                        |
|                            | 3a. Sai định dạng hoặc vượt kích thước: từ chối ảnh đó và nêu lý do;   |
|                            |    không ghi nhận là đã lưu.                                           |
|                            |                                                                        |
|                            | 3b. Thiếu dung lượng: hiển thị “Dung lượng đã đầy”, mức đã dùng/giới   |
|                            |    hạn và dung lượng cần giải phóng. “Quản lý ảnh” dẫn về thư viện để  |
|                            |    dọn ảnh; “Quay lại” trở về màn hình trước.                          |
|                            |                                                                        |
|                            | 4a. Không chọn ảnh: không gửi yêu cầu tải lên.                         |
|                            |                                                                        |
|                            | 5a. Lưu tệp hoặc thông tin ảnh thất bại: xử lý dữ liệu lưu dở, không   |
|                            |    cập nhật thành công hoặc cộng dung lượng sai.                       |
|                            |                                                                        |
|                            | 6a. Chỉ một phần ảnh thành công: hiển thị “Đã lưu X trong N ảnh”, chỉ  |
|                            |    rõ ảnh lỗi và lý do. Người dùng nhấn “Thử lại K ảnh lỗi” để gửi lại |
|                            |    riêng ảnh lỗi, giữ kết quả các ảnh đã lưu.                          |
|                            |                                                                        |
|                            | 6b. Ảnh đã lưu nhưng chưa xử lý xong: vẫn cho xem trong thư viện; chỉ  |
|                            |    báo sẵn sàng tìm kiếm khi xử lý hoàn tất.                           |
|                            |                                                                        |
|                            | 4b. Kết nối gián đoạn, chưa xác định được kết quả: kiểm tra trạng thái |
|                            |    lưu trước khi thử lại để tránh ghi nhận trùng.                      |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: ảnh được truyền qua kết nối mã hóa và lưu trong phạm vi     |
|                            |   truy cập của chủ sở hữu; Backend kiểm tra nội dung tệp phù hợp định  |
|                            |   dạng, không chỉ dựa vào phần mở rộng.                                |
|                            |                                                                        |
|                            | - Tính nhất quán: tệp, thông tin ảnh và dung lượng phải khớp nhau; các |
|                            |   lượt tải đồng thời không được làm vượt hạn mức. Lỗi lưu phải được xử |
|                            |   lý mà không ghi nhận thành công sai.                                 |
|                            |                                                                        |
|                            | - Khả năng sử dụng: hiển thị tiến trình hoặc trạng thái tải, kết quả   |
|                            |   riêng từng ảnh và trạng thái xử lý tìm kiếm; lỗi của một ảnh không   |
|                            |   làm mất kết quả các ảnh đã lưu.                                      |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.7. Xem thư viện, ảnh và kỷ niệm

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U007                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xem thư viện, ảnh và kỷ niệm                                           |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép duyệt ảnh cá nhân, xem nội dung và thông tin, hoặc xem ảnh    |
|                            | theo các danh mục Yêu thích và Kỷ niệm.                                |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có kết nối Internet.                      |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Hiển thị đúng ảnh và thông tin thuộc tài khoản hiện tại.             |
|                            |                                                                        |
|                            | - Chỉ đọc dữ liệu; không thay đổi ảnh, album hoặc dung lượng.          |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Duyệt thư viện và xem ảnh.                                          |
|                            |                                                                        |
|                            | 1.1. Sau đăng nhập hoặc khi nhấn tab “Thư viện”, hệ thống kiểm tra     |
|                            |    quyền và hiển thị ảnh đã lưu của tài khoản.                         |
|                            |                                                                        |
|                            | 1.2. Màn hình Thư viện có tổng số ảnh, khu vực ảnh nổi bật, “Ảnh gần   |
|                            |    đây” theo tháng, các lối vào “Yêu thích”, “Kỷ niệm” và thanh điều   |
|                            |    hướng.                                                              |
|                            |                                                                        |
|                            | 1.3. Người dùng nhấn một ảnh; hệ thống kiểm tra quyền và mở “Thông tin |
|                            |    ảnh”, hiển thị ảnh, tên, dung lượng, kích thước, ngày tải lên, ngày |
|                            |    chụp và địa điểm nếu có.                                            |
|                            |                                                                        |
|                            | 1.4. Tại Thông tin ảnh, người dùng có thể chọn biểu tượng trái tim     |
|                            |    theo U008, “Đổi tên ảnh” theo U009, “Xóa khỏi thư viện” theo U010,  |
|                            |    hoặc mũi tên quay lại.                                              |
|                            |                                                                        |
|                            | 2. Xem danh mục Yêu thích.                                             |
|                            |                                                                        |
|                            | 2.1. Người dùng nhấn “Yêu thích” trên Thư viện; hệ thống lấy các ảnh   |
|                            |    đã đánh dấu thuộc tài khoản và mở danh mục “Yêu thích”.             |
|                            |                                                                        |
|                            | 2.2. Người dùng chọn ảnh để xem theo bước 1.3; có thể dùng thanh điều  |
|                            |    hướng để trở về Thư viện hoặc Album.                                |
|                            |                                                                        |
|                            | 3. Xem danh mục Kỷ niệm.                                               |
|                            |                                                                        |
|                            | 3.1. Người dùng nhấn “Kỷ niệm”; hệ thống xác định ngày hiện tại và lấy |
|                            |    ảnh có ngày chụp cùng ngày, tháng vào 1, 2, 5 hoặc 10 năm trước.    |
|                            |                                                                        |
|                            | 3.2. Hệ thống hiển thị ảnh theo mốc năm và thời gian tương ứng; mẫu    |
|                            |    hiện minh họa “Ngày này năm trước”. Người dùng nhấn ảnh để xem theo |
|                            |    bước 1.3.                                                           |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 1.1a, 2.1a. Chưa có ảnh trong danh sách tương ứng: hiển thị trạng thái |
|                            |    trống; không lấy ảnh từ tài khoản khác.                             |
|                            |                                                                        |
|                            | 1.3a. Thiếu ngày chụp hoặc địa điểm: hiển thị “Chưa có thông tin”,     |
|                            |    không dùng ngày tải lên thay ngày chụp.                             |
|                            |                                                                        |
|                            | 1.3b. Ảnh không tồn tại hoặc không thuộc tài khoản: từ chối truy cập,  |
|                            |    thông báo và cập nhật danh sách.                                    |
|                            |                                                                        |
|                            | 3.1a. Ảnh thiếu ngày chụp: không đưa vào Kỷ niệm.                      |
|                            |                                                                        |
|                            | 3.1b. Không có ảnh phù hợp: hiển thị chưa có kỷ niệm; nếu ngày đối     |
|                            |    chiếu không tồn tại, không lấy ảnh ngày khác thay thế.              |
|                            |                                                                        |
|                            | 1.1b, 1.3c, 2.1b, 3.1c. Phiên không hợp lệ: hiển thị màn hình Phiên    |
|                            |    đăng nhập và nút “Đăng nhập lại”.                                   |
|                            |                                                                        |
|                            | 1.1c, 1.3d, 2.1c, 3.1d. Lỗi kết nối hoặc truy xuất: thông báo và cho   |
|                            |    phép thử lại, không xem lỗi như danh sách rỗng; lỗi ảnh xem trước   |
|                            |    không ngăn hiển thị thông tin đã tải được.                          |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Quyền riêng tư: ảnh gốc, ảnh xem trước và metadata đều được giới hạn |
|                            |   theo tài khoản; dữ liệu đệm không được hiển thị cho tài khoản khác   |
|                            |   khi đổi người đăng nhập.                                             |
|                            |                                                                        |
|                            | - Hiệu quả sử dụng tài nguyên: tải danh sách theo từng phần và tải nội |
|                            |   dung ảnh khi cần, tránh tải toàn bộ ảnh gốc cùng lúc; hiển thị trạng |
|                            |   thái đang tải để người dùng theo dõi.                                |
|                            |                                                                        |
|                            | - Độ chính xác: ngày chụp và ngày tải lên được phân biệt; kết quả Kỷ   |
|                            |   niệm được tính nhất quán theo quy ước ngày, múi giờ của hệ thống và  |
|                            |   không suy đoán metadata còn thiếu.                                   |
|                            |                                                                        |
|                            | - Khả năng sử dụng: phân biệt danh sách trống, chưa có kỷ niệm và lỗi  |
|                            |   tải; lỗi một ảnh không ngăn xem các ảnh khác đã tải được.            |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.8. Đánh dấu hoặc bỏ yêu thích ảnh

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U008                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Đánh dấu hoặc bỏ yêu thích ảnh                                         |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Thay đổi trạng thái yêu thích của ảnh; xem danh mục Yêu thích được mô  |
|                            | tả trong U007.                                                         |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có kết nối Internet.                      |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Trạng thái yêu thích được lưu và danh mục phản ánh thay đổi.         |
|                            |                                                                        |
|                            | - Không sao chép hoặc xóa ảnh gốc, không thay đổi dung lượng.          |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở “Thông tin ảnh” từ thư viện hoặc danh mục Yêu thích.  |
|                            |                                                                        |
|                            | 2. Người dùng nhấn biểu tượng trái tim ở góc trên màn hình để đánh     |
|                            |    dấu; nếu ảnh đã yêu thích, nhấn lại để bỏ đánh dấu.                 |
|                            |                                                                        |
|                            | 3. Backend kiểm tra xác thực, quyền sở hữu và sự tồn tại của ảnh.      |
|                            |                                                                        |
|                            | 4. Hệ thống lưu trạng thái mới rồi cập nhật biểu tượng; khi mở lại     |
|                            |    danh mục Yêu thích theo U007, ảnh xuất hiện hoặc được loại khỏi     |
|                            |    danh mục tương ứng.                                                 |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a. Ảnh không tồn tại hoặc không thuộc tài khoản: từ chối và thông     |
|                            |    báo, không thay đổi dữ liệu.                                        |
|                            |                                                                        |
|                            | 3b. Phiên hết hạn: yêu cầu “Đăng nhập lại”.                            |
|                            |                                                                        |
|                            | 4a. Lưu hoặc kết nối thất bại: thông báo và giữ trạng thái đã lưu      |
|                            |    trước đó; không hiển thị cập nhật như đã thành công.                |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: kiểm tra quyền sở hữu tại Backend trước mỗi thay đổi trạng  |
|                            |   thái yêu thích.                                                      |
|                            |                                                                        |
|                            | - Tính nhất quán: gửi lại yêu cầu đánh dấu hoặc bỏ đánh dấu không tạo  |
|                            |   bản ghi trùng hay đảo trạng thái ngoài ý muốn; giao diện và danh mục |
|                            |   phải phản ánh trạng thái đã lưu.                                     |
|                            |                                                                        |
|                            | - Toàn vẹn dữ liệu: thay đổi trạng thái không sao chép, sửa hoặc xóa   |
|                            |   tệp ảnh, không làm sai dung lượng sử dụng.                           |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.9. Đổi tên ảnh

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U009                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Đổi tên ảnh                                                            |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng thay đổi tên một ảnh đã lưu trong thư viện cá nhân |
|                            | để thuận tiện cho việc nhận biết và quản lý ảnh.                       |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Ảnh cần đổi tên tồn tại trong thư viện của người dùng.               |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Tên ảnh được cập nhật thành công trong hệ thống.                     |
|                            |                                                                        |
|                            | - Nội dung tệp ảnh gốc và các quan hệ album không bị thay đổi.         |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở “Thông tin ảnh” và nhấn “Đổi tên ảnh”.                |
|                            |                                                                        |
|                            | 2. Hệ thống mở màn hình “Đổi tên ảnh” với trường “Tên ảnh”, nút “Lưu   |
|                            |    tên mới” và “Hủy”.                                                  |
|                            |                                                                        |
|                            | 3. Người dùng sửa tên rồi nhấn “Lưu tên mới”.                          |
|                            |                                                                        |
|                            | 4. Hệ thống kiểm tra xác thực, quyền sở hữu, loại bỏ khoảng trắng      |
|                            |    đầu/cuối và kiểm tra quy tắc đặt tên.                               |
|                            |                                                                        |
|                            | 5. Hệ thống lưu tên mới; quay về Thông tin ảnh và hiển thị tên đã cập  |
|                            |    nhật, giữ nội dung và vị trí lưu tệp.                               |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a. Người dùng nhấn “Hủy” hoặc quay lại trước khi lưu: về Thông tin    |
|                            |    ảnh, giữ tên cũ.                                                    |
|                            |                                                                        |
|                            | 4a. Tên trống hoặc không hợp lệ: báo lỗi, yêu cầu sửa ở bước 3; không  |
|                            |    thay đổi tên đã lưu.                                                |
|                            |                                                                        |
|                            | 4b. Ảnh không còn tồn tại hoặc không thuộc tài khoản: từ chối, thông   |
|                            |    báo và cập nhật danh sách.                                          |
|                            |                                                                        |
|                            | 4c. Phiên hết hạn: yêu cầu đăng nhập lại.                              |
|                            |                                                                        |
|                            | 5a. Lưu hoặc kết nối thất bại: thông báo chưa hoàn tất; không hiển thị |
|                            |    tên mới như đã lưu thành công.                                      |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: kiểm tra quyền sở hữu ở phía máy chủ; tên mới được xử lý    |
|                            |   như dữ liệu, không được diễn giải thành đường dẫn lưu tệp hoặc lệnh  |
|                            |   thực thi.                                                            |
|                            |                                                                        |
|                            | - Toàn vẹn dữ liệu: cập nhật tên không thay đổi nội dung ảnh, vị trí   |
|                            |   lưu tệp, quan hệ album hoặc dung lượng; lỗi lưu phải giữ dữ liệu     |
|                            |   nhất quán.                                                           |
|                            |                                                                        |
|                            | - Khả năng sử dụng: lỗi tên không hợp lệ được giải thích rõ; tên hiển  |
|                            |   thị sau thao tác phải khớp kết quả đã lưu.                           |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.10. Xóa ảnh

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U010                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xóa ảnh                                                                |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Xóa ảnh khỏi thư viện và các album liên quan sau khi người dùng xác    |
|                            | nhận; cập nhật dung lượng khi việc xóa hoàn tất.                       |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Ảnh cần xóa tồn tại trong thư viện của người dùng.                   |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Ảnh được xóa khỏi thư viện và kho lưu trữ theo quy trình của hệ      |
|                            |   thống.                                                               |
|                            |                                                                        |
|                            | - Các quan hệ giữa ảnh và những album đang chứa ảnh được loại bỏ.      |
|                            |                                                                        |
|                            | - Dung lượng sử dụng của tài khoản được cập nhật sau khi xóa thành     |
|                            |   công.                                                                |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở “Thông tin ảnh” và nhấn “Xóa khỏi thư viện”.          |
|                            |                                                                        |
|                            | 2. Hệ thống mở “Xóa ảnh”, chỉ rõ tên ảnh, thông báo ảnh sẽ bị xóa khỏi |
|                            |    thư viện và album liên quan, không thể khôi phục qua ứng dụng.      |
|                            |                                                                        |
|                            | 3. Người dùng nhấn “Xóa ảnh” để xác nhận.                              |
|                            |                                                                        |
|                            | 4. Backend kiểm tra lại xác thực, sự tồn tại và quyền sở hữu ảnh; thực |
|                            |    hiện xóa tệp, thông tin ảnh, quan hệ album và trạng thái yêu thích  |
|                            |    liên quan.                                                          |
|                            |                                                                        |
|                            | 5. Sau khi xóa hoàn tất, hệ thống cập nhật dung lượng, thông báo kết   |
|                            |    quả và cập nhật thư viện cùng các danh mục; ảnh không còn xuất hiện |
|                            |    khi tải lại.                                                        |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a. Người dùng nhấn “Giữ lại ảnh” hoặc quay lại trước xác nhận: đóng   |
|                            |    màn hình xóa, giữ nguyên dữ liệu.                                   |
|                            |                                                                        |
|                            | 4a. Phiên không hợp lệ: từ chối và yêu cầu đăng nhập lại.              |
|                            |                                                                        |
|                            | 4b. Không có quyền hoặc ảnh không còn tồn tại: thông báo, không thực   |
|                            |    hiện xóa dữ liệu ngoài quyền; cập nhật danh sách nếu ảnh đã bị xóa. |
|                            |                                                                        |
|                            | 4c. Xóa tệp hoặc dữ liệu liên quan thất bại: thông báo chưa hoàn tất   |
|                            |    và xử lý trạng thái để bảo đảm nhất quán; không báo thành công.     |
|                            |                                                                        |
|                            | 5a. Chưa cập nhật được dung lượng: báo trạng thái chưa hoàn tất, đối   |
|                            |    chiếu lại số liệu; gửi lại cùng yêu cầu không được trừ dung lượng   |
|                            |    nhiều lần.                                                          |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - An toàn dữ liệu: bước xác nhận phải chỉ rõ ảnh sẽ xóa; hủy không tạo |
|                            |   thay đổi. Kiểm tra lại quyền và đối tượng ở phía máy chủ khi thực    |
|                            |   thi.                                                                 |
|                            |                                                                        |
|                            | - Tính nhất quán: xóa tệp, thông tin ảnh, quan hệ album, trạng thái    |
|                            |   yêu thích và cập nhật dung lượng phải có cơ chế xử lý lỗi; không báo |
|                            |   hoàn tất nếu còn phần việc thất bại.                                 |
|                            |                                                                        |
|                            | - Độ tin cậy: gửi lại yêu cầu xóa không được trừ dung lượng nhiều lần; |
|                            |   ảnh đã xóa không còn xuất hiện sau khi tải lại thư viện, album hoặc  |
|                            |   các danh mục.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.11. Tạo album

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U011                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Tạo album                                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Tạo album cá nhân, có thể chọn ảnh từ thư viện hoặc tạo album chưa có  |
|                            | ảnh.                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có kết nối Internet.                      |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Album mới thuộc tài khoản hiện tại, chứa các ảnh đã chọn hoặc chưa   |
|                            |   có ảnh.                                                              |
|                            |                                                                        |
|                            | - Không sao chép tệp ảnh hoặc thay đổi dung lượng ảnh gốc.             |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Tại tab Album, người dùng nhấn “Tạo album mới”; nếu danh sách       |
|                            |    trống, nhấn “Tạo album”.                                            |
|                            |                                                                        |
|                            | 2. Hệ thống mở “Tạo album” với trường “Tên album”, khu vực “Ảnh trong  |
|                            |    album” và nút “Chọn ảnh từ thư viện”, “Bỏ chọn ảnh”, “Tạo album”,   |
|                            |    “Hủy”.                                                              |
|                            |                                                                        |
|                            | 3. Người dùng nhập tên, có thể chọn ảnh từ thư viện hoặc bỏ lựa chọn;  |
|                            |    không bắt buộc chọn ảnh.                                            |
|                            |                                                                        |
|                            | 4. Người dùng nhấn “Tạo album”; hệ thống kiểm tra xác thực, tên và     |
|                            |    quyền sở hữu các ảnh được chọn.                                     |
|                            |                                                                        |
|                            | 5. Hệ thống lưu album thuộc tài khoản hiện tại và tạo quan hệ với các  |
|                            |    ảnh hợp lệ đã chọn, không sao chép tệp.                             |
|                            |                                                                        |
|                            | 6. Hệ thống mở album vừa tạo, hiển thị tên, số ảnh và các thao tác     |
|                            |    xem, đổi tên theo U012.                                             |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a. Nhấn “Bỏ chọn ảnh”: xóa lựa chọn, không xóa ảnh gốc; vẫn có thể    |
|                            |    tạo album rỗng.                                                     |
|                            |                                                                        |
|                            | 4a. Tên trống hoặc chỉ có khoảng trắng: hiển thị “Tên album chưa hợp   |
|                            |    lệ”; chọn “Sửa tên” để quay lại bước 3 hoặc “Hủy” để kết thúc.      |
|                            |                                                                        |
|                            | 4b. Nếu áp dụng quy tắc tên album duy nhất, tên trùng hiển thị “Tên    |
|                            |    album đã được dùng”; người dùng sửa tên hoặc hủy. Quy tắc này cần   |
|                            |    được nhóm xác nhận.                                                 |
|                            |                                                                        |
|                            | 4c. Ảnh không tồn tại hoặc không thuộc tài khoản: không tạo quan hệ    |
|                            |    với ảnh đó, thông báo để chọn lại trước khi hoàn tất.               |
|                            |                                                                        |
|                            | 4d. Phiên hết hạn: từ chối và yêu cầu đăng nhập lại.                   |
|                            |                                                                        |
|                            | 2a. Người dùng nhấn “Hủy” hoặc quay lại trước khi lưu: không tạo       |
|                            |    album.                                                              |
|                            |                                                                        |
|                            | 5a. Lưu hoặc kết nối thất bại: thông báo chưa hoàn tất, xử lý dữ liệu  |
|                            |    lưu dở trước khi thử lại để tránh album trùng; không báo thành      |
|                            |    công.                                                               |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: chỉ tạo album cho tài khoản đã xác thực; kiểm tra quyền sở  |
|                            |   hữu các ảnh được chọn, tên album được xử lý như dữ liệu.             |
|                            |                                                                        |
|                            | - Tính nhất quán: tên, thông tin sở hữu và quan hệ ảnh được lưu nhất   |
|                            |   quán; lỗi hoặc gửi lại yêu cầu không được tạo dữ liệu dở dang hay    |
|                            |   album trùng ngoài ý muốn.                                            |
|                            |                                                                        |
|                            | - Khả năng sử dụng: phân biệt tạo thành công và lỗi; chỉ hiển thị      |
|                            |   album theo dữ liệu đã lưu.                                           |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.12. Xem và đổi tên album

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U012                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xem và đổi tên album                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Duyệt danh sách album cá nhân, xem ảnh trong album và đổi tên album    |
|                            | đang mở.                                                               |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Người dùng có quyền truy cập danh sách album cá nhân.                |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Danh sách album thuộc tài khoản hiện tại được hiển thị trên ứng      |
|                            |   dụng.                                                                |
|                            |                                                                        |
|                            | - Khi người dùng chọn một album, hệ thống hiển thị danh sách ảnh thuộc |
|                            |   album đó.                                                            |
|                            |                                                                        |
|                            | - Khi đổi tên thành công, album hiển thị tên mới; giữ nguyên các ảnh,  |
|                            |   quan hệ và dung lượng.                                               |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Xem album.                                                          |
|                            |                                                                        |
|                            | 1.1. Người dùng chọn tab “Album” trên thanh điều hướng.                |
|                            |                                                                        |
|                            | 1.2. Hệ thống kiểm tra quyền, lấy album của tài khoản và hiển thị tên, |
|                            |    ảnh minh họa, số ảnh cùng nút “Tạo album mới”.                      |
|                            |                                                                        |
|                            | 1.3. Người dùng nhấn một album; hệ thống kiểm tra quyền sở hữu và lấy  |
|                            |    danh sách ảnh liên kết.                                             |
|                            |                                                                        |
|                            | 1.4. Hệ thống mở album với tên, số ảnh, nút “Thêm ảnh”, “Đổi tên”,     |
|                            |    “Xóa album” và lựa chọn “Chọn ảnh để loại khỏi album”.              |
|                            |                                                                        |
|                            | 1.5. Người dùng chọn ảnh để xem theo U007, “Đổi tên” theo luồng 2 bên  |
|                            |    dưới, thêm/gỡ ảnh theo U013 hoặc xóa album theo U014.               |
|                            |                                                                        |
|                            | 2. Đổi tên album đang xem.                                             |
|                            |                                                                        |
|                            | 2.1. Người dùng nhấn “Đổi tên” tại album đang mở.                      |
|                            |                                                                        |
|                            | 2.2. Hệ thống mở “Đổi tên album”, hiển thị tên hiện tại và trường “Tên |
|                            |    album mới”.                                                         |
|                            |                                                                        |
|                            | 2.3. Người dùng nhập tên mới rồi nhấn “Lưu tên mới”.                   |
|                            |                                                                        |
|                            | 2.4. Hệ thống kiểm tra xác thực, quyền sở hữu, sự tồn tại của album và |
|                            |    tính hợp lệ của tên; lưu tên mới khi hợp lệ.                        |
|                            |                                                                        |
|                            | 2.5. Hệ thống trở về album, hiển thị tên đã cập nhật và giữ nguyên     |
|                            |    danh sách ảnh.                                                      |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 1.2a. Chưa có album: hiển thị “Chưa có album”; “Tạo album” chuyển sang |
|                            |    U011, “Về thư viện” trở về Thư viện.                                |
|                            |                                                                        |
|                            | 1.3a, 2.4a. Album không tồn tại hoặc không thuộc tài khoản: từ chối,   |
|                            |    thông báo và cập nhật danh sách.                                    |
|                            |                                                                        |
|                            | 1.4a. Album rỗng: hiển thị “Album chưa có ảnh”; “Thêm ảnh từ thư viện” |
|                            |    chuyển sang U013, “Về danh sách album” trở lại bước 1.2.            |
|                            |                                                                        |
|                            | 2.4b. Tên trống hoặc chỉ có khoảng trắng: hiển thị “Tên album chưa hợp |
|                            |    lệ”; chọn “Sửa tên” để quay lại bước 2.3 hoặc “Hủy” để kết thúc.    |
|                            |                                                                        |
|                            | 2.4c. Nếu áp dụng quy tắc tên album duy nhất, tên trùng hiển thị “Tên  |
|                            |    album đã được dùng”; người dùng sửa tên hoặc hủy. Quy tắc này cần   |
|                            |    được nhóm xác nhận.                                                 |
|                            |                                                                        |
|                            | 2.3a. Nhấn “Hủy” hoặc quay lại trước khi lưu: trở về album, giữ tên    |
|                            |    cũ.                                                                 |
|                            |                                                                        |
|                            | 1.2b, 1.3b, 2.4d. Phiên hết hạn: yêu cầu đăng nhập lại.                |
|                            |                                                                        |
|                            | 1.2c, 1.3c. Lỗi lấy danh sách: báo lỗi, cho phép thử lại; không hiển   |
|                            |    thị như album trống.                                                |
|                            |                                                                        |
|                            | 2.4e. Lưu hoặc kết nối thất bại: báo chưa hoàn tất; không hiển thị tên |
|                            |    mới như đã lưu thành công, giữ dữ liệu nhất quán.                   |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Quyền riêng tư: kiểm tra quyền cho cả album và ảnh bên trong; ảnh    |
|                            |   xem trước, nội dung và metadata không được lộ sang tài khoản khác.   |
|                            |                                                                        |
|                            | - Hiệu quả sử dụng tài nguyên: tải danh sách album và ảnh theo từng    |
|                            |   phần, tránh tải toàn bộ ảnh gốc khi chỉ duyệt danh sách.             |
|                            |                                                                        |
|                            | - Khả năng sử dụng: phân biệt chưa có album, album trống và lỗi truy   |
|                            |   xuất; dữ liệu hiển thị khi tải lại phải phản ánh thay đổi đã lưu.    |
|                            |                                                                        |
|                            | - Bảo mật khi cập nhật: Backend kiểm tra lại quyền trước khi đổi tên,  |
|                            |   không tin riêng mã album do ứng dụng gửi lên.                        |
|                            |                                                                        |
|                            | - Toàn vẹn dữ liệu: đổi tên chỉ cập nhật tên album, không thay đổi     |
|                            |   danh sách ảnh, tệp gốc, các album khác hoặc dung lượng; giao diện    |
|                            |   phản ánh tên đã lưu.                                                 |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.13. Thêm hoặc gỡ ảnh khỏi album

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U013                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Thêm hoặc gỡ ảnh khỏi album                                            |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cập nhật tập ảnh trong album bằng cách thêm hoặc gỡ quan hệ với ảnh    |
|                            | trong thư viện.                                                        |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có kết nối Internet.                      |
|                            |                                                                        |
|                            | - Người dùng truy cập chức năng quản lý album; sự tồn tại và quyền sở  |
|                            |   hữu được kiểm tra khi thực hiện.                                     |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Quan hệ ảnh–album được cập nhật khi thành công; không tạo quan hệ    |
|                            |   trùng lặp.                                                           |
|                            |                                                                        |
|                            | - Ảnh gốc, quan hệ với album khác và dung lượng không bị thay đổi.     |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Thêm ảnh vào album.                                                 |
|                            |                                                                        |
|                            | 1.1. Người dùng mở album và nhấn “Thêm ảnh”; với album rỗng, nhấn      |
|                            |    “Thêm ảnh từ thư viện”.                                             |
|                            |                                                                        |
|                            | 1.2. Hệ thống mở “Thêm ảnh vào album”, hiển thị tên album và ảnh đã    |
|                            |    lưu trong thư viện của tài khoản.                                   |
|                            |                                                                        |
|                            | 1.3. Người dùng chọn một hoặc nhiều ảnh; dấu tích và dòng “Đã chọn N   |
|                            |    ảnh từ thư viện” phản ánh lựa chọn.                                 |
|                            |                                                                        |
|                            | 1.4. Người dùng nhấn “Thêm N ảnh”; hệ thống kiểm tra xác thực, quyền   |
|                            |    sở hữu album, từng ảnh và sự tồn tại của dữ liệu.                   |
|                            |                                                                        |
|                            | 1.5. Hệ thống chỉ tạo các quan hệ chưa có, thông báo kết quả và trở    |
|                            |    lại album với số ảnh, danh sách đã cập nhật.                        |
|                            |                                                                        |
|                            | 2. Gỡ ảnh khỏi album.                                                  |
|                            |                                                                        |
|                            | 2.1. Tại album, người dùng chọn “Chọn ảnh để loại khỏi album”.         |
|                            |                                                                        |
|                            | 2.2. Hệ thống mở “Loại ảnh khỏi album”, hiển thị tên album, các ảnh    |
|                            |    đang thuộc album và lưu ý “Ảnh gốc được giữ trong thư viện”.        |
|                            |                                                                        |
|                            | 2.3. Người dùng chọn ảnh; màn hình cập nhật số lượng và nút “Loại N    |
|                            |    ảnh khỏi album”.                                                    |
|                            |                                                                        |
|                            | 2.4. Người dùng nhấn nút đó; hệ thống kiểm tra xác thực, quyền sở hữu  |
|                            |    và quan hệ ảnh–album.                                               |
|                            |                                                                        |
|                            | 2.5. Hệ thống chỉ xóa quan hệ đã chọn, thông báo kết quả và trở lại    |
|                            |    album với số ảnh mới; ảnh gốc, album khác và dung lượng không thay  |
|                            |    đổi.                                                                |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 1.3a, 2.3a. Nhấn “Hủy” hoặc quay lại trước khi gửi: giữ nguyên album   |
|                            |    và ảnh.                                                             |
|                            |                                                                        |
|                            | 1.4a, 2.4a. Không có ảnh được chọn: không gửi yêu cầu cập nhật.        |
|                            |                                                                        |
|                            | 1.4b, 2.4b. Album không tồn tại hoặc không thuộc tài khoản: từ chối    |
|                            |    toàn bộ yêu cầu.                                                    |
|                            |                                                                        |
|                            | 1.4c. Một ảnh không tồn tại hoặc không thuộc tài khoản: từ chối ảnh    |
|                            |    đó, thông báo kết quả tương ứng.                                    |
|                            |                                                                        |
|                            | 1.5a. Ảnh đã có trong album: bỏ qua, không tạo quan hệ trùng; kết quả  |
|                            |    phân biệt ảnh thêm mới và ảnh bị bỏ qua.                            |
|                            |                                                                        |
|                            | 2.4c. Ảnh không còn thuộc album: không gỡ lần nữa, thông báo và cập    |
|                            |    nhật danh sách.                                                     |
|                            |                                                                        |
|                            | 1.4d, 2.4d. Phiên hết hạn: yêu cầu đăng nhập lại.                      |
|                            |                                                                        |
|                            | 1.5b, 2.5a. Lưu hoặc kết nối thất bại: thông báo ảnh đã cập nhật và    |
|                            |    ảnh chưa hoàn tất theo kết quả xác định được; không hiển thị dữ     |
|                            |    liệu chưa lưu như đã thành công. Kiểm tra trạng thái trước khi thử  |
|                            |    lại.                                                                |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: Backend kiểm tra album và từng ảnh thuộc tài khoản hiện     |
|                            |   tại, không tin riêng các mã định danh do ứng dụng gửi.               |
|                            |                                                                        |
|                            | - Tính nhất quán: không tạo quan hệ ảnh–album trùng lặp; gửi lại cùng  |
|                            |   thao tác không được tạo bản sao hoặc làm thay đổi kết quả đã lưu.    |
|                            |                                                                        |
|                            | - Toàn vẹn dữ liệu: thêm hoặc gỡ chỉ tác động quan hệ trong album được |
|                            |   chọn; ảnh gốc, các album khác và dung lượng không bị thay đổi.       |
|                            |                                                                        |
|                            | - Khả năng sử dụng: kết quả phải chỉ rõ ảnh được thêm, bị bỏ qua hoặc  |
|                            |   thất bại; danh sách không hiển thị cập nhật chưa lưu thành công.     |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.14. Xóa album

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U014                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xóa album                                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng xóa album không còn sử dụng khỏi thư viện cá nhân. |
|                            | Việc xóa chỉ loại bỏ thông tin album và các quan hệ giữa album với     |
|                            | ảnh, không xóa các tệp ảnh gốc trong thư viện.                         |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Album cần xóa tồn tại và thuộc tài khoản hiện tại.                   |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Album được xóa khỏi danh sách album của người dùng.                  |
|                            |                                                                        |
|                            | - Các quan hệ giữa album và những ảnh thuộc album được loại bỏ.        |
|                            |                                                                        |
|                            | - Các ảnh gốc vẫn được giữ nguyên trong thư viện cá nhân.              |
|                            |                                                                        |
|                            | - Dung lượng sử dụng của tài khoản không thay đổi.                     |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở album và nhấn “Xóa album”.                            |
|                            |                                                                        |
|                            | 2. Hệ thống mở “Xóa album”, hiển thị tên album, số ảnh và thông báo    |
|                            |    ảnh gốc vẫn ở thư viện; có nút “Xóa album”, “Giữ lại album”.        |
|                            |                                                                        |
|                            | 3. Người dùng nhấn “Xóa album” để xác nhận.                            |
|                            |                                                                        |
|                            | 4. Hệ thống kiểm tra lại xác thực, quyền sở hữu và sự tồn tại của      |
|                            |    album.                                                              |
|                            |                                                                        |
|                            | 5. Hệ thống xóa thông tin album và các quan hệ ảnh–album; giữ ảnh gốc, |
|                            |    trạng thái yêu thích, album khác và dung lượng.                     |
|                            |                                                                        |
|                            | 6. Hệ thống thông báo kết quả và trở về danh sách album đã cập nhật.   |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a. Nhấn “Giữ lại album” hoặc quay lại trước xác nhận: đóng màn hình   |
|                            |    xóa, giữ nguyên dữ liệu.                                            |
|                            |                                                                        |
|                            | 4a. Phiên hết hạn: từ chối, yêu cầu đăng nhập lại.                     |
|                            |                                                                        |
|                            | 4b. Album không tồn tại hoặc không thuộc tài khoản: không thực hiện    |
|                            |    xóa ngoài quyền; thông báo và cập nhật danh sách.                   |
|                            |                                                                        |
|                            | 5a. Không xóa được album hoặc quan hệ ảnh–album: báo chưa hoàn tất và  |
|                            |    xử lý dữ liệu nhất quán, không báo thành công.                      |
|                            |                                                                        |
|                            | 6a. Mất kết nối sau khi gửi: kiểm tra kết quả đã lưu trước khi thử     |
|                            |    lại; không xóa ảnh gốc để xử lý lỗi xóa album.                      |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - An toàn dữ liệu: xác nhận phải chỉ rõ album cần xóa; Backend kiểm    |
|                            |   tra lại quyền trước khi thực hiện, hủy không làm thay đổi dữ liệu.   |
|                            |                                                                        |
|                            | - Tính nhất quán: thông tin album và các quan hệ ảnh–album được xử lý  |
|                            |   nhất quán; gửi lại yêu cầu không gây lỗi dữ liệu hoặc báo thành công |
|                            |   khi việc xóa chưa hoàn tất.                                          |
|                            |                                                                        |
|                            | - Toàn vẹn dữ liệu: ảnh gốc, trạng thái yêu thích, album khác và dung  |
|                            |   lượng lưu trữ không bị ảnh hưởng bởi việc xóa album.                 |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.15. Xem dung lượng lưu trữ

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U015                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xem dung lượng lưu trữ                                                 |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng theo dõi dung lượng lưu trữ đã sử dụng và giới hạn |
|                            | lưu trữ của gói hiện tại để chủ động quản lý thư viện ảnh, cân đối     |
|                            | dung lượng và kiểm soát việc tải thêm ảnh lên hệ thống.                |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Tài khoản đã được thiết lập thông tin giới hạn lưu trữ.              |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Dung lượng đã sử dụng và giới hạn lưu trữ của tài khoản được hiển    |
|                            |   thị trên ứng dụng.                                                   |
|                            |                                                                        |
|                            | - Dung lượng còn lại được xác định và hiển thị cho người dùng.         |
|                            |                                                                        |
|                            | - Người dùng biết được khả năng lưu trữ còn lại để cân nhắc việc tải   |
|                            |   thêm ảnh hoặc xóa những ảnh không còn cần thiết.                     |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở màn hình “Tài khoản”.                                 |
|                            |                                                                        |
|                            | 2. Hệ thống kiểm tra xác thực và truy xuất số liệu dung lượng của tài  |
|                            |    khoản hiện tại.                                                     |
|                            |                                                                        |
|                            | 3. Màn hình hiển thị thanh dung lượng, mức đã dùng/giới hạn, phần “Còn |
|                            |    lại”, “Gói hiện tại” và “Ảnh đã lưu”; số liệu lấy từ dữ liệu thực   |
|                            |    tế, không cố định theo mẫu.                                         |
|                            |                                                                        |
|                            | 4. Nếu muốn dọn dữ liệu, người dùng nhấn “Quản lý thư viện” để trở về  |
|                            |    thư viện, chọn ảnh và thực hiện U010.                               |
|                            |                                                                        |
|                            | 5. Sau tải ảnh hoặc xóa ảnh thành công, hệ thống cập nhật dung lượng;  |
|                            |    khi mở lại Tài khoản, hiển thị số liệu mới.                         |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 2a. Phiên hết hạn: hiển thị yêu cầu và nút “Đăng nhập lại”.            |
|                            |                                                                        |
|                            | 2b. Chưa có hạn mức, truy xuất lỗi hoặc số liệu sai lệch: thông báo    |
|                            |    chưa lấy được số liệu chính xác, đối chiếu lại; không hiển thị giá  |
|                            |    trị 0 hoặc hạn mức tự suy đoán.                                     |
|                            |                                                                        |
|                            | 3a. Dung lượng đạt giới hạn: hiển thị còn lại bằng 0; tải thêm ảnh     |
|                            |    phải được kiểm tra và từ chối nếu không đủ chỗ.                     |
|                            |                                                                        |
|                            | 4a. Đang tải ảnh nhưng thiếu dung lượng: màn hình “Dung lượng đã đầy”  |
|                            |    hiển thị phần cần giải phóng; nhấn “Quản lý ảnh” để dọn thư viện    |
|                            |    hoặc “Quay lại” để trở về bước chọn ảnh trong U006.                 |
|                            |                                                                        |
|                            | 5a. Cập nhật số liệu chưa hoàn tất: thông báo trạng thái, chỉ hiển thị |
|                            |    số liệu chính xác sau khi đối chiếu dữ liệu ảnh thực tế.            |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Quyền riêng tư: chỉ cung cấp dung lượng của tài khoản đã xác thực;   |
|                            |   dữ liệu không được lấy theo mã tài khoản chưa kiểm tra quyền.        |
|                            |                                                                        |
|                            | - Độ chính xác: thống nhất đơn vị và cách tính giữa dung lượng đã      |
|                            |   dùng, còn lại và giới hạn; số liệu được cập nhật theo các thao tác   |
|                            |   lưu, xóa đã hoàn tất.                                                |
|                            |                                                                        |
|                            | - Tính nhất quán: các thao tác tải lên, xóa đồng thời không gây cộng   |
|                            |   hoặc trừ dung lượng nhiều lần; có thể đối chiếu số liệu với dữ liệu  |
|                            |   ảnh thực tế.                                                         |
|                            |                                                                        |
|                            | - Khả năng sử dụng: lỗi truy xuất không được hiển thị thành dung lượng |
|                            |   bằng không hoặc một hạn mức tự suy đoán; thông báo rõ khi chưa có số |
|                            |   liệu chính xác.                                                      |
+----------------------------+------------------------------------------------------------------------+
:::

## 5. Bản mẫu (Prototype)

*Nhóm sinh viên trình bày hình vẽ prototype, wireframe của phần mềm ở mục này, có thể sử dụng các công cụ Pencil, Axure RP, Balsamiq Mockups, ... để thực hiện.*

[Hình prototype, wireframe]


<!-- Khi bổ sung nhiều hình, nhóm theo chức năng và ghi tên hoặc Use Case liên quan.
     Chưa cần mã màn hình riêng. -->
