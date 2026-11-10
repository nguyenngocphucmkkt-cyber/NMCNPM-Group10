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
| Quản lý tài khoản   | 1\. Đăng ký tài khoản   | Hệ thống cung cấp chức năng đăng ký tài khoản mới để   |
| và quyền truy cập   |                         | người dùng có không gian lưu trữ ảnh cá nhân.          |
|                     |                         |                                                        |
|                     |                         | - Người dùng phải cung cấp đầy đủ các thông tin bắt    |
|                     |                         |   buộc theo biểu mẫu đăng ký (như email, mật khẩu).    |
|                     |                         | - Hệ thống kiểm tra các trường thông tin bắt buộc      |
|                     |                         |   không được để trống và kiểm tra định dạng dữ liệu    |
|                     |                         |   theo yêu cầu của từng trường.                        |
|                     |                         | - Hệ thống kiểm tra thông tin định danh tài khoản      |
|                     |                         |   đã được sử dụng hay chưa. Không cho phép tạo nhiều   |
|                     |                         |   tài khoản trùng thông tin định danh nếu thông tin    |
|                     |                         |   đó được quy định là duy nhất.                        |
|                     |                         | - Nếu dữ liệu không hợp lệ hoặc thông tin định danh    |
|                     |                         |   đã tồn tại, hệ thống phải thông báo lỗi cụ thể và    |
|                     |                         |   yêu cầu người dùng điều chỉnh.                       |
|                     |                         | - Nếu thông tin hợp lệ, hệ thống tạo tài khoản mới     |
|                     |                         |   và thiết lập không gian lưu trữ riêng tương ứng      |
|                     |                         |   với tài khoản đó.                                    |
|                     |                         | - Mật khẩu phải được lưu dưới dạng đã mã hóa băm       |
|                     |                         |   (hash), không lưu trực tiếp dưới dạng văn bản        |
|                     |                         |   thuần.                                               |
|                     |                         | - Chỉ thông báo đăng ký thành công khi tài khoản       |
|                     |                         |   được tạo thành công. Nếu quá trình tạo tài khoản     |
|                     |                         |   thất bại, hệ thống phải thông báo và không để lại    |
|                     |                         |   tài khoản ở trạng thái tạo dở dang.                  |
|                     +-------------------------+--------------------------------------------------------+
|                     | 2\. Đăng nhập           | Cho phép người dùng đã đăng ký xác thực danh tính để   |
|                     |                         | truy cập vào thư viện ảnh cá nhân.                     |
|                     |                         |                                                        |
|                     |                         | - Người dùng cung cấp thông tin đăng nhập theo         |
|                     |                         |   phương thức xác thực mà hệ thống hỗ trợ.             |
|                     |                         | - Hệ thống kiểm tra thông tin đăng nhập với dữ liệu    |
|                     |                         |   tài khoản đã lưu trữ.                                |
|                     |                         | - Nếu thông tin chính xác, hệ thống tạo phiên đăng     |
|                     |                         |   nhập và xác định tài khoản hiện tại để phục vụ       |
|                     |                         |   các yêu cầu tiếp theo.                               |
|                     |                         | - Nếu thông tin không chính xác hoặc tài khoản         |
|                     |                         |   không hợp lệ, hệ thống từ chối đăng nhập và hiển     |
|                     |                         |   thị thông báo phù hợp.                               |
|                     |                         | - Không tiết lộ cụ thể thông tin nào bị sai trong      |
|                     |                         |   quá trình xác thực nhằm hạn chế việc dò tìm          |
|                     |                         |   tài khoản.                                           |
|                     |                         | - Người dùng chỉ được truy cập dữ liệu cá nhân sau     |
|                     |                         |   khi đăng nhập thành công.                            |
|                     +-------------------------+--------------------------------------------------------+
|                     | 3\. Đăng xuất           | Cho phép người dùng kết thúc phiên truy cập hiện tại.  |
|                     |                         |                                                        |
|                     |                         | - Người dùng có thể thực hiện đăng xuất từ giao diện   |
|                     |                         |   ứng dụng.                                            |
|                     |                         | - Hệ thống kết thúc hoặc vô hiệu hóa phiên đăng nhập   |
|                     |                         |   hiện tại.                                            |
|                     |                         | - Sau khi đăng xuất, người dùng không thể tiếp tục     |
|                     |                         |   truy cập các chức năng yêu cầu xác thực nếu chưa     |
|                     |                         |   đăng nhập lại.                                       |
|                     |                         | - Thông tin xác thực của phiên hiện tại phải được      |
|                     |                         |   xóa hoặc vô hiệu hóa ở phía ứng dụng theo cơ chế     |
|                     |                         |   quản lý phiên.                                       |
|                     |                         | - Việc đăng xuất không làm thay đổi hoặc xóa dữ liệu   |
|                     |                         |   ảnh, album và thông tin tài khoản đã lưu trên        |
|                     |                         |   hệ thống.                                            |
|                     +-------------------------+--------------------------------------------------------+
|                     | 4\. Kiểm tra quyền      | Đảm bảo người dùng chỉ có thể truy cập và thao tác     |
|                     |    truy cập             | trên dữ liệu thuộc tài khoản của mình.                 |
|                     |                         |                                                        |
|                     |                         | - Mỗi yêu cầu truy cập dữ liệu cá nhân phải được       |
|                     |                         |   xác định theo tài khoản đã đăng nhập, không chỉ      |
|                     |                         |   dựa trên thông tin định danh do ứng dụng gửi lên.    |
|                     |                         | - Trước khi thực hiện thao tác đọc, thêm, sửa hoặc     |
|                     |                         |   xóa ảnh và album, Backend phải kiểm tra quyền sở     |
|                     |                         |   hữu dữ liệu tương ứng.                               |
|                     |                         | - Người dùng chỉ được xem và quản lý ảnh, album và     |
|                     |                         |   thông tin dung lượng thuộc tài khoản của mình.       |
|                     |                         | - Hệ thống phải từ chối yêu cầu truy cập hoặc thay     |
|                     |                         |   đổi dữ liệu thuộc tài khoản khác, kể cả khi          |
|                     |                         |   người dùng biết được mã định danh của dữ liệu đó.    |
|                     |                         | - Quy tắc kiểm tra quyền phải được áp dụng thống       |
|                     |                         |   nhất cho cả thao tác trực tiếp từ ứng dụng           |
|                     |                         |   Android và thao tác được yêu cầu thông qua tác       |
|                     |                         |   nhân thông minh.                                     |
|                     |                         | - Tác nhân thông minh không được phép truy cập         |
|                     |                         |   trực tiếp cơ sở dữ liệu hoặc kho lưu trữ để đọc      |
|                     |                         |   hay thay đổi dữ liệu người dùng; mọi thao tác        |
|                     |                         |   phải thông qua các chức năng được Backend            |
|                     |                         |   cho phép.                                            |
+---------------------+-------------------------+--------------------------------------------------------+
| Lưu trữ và quản lý  | 1\. Tải ảnh lên         | Cho phép người dùng chọn ảnh từ thiết bị Android và    |
| thư viện ảnh        |                         | tải lên không gian lưu trữ cá nhân trên đám mây.       |
|                     |                         |                                                        |
|                     |                         | - Người dùng có thể chọn một hoặc nhiều ảnh từ thiết   |
|                     |                         |   bị để tải lên.                                       |
|                     |                         | - Hệ thống kiểm tra quyền truy cập và dung lượng còn   |
|                     |                         |   lại của tài khoản trước khi lưu ảnh.                 |
|                     |                         | - Nếu dung lượng còn lại không đủ để lưu ảnh, hệ       |
|                     |                         |   thống phải thông báo rõ nguyên nhân và không ghi     |
|                     |                         |   nhận ảnh đó là đã tải lên thành công.                |
|                     |                         | - Hệ thống chỉ chấp nhận các tệp ảnh thuộc những       |
|                     |                         |   định dạng được hỗ trợ. Các định dạng và giới hạn     |
|                     |                         |   kích thước tệp cụ thể cần được xác định trong cấu    |
|                     |                         |   hình hệ thống.                                       |
|                     |                         | - Trong quá trình tải lên, hệ thống cần thể hiện       |
|                     |                         |   trạng thái xử lý để người dùng biết thao tác đang    |
|                     |                         |   diễn ra.                                             |
|                     |                         | - Sau khi tệp ảnh được lưu hoàn chỉnh vào kho lưu      |
|                     |                         |   trữ, hệ thống tạo hoặc cập nhật thông tin ảnh        |
|                     |                         |   tương ứng trong cơ sở dữ liệu, bao gồm định danh     |
|                     |                         |   ảnh, tài khoản sở hữu, tên ảnh, dung lượng và        |
|                     |                         |   thông tin tham chiếu đến tệp ảnh.                    |
|                     |                         | - Hệ thống chỉ thông báo tải ảnh thành công khi tệp    |
|                     |                         |   ảnh đã được lưu hoàn chỉnh. Nếu quá trình tải lên    |
|                     |                         |   thất bại hoặc bị gián đoạn, ảnh không được ghi       |
|                     |                         |   nhận là đã lưu thành công.                           |
|                     |                         | - Nếu ảnh đã lưu thành công nhưng vẫn đang được xử     |
|                     |                         |   lý để phục vụ chức năng tìm kiếm, hệ thống phải      |
|                     |                         |   hiển thị riêng trạng thái xử lý này. Không được      |
|                     |                         |   thông báo ảnh đã sẵn sàng cho tìm kiếm khi quá       |
|                     |                         |   trình xử lý chưa hoàn tất.                           |
|                     |                         | - Nếu người dùng tải nhiều ảnh cùng lúc, hệ thống      |
|                     |                         |   cần thông báo kết quả riêng cho từng ảnh để xác      |
|                     |                         |   định ảnh nào đã lưu thành công và ảnh nào thất bại.  |
|                     +-------------------------+--------------------------------------------------------+
|                     | 2\. Xem thư viện ảnh    | Cho phép người dùng duyệt danh sách ảnh đã được lưu    |
|                     |                         | trong không gian lưu trữ cá nhân.                      |
|                     |                         |                                                        |
|                     |                         | - Hệ thống hiển thị danh sách các ảnh thuộc tài khoản  |
|                     |                         |   đang đăng nhập.                                      |
|                     |                         | - Mỗi ảnh trong danh sách cần có hình ảnh xem trước    |
|                     |                         |   và tên ảnh để người dùng dễ nhận biết.               |
|                     |                         | - Danh sách không được hiển thị ảnh thuộc tài khoản    |
|                     |                         |   khác.                                                |
|                     |                         | - Hệ thống chỉ hiển thị những ảnh đã được lưu thành    |
|                     |                         |   công. Những ảnh đang tải lên hoặc tải lên thất bại   |
|                     |                         |   không được hiển thị như ảnh đã lưu trong thư viện.   |
|                     |                         | - Khi người dùng mở một ảnh, hệ thống hiển thị ảnh     |
|                     |                         |   tương ứng từ kho lưu trữ.                            |
|                     |                         | - Nếu ảnh không còn tồn tại hoặc không thể tải nội     |
|                     |                         |   dung ảnh, hệ thống phải thông báo lỗi phù hợp        |
|                     |                         |   thay vì hiển thị ảnh không chính xác.                |
|                     +-------------------------+--------------------------------------------------------+
|                     | 3\. Xem thông tin ảnh   | Cho phép người dùng xem thông tin chi tiết của một     |
|                     |                         | ảnh đã lưu trong thư viện.                             |
|                     |                         |                                                        |
|                     |                         | - Hệ thống hiển thị các thông tin cơ bản của ảnh,      |
|                     |                         |   bao gồm tên ảnh, dung lượng và thời điểm tải lên.    |
|                     |                         | - Nếu ảnh có thông tin thời gian chụp hoặc địa điểm    |
|                     |                         |   trong metadata, hệ thống hiển thị các thông tin      |
|                     |                         |   tương ứng.                                           |
|                     |                         | - Thời điểm tải ảnh lên hệ thống và thời điểm ảnh      |
|                     |                         |   được chụp phải được phân biệt rõ ràng, không sử      |
|                     |                         |   dụng thời điểm tải lên để thay thế cho thời điểm     |
|                     |                         |   chụp.                                                |
|                     |                         | - Nếu ảnh không có metadata về thời gian chụp hoặc     |
|                     |                         |   địa điểm, hệ thống không tự suy đoán hoặc hiển thị   |
|                     |                         |   dữ liệu thay thế như thông tin chính xác.            |
|                     |                         | - Người dùng chỉ được xem thông tin của những ảnh      |
|                     |                         |   thuộc tài khoản của mình.                            |
|                     +-------------------------+--------------------------------------------------------+
|                     | 4\. Đổi tên ảnh         | Cho phép người dùng thay đổi tên của ảnh đã lưu        |
|                     |                         | trong thư viện để dễ dàng nhận biết và quản lý.        |
|                     |                         |                                                        |
|                     |                         | - Người dùng chọn một ảnh và nhập tên mới.             |
|                     |                         | - Tên ảnh không được để trống hoặc chỉ chứa các ký     |
|                     |                         |   tự khoảng trắng.                                     |
|                     |                         | - Hệ thống cần loại bỏ khoảng trắng thừa ở đầu và      |
|                     |                         |   cuối tên ảnh trước khi lưu.                          |
|                     |                         | - Tên ảnh mới phải đáp ứng các quy tắc đặt tên hợp     |
|                     |                         |   lệ của hệ thống.                                     |
|                     |                         | - Nếu dữ liệu không hợp lệ, hệ thống thông báo lỗi     |
|                     |                         |   và không thay đổi tên ảnh hiện tại.                  |
|                     |                         | - Nếu dữ liệu hợp lệ, hệ thống cập nhật tên ảnh        |
|                     |                         |   trong cơ sở dữ liệu.                                 |
|                     |                         | - Việc đổi tên chỉ thay đổi thông tin tên ảnh, không   |
|                     |                         |   làm thay đổi nội dung tệp ảnh gốc hoặc vị trí lưu    |
|                     |                         |   trữ của ảnh.                                         |
|                     |                         | - Người dùng không được đổi tên ảnh thuộc tài khoản    |
|                     |                         |   khác.                                                |
|                     +-------------------------+--------------------------------------------------------+
|                     | 5\. Xóa ảnh             | Cho phép người dùng xóa ảnh không còn cần thiết        |
|                     |                         | khỏi thư viện cá nhân.                                 |
|                     |                         |                                                        |
|                     |                         | - Người dùng chọn ảnh cần xóa khỏi thư viện.           |
|                     |                         | - Trước khi thực hiện, hệ thống hiển thị thông tin     |
|                     |                         |   ảnh được chọn và yêu cầu người dùng xác nhận thao    |
|                     |                         |   tác xóa.                                             |
|                     |                         | - Nếu người dùng hủy thao tác, ảnh và các dữ liệu      |
|                     |                         |   liên quan phải được giữ nguyên.                      |
|                     |                         | - Nếu người dùng xác nhận, hệ thống kiểm tra quyền     |
|                     |                         |   sở hữu ảnh trước khi thực hiện xóa.                  |
|                     |                         | - Khi xóa thành công, hệ thống loại bỏ ảnh khỏi        |
|                     |                         |   thư viện và xóa các quan hệ giữa ảnh đó với          |
|                     |                         |   những album đang chứa ảnh.                           |
|                     |                         | - Hệ thống xóa tệp ảnh tương ứng khỏi kho lưu trữ      |
|                     |                         |   và cập nhật thông tin dung lượng đã sử dụng của      |
|                     |                         |   tài khoản.                                           |
|                     |                         | - Chỉ cập nhật trạng thái xóa thành công và dung       |
|                     |                         |   lượng sau khi quá trình xóa được xác nhận hoàn tất.  |
|                     |                         | - Nếu quá trình xóa thất bại, hệ thống phải thông      |
|                     |                         |   báo lỗi và không được ghi nhận thao tác như đã       |
|                     |                         |   hoàn tất.                                            |
|                     +-------------------------+--------------------------------------------------------+
|                     | 6\. Tạo album           | Cho phép người dùng tạo album để phân loại và tổ       |
|                     |                         | chức ảnh theo chủ đề, sự kiện hoặc mục đích sử dụng.   |
|                     |                         |                                                        |
|                     |                         | - Người dùng nhập tên album cần tạo.                   |
|                     |                         | - Tên album không được để trống hoặc chỉ chứa các      |
|                     |                         |   ký tự khoảng trắng.                                  |
|                     |                         | - Hệ thống kiểm tra tính hợp lệ của tên album          |
|                     |                         |   trước khi tạo.                                       |
|                     |                         | - Nếu thông tin không hợp lệ, hệ thống thông báo       |
|                     |                         |   lỗi và yêu cầu người dùng điều chỉnh.                |
|                     |                         | - Nếu thông tin hợp lệ, hệ thống tạo album mới và      |
|                     |                         |   gắn album với tài khoản đang đăng nhập.              |
|                     |                         | - Album mới được tạo ban đầu có thể chưa chứa ảnh.     |
|                     |                         | - Album chỉ lưu thông tin tổ chức và quan hệ với       |
|                     |                         |   các ảnh trong thư viện, không tạo thêm bản sao       |
|                     |                         |   của các tệp ảnh gốc.                                 |
|                     +-------------------------+--------------------------------------------------------+
|                     | 7\. Xem album           | Cho phép người dùng xem danh sách album và các ảnh     |
|                     |                         | thuộc từng album.                                      |
|                     |                         |                                                        |
|                     |                         | - Hệ thống hiển thị danh sách album thuộc tài khoản    |
|                     |                         |   đang đăng nhập.                                      |
|                     |                         | - Khi người dùng chọn một album, hệ thống hiển thị     |
|                     |                         |   danh sách ảnh đang được liên kết với album đó.       |
|                     |                         | - Một ảnh có thể được thêm vào nhiều album khác        |
|                     |                         |   nhau mà không cần tạo nhiều bản sao của ảnh gốc.     |
|                     |                         | - Album chưa có ảnh phải được hiển thị ở trạng thái    |
|                     |                         |   trống, không phát sinh lỗi.                          |
|                     |                         | - Khi một ảnh bị xóa khỏi thư viện, ảnh đó không       |
|                     |                         |   còn xuất hiện trong bất kỳ album nào.                |
|                     |                         | - Người dùng không được xem album thuộc tài khoản      |
|                     |                         |   khác.                                                |
|                     +-------------------------+--------------------------------------------------------+
|                     | 8\. Đổi tên album       | Cho phép người dùng thay đổi tên album đã tạo để       |
|                     |                         | thuận tiện cho việc phân loại và quản lý ảnh.          |
|                     |                         |                                                        |
|                     |                         | - Người dùng chọn album cần đổi tên và nhập tên mới.   |
|                     |                         | - Tên album không được để trống hoặc chỉ chứa các      |
|                     |                         |   ký tự khoảng trắng.                                  |
|                     |                         | - Hệ thống kiểm tra tính hợp lệ của tên mới trước      |
|                     |                         |   khi cập nhật.                                        |
|                     |                         | - Nếu tên mới không hợp lệ, hệ thống thông báo lỗi     |
|                     |                         |   và giữ nguyên tên album hiện tại.                    |
|                     |                         | - Nếu hợp lệ, hệ thống cập nhật tên album trong cơ     |
|                     |                         |   sở dữ liệu.                                          |
|                     |                         | - Việc đổi tên album không làm thay đổi danh sách      |
|                     |                         |   ảnh đang thuộc album đó.                             |
|                     |                         | - Người dùng chỉ được đổi tên album thuộc tài khoản    |
|                     |                         |   của mình.                                            |
|                     +-------------------------+--------------------------------------------------------+
|                     | 9\. Xóa album           | Cho phép người dùng xóa album không còn sử dụng        |
|                     |                         | khỏi danh sách quản lý.                                |
|                     |                         |                                                        |
|                     |                         | - Người dùng chọn album cần xóa.                       |
|                     |                         | - Trước khi xóa, hệ thống hiển thị thông tin album     |
|                     |                         |   và yêu cầu người dùng xác nhận thao tác.             |
|                     |                         | - Nếu người dùng hủy thao tác, album và các quan hệ    |
|                     |                         |   dữ liệu phải được giữ nguyên.                        |
|                     |                         | - Nếu người dùng xác nhận, hệ thống kiểm tra quyền     |
|                     |                         |   sở hữu album trước khi thực hiện.                    |
|                     |                         | - Khi xóa thành công, hệ thống xóa thông tin album     |
|                     |                         |   và các quan hệ giữa album với những ảnh bên trong.   |
|                     |                         | - Việc xóa album không được xóa các tệp ảnh gốc        |
|                     |                         |   khỏi thư viện và không làm thay đổi dung lượng       |
|                     |                         |   lưu trữ đã sử dụng của tài khoản.                    |
|                     |                         | - Nếu quá trình xóa thất bại, hệ thống phải thông      |
|                     |                         |   báo lỗi và giữ dữ liệu ở trạng thái nhất quán.       |
|                     +-------------------------+--------------------------------------------------------+
|                     | 10\. Thêm ảnh vào album | Cho phép người dùng thêm các ảnh đã có trong thư       |
|                     |                         | viện vào một album để tổ chức dữ liệu.                 |
|                     |                         |                                                        |
|                     |                         | - Người dùng chọn album cần thêm ảnh và chọn một       |
|                     |                         |   hoặc nhiều ảnh từ thư viện cá nhân.                  |
|                     |                         | - Hệ thống kiểm tra album và các ảnh được chọn có      |
|                     |                         |   thuộc cùng tài khoản đang đăng nhập hay không.       |
|                     |                         | - Chỉ cho phép thêm những ảnh đã được lưu thành        |
|                     |                         |   công trong thư viện.                                 |
|                     |                         | - Không tạo bản sao mới của ảnh khi thêm vào album;    |
|                     |                         |   hệ thống chỉ tạo quan hệ giữa ảnh và album.          |
|                     |                         | - Nếu ảnh đã tồn tại trong album, hệ thống không       |
|                     |                         |   tạo thêm quan hệ trùng lặp.                          |
|                     |                         | - Nếu thao tác thành công, danh sách ảnh trong         |
|                     |                         |   album được cập nhật.                                 |
|                     |                         | - Nếu có ảnh không hợp lệ hoặc không thuộc quyền       |
|                     |                         |   sở hữu của người dùng, hệ thống phải từ chối         |
|                     |                         |   thao tác tương ứng và thông báo rõ kết quả.          |
|                     +-------------------------+--------------------------------------------------------+
|                     | 11\. Gỡ ảnh khỏi album  | Cho phép người dùng loại bỏ ảnh không còn phù hợp      |
|                     |                         | khỏi một album mà không xóa ảnh gốc khỏi thư viện.     |
|                     |                         |                                                        |
|                     |                         | - Người dùng chọn album và ảnh cần gỡ khỏi album đó.   |
|                     |                         | - Hệ thống kiểm tra quyền sở hữu album và ảnh trước    |
|                     |                         |   khi thực hiện.                                       |
|                     |                         | - Trước khi gỡ, hệ thống cần xác định ảnh có đang      |
|                     |                         |   thuộc album được chọn hay không.                     |
|                     |                         | - Nếu ảnh không thuộc album, hệ thống thông báo        |
|                     |                         |   phù hợp và không thực hiện thay đổi.                 |
|                     |                         | - Nếu thao tác thành công, hệ thống chỉ xóa quan hệ    |
|                     |                         |   giữa ảnh và album tương ứng.                         |
|                     |                         | - Ảnh gốc vẫn được giữ nguyên trong thư viện và có     |
|                     |                         |   thể tiếp tục được thêm vào album khác.               |
|                     |                         | - Việc gỡ ảnh khỏi album không làm thay đổi dung       |
|                     |                         |   lượng lưu trữ đã sử dụng.                            |
|                     +-------------------------+--------------------------------------------------------+
|                     | 12\. Quản lý dung lượng | Cho phép người dùng theo dõi dung lượng đã sử dụng     |
|                     | lưu trữ                 | và giới hạn lưu trữ của gói hiện tại.                  |
|                     |                         |                                                        |
|                     |                         | - Hệ thống hiển thị tổng dung lượng đã sử dụng và      |
|                     |                         |   giới hạn dung lượng tương ứng với gói hiện tại       |
|                     |                         |   của tài khoản.                                       |
|                     |                         | - Thông tin dung lượng phải được quản lý riêng cho     |
|                     |                         |   từng tài khoản.                                      |
|                     |                         | - Hệ thống cập nhật dung lượng sử dụng sau khi ảnh     |
|                     |                         |   được lưu thành công hoặc bị xóa thành công.          |
|                     |                         | - Khi người dùng tải ảnh lên, hệ thống kiểm tra        |
|                     |                         |   dung lượng còn lại trước khi thực hiện lưu trữ.      |
|                     |                         | - Nếu dung lượng còn lại không đủ, hệ thống từ chối    |
|                     |                         |   lưu ảnh và thông báo để người dùng biết cần giải     |
|                     |                         |   phóng dung lượng.                                    |
|                     |                         | - Việc đổi tên ảnh, tạo album, đổi tên album, xóa      |
|                     |                         |   album hoặc gỡ ảnh khỏi album không làm thay đổi      |
|                     |                         |   dung lượng lưu trữ của ảnh gốc.                      |
|                     |                         | - Dung lượng chỉ được giải phóng khi ảnh gốc được      |
|                     |                         |   xóa khỏi thư viện thành công.                        |
|                     |                         | - Nếu có sai lệch trong quá trình cập nhật dung        |
|                     |                         |   lượng, hệ thống cần có cơ chế đối chiếu với dữ       |
|                     |                         |   liệu ảnh thực tế để đảm bảo số liệu hiển thị         |
|                     |                         |   chính xác.                                           |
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

#### 4.2.1. Đặc tả Use Case 1

<!-- Giữ U001 để tham chiếu từ sơ đồ, prototype và kiểm thử; các Use Case tiếp theo dùng U002, U003...
     2a là nhánh tại bước 2, không phải mã yêu cầu mới. Chỉ giữ các bước/nhánh cần dùng. -->

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U001                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | [Tên Use Case]                                                         |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | [Mục tiêu và mô tả ngắn gọn]                                           |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | [Tác nhân tham gia]                                                    |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | [Điều kiện trước khi bắt đầu]                                          |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | [Trạng thái sau khi thực hiện]                                         |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. [Hành động của tác nhân]                                            |
|                            |                                                                        |
|                            | 2. [Phản hồi của hệ thống]                                             |
|                            |                                                                        |
|                            | 3. [Bước tiếp theo đến khi đạt mục tiêu]                               |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 2a. [Điều kiện phát sinh tại bước 2]                                   |
|                            |                                                                        |
|                            | [Phản hồi và bước quay lại hoặc trạng thái kết thúc]                   |
|                            |                                                                        |
|                            | [Nếu không có, ghi Không áp dụng]                                      |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | [Yêu cầu ở mục 3.2.2 áp dụng cho Use Case này; nếu không có, ghi Không |
|                            | áp dụng]                                                               |
+----------------------------+------------------------------------------------------------------------+
:::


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
| Kịch bản chính             | 1. Người dùng truy cập màn hình đăng ký tài khoản.                     |
|                            |                                                                        |
|                            | 2. Hệ thống hiển thị biểu mẫu đăng ký.                                 |
|                            |                                                                        |
|                            | 3. Người dùng nhập các thông tin được yêu cầu.                         |
|                            |                                                                        |
|                            | 4. Người dùng nhấn nút đăng ký.                                        |
|                            |                                                                        |
|                            | 5. Hệ thống kiểm tra các trường bắt buộc và định dạng thông tin        |
|                            |    được cung cấp.                                                      |
|                            |                                                                        |
|                            | 6. Hệ thống kiểm tra thông tin định danh tài khoản đã tồn tại hay      |
|                            |    chưa.                                                               |
|                            |                                                                        |
|                            | 7. Nếu thông tin hợp lệ và chưa được sử dụng, hệ thống tiến hành       |
|                            |    tạo tài khoản mới.                                                  |
|                            |                                                                        |
|                            | 8. Hệ thống khởi tạo thông tin không gian lưu trữ gắn với tài khoản    |
|                            |    vừa tạo.                                                            |
|                            |                                                                        |
|                            | 9. Hệ thống thông báo đăng ký thành công.                              |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 5a. Người dùng bỏ trống thông tin bắt buộc:                            |
|                            |                                                                        |
|                            | 5a.1. Hệ thống phát hiện trường thông tin bắt buộc chưa được nhập.     |
|                            |                                                                        |
|                            | 5a.2. Hệ thống thông báo trường cần bổ sung và yêu cầu người dùng      |
|                            |       nhập lại.                                                        |
|                            |                                                                        |
|                            | 5b. Thông tin nhập không đúng định dạng:                               |
|                            |                                                                        |
|                            | 5b.1. Hệ thống phát hiện thông tin không đáp ứng quy tắc định dạng.    |
|                            |                                                                        |
|                            | 5b.2. Hệ thống hiển thị lỗi tương ứng và yêu cầu người dùng điều       |
|                            |       chỉnh.                                                           |
|                            |                                                                        |
|                            | 6a. Thông tin định danh đã tồn tại:                                    |
|                            |                                                                        |
|                            | 6a.1. Hệ thống thông báo thông tin đã được sử dụng.                    |
|                            |                                                                        |
|                            | 6a.2. Hệ thống không tạo tài khoản mới và yêu cầu người dùng sử dụng   |
|                            |       thông tin khác.                                                  |
|                            |                                                                        |
|                            | 7a. Quá trình tạo tài khoản thất bại:                                  |
|                            |                                                                        |
|                            | 7a.1. Hệ thống thông báo đăng ký không thành công.                     |
|                            |                                                                        |
|                            | 7a.2. Hệ thống không được ghi nhận tài khoản ở trạng thái tạo thành    |
|                            |       công khi dữ liệu chưa được lưu hoàn chỉnh.                       |
|                            |                                                                        |
|                            | 3a. Người dùng hủy đăng ký:                                            |
|                            |                                                                        |
|                            | 3a.1. Người dùng rời khỏi màn hình đăng ký.                            |
|                            |                                                                        |
|                            | 3a.2. Hệ thống không tạo tài khoản mới.                                |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.2. Đăng nhập

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U002                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Đăng nhập                                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng đã có tài khoản xác thực danh tính để truy cập     |
|                            | vào thư viện ảnh và các dữ liệu cá nhân của mình.                      |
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
| Kịch bản chính             | 1. Người dùng mở màn hình đăng nhập.                                   |
|                            |                                                                        |
|                            | 2. Hệ thống hiển thị biểu mẫu đăng nhập.                               |
|                            |                                                                        |
|                            | 3. Người dùng nhập thông tin đăng nhập.                                |
|                            |                                                                        |
|                            | 4. Người dùng nhấn nút đăng nhập.                                      |
|                            |                                                                        |
|                            | 5. Hệ thống kiểm tra tính đầy đủ và hợp lệ của dữ liệu đầu vào.        |
|                            |                                                                        |
|                            | 6. Hệ thống gửi thông tin đến Backend để xác thực.                     |
|                            |                                                                        |
|                            | 7. Backend đối chiếu thông tin đăng nhập với dữ liệu tài khoản.        |
|                            |                                                                        |
|                            | 8. Nếu thông tin chính xác, Backend xác thực người dùng và tạo phiên   |
|                            |    đăng nhập.                                                          |
|                            |                                                                        |
|                            | 9. Hệ thống chuyển người dùng đến giao diện chính của ứng dụng.        |
|                            |                                                                        |
|                            | 10. Các yêu cầu truy cập dữ liệu tiếp theo được gắn với tài khoản      |
|                            |     vừa đăng nhập.                                                     |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 5a. Người dùng chưa nhập đủ thông tin:                                 |
|                            |                                                                        |
|                            | 5a.1. Hệ thống phát hiện trường bắt buộc bị bỏ trống.                  |
|                            |                                                                        |
|                            | 5a.2. Hệ thống thông báo và yêu cầu người dùng bổ sung thông tin.      |
|                            |                                                                        |
|                            | 7a. Thông tin đăng nhập không chính xác:                               |
|                            |                                                                        |
|                            | 7a.1. Backend từ chối xác thực.                                        |
|                            |                                                                        |
|                            | 7a.2. Hệ thống thông báo đăng nhập không thành công.                   |
|                            |                                                                        |
|                            | 7a.3. Người dùng có thể nhập lại thông tin đăng nhập.                  |
|                            |                                                                        |
|                            | 7b. Tài khoản không hợp lệ hoặc không thể truy cập:                    |
|                            |                                                                        |
|                            | 7b.1. Hệ thống từ chối đăng nhập.                                      |
|                            |                                                                        |
|                            | 7b.2. Hệ thống thông báo trạng thái phù hợp mà không tiết lộ thông     |
|                            |       tin nhạy cảm.                                                    |
|                            |                                                                        |
|                            | 6a. Không thể kết nối đến Backend:                                     |
|                            |                                                                        |
|                            | 6a.1. Hệ thống thông báo không thể thực hiện xác thực do lỗi kết nối.  |
|                            |                                                                        |
|                            | 6a.2. Người dùng có thể thử đăng nhập lại khi kết nối được khôi phục.  |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.3. Đăng xuất

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U003                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Đăng xuất                                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng kết thúc phiên đăng nhập hiện tại nhằm ngăn        |
|                            | người khác tiếp tục truy cập dữ liệu cá nhân thông qua phiên đó.       |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đang có phiên đăng nhập hợp lệ.                           |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Phiên đăng nhập hiện tại được kết thúc hoặc vô hiệu hóa.             |
|                            |                                                                        |
|                            | - Người dùng được chuyển về màn hình đăng nhập.                        |
|                            |                                                                        |
|                            | - Dữ liệu ảnh và album đã lưu không bị ảnh hưởng.                      |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở khu vực tài khoản hoặc cài đặt.                       |
|                            |                                                                        |
|                            | 2. Hệ thống hiển thị tùy chọn đăng xuất.                               |
|                            |                                                                        |
|                            | 3. Người dùng chọn đăng xuất.                                          |
|                            |                                                                        |
|                            | 4. Hệ thống yêu cầu Backend kết thúc phiên đăng nhập hiện tại.         |
|                            |                                                                        |
|                            | 5. Backend vô hiệu hóa phiên hoặc thông tin xác thực tương ứng.        |
|                            |                                                                        |
|                            | 6. Ứng dụng xóa thông tin phiên đăng nhập được lưu ở phía thiết bị.    |
|                            |                                                                        |
|                            | 7. Hệ thống chuyển người dùng về màn hình đăng nhập.                   |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 4a. Không thể kết nối Backend để kết thúc phiên:                       |
|                            |                                                                        |
|                            | 4a.1. Hệ thống thông báo không thể hoàn tất thao tác đăng xuất do lỗi  |
|                            |       kết nối.                                                         |
|                            |                                                                        |
|                            | 4a.2. Ứng dụng không được tiếp tục cho phép truy cập dữ liệu cá nhân   |
|                            |       bằng một phiên đã biết là không còn hợp lệ.                      |
|                            |                                                                        |
|                            | 5a. Phiên đăng nhập đã hết hạn:                                        |
|                            |                                                                        |
|                            | 5a.1. Backend thông báo phiên không còn hiệu lực.                      |
|                            |                                                                        |
|                            | 5a.2. Ứng dụng xóa thông tin phiên cũ và chuyển người dùng về màn hình |
|                            |       đăng nhập.                                                       |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.4. Truy cập dữ liệu cá nhân

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U004                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Truy cập dữ liệu cá nhân                                               |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Đảm bảo người dùng chỉ có thể xem hoặc thao tác trên ảnh, album và     |
|                            | thông tin dung lượng thuộc tài khoản của mình. Đây là quy tắc được     |
|                            | áp dụng xuyên suốt các chức năng của hệ thống.                         |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập; Backend là thành phần thực hiện kiểm tra      |
|                            | quyền.                                                                 |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng gửi yêu cầu truy cập hoặc thay đổi dữ liệu.               |
|                            |                                                                        |
|                            | - Yêu cầu có thông tin xác thực phiên đăng nhập.                       |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Nếu hợp lệ, yêu cầu được phép tiếp tục xử lý trên dữ liệu thuộc      |
|                            |   tài khoản tương ứng.                                                 |
|                            |                                                                        |
|                            | - Nếu không hợp lệ, yêu cầu bị từ chối và dữ liệu không bị thay đổi.   |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng thực hiện một thao tác cần truy cập dữ liệu, ví dụ xem   |
|                            |    ảnh, xem album, đổi tên hoặc xóa ảnh.                               |
|                            |                                                                        |
|                            | 2. Ứng dụng gửi yêu cầu đến Backend kèm thông tin xác thực phiên.      |
|                            |                                                                        |
|                            | 3. Backend kiểm tra tính hợp lệ của phiên đăng nhập.                   |
|                            |                                                                        |
|                            | 4. Backend xác định tài khoản đang thực hiện yêu cầu từ thông tin      |
|                            |    xác thực.                                                           |
|                            |                                                                        |
|                            | 5. Backend kiểm tra dữ liệu được yêu cầu có thuộc tài khoản đó hay     |
|                            |    không.                                                              |
|                            |                                                                        |
|                            | 6. Nếu quyền truy cập hợp lệ, Backend tiếp tục thực hiện thao tác      |
|                            |    được yêu cầu.                                                       |
|                            |                                                                        |
|                            | 7. Backend trả kết quả về ứng dụng để hiển thị cho người dùng.         |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a. Phiên đăng nhập không hợp lệ hoặc đã hết hạn:                      |
|                            |                                                                        |
|                            | 3a.1. Backend từ chối yêu cầu.                                         |
|                            |                                                                        |
|                            | 3a.2. Hệ thống thông báo người dùng cần đăng nhập lại.                 |
|                            |                                                                        |
|                            | 5a. Dữ liệu thuộc tài khoản khác:                                      |
|                            |                                                                        |
|                            | 5a.1. Backend từ chối truy cập hoặc thay đổi dữ liệu.                  |
|                            |                                                                        |
|                            | 5a.2. Hệ thống không trả nội dung dữ liệu không thuộc quyền sở hữu     |
|                            |       của người dùng.                                                  |
|                            |                                                                        |
|                            | 5a.3. Hệ thống thông báo yêu cầu không được phép thực hiện.            |
|                            |                                                                        |
|                            | 5b. Dữ liệu không tồn tại:                                             |
|                            |                                                                        |
|                            | 5b.1. Backend thông báo không tìm thấy dữ liệu tương ứng.              |
|                            |                                                                        |
|                            | 5b.2. Hệ thống không thực hiện thao tác trên dữ liệu không tồn tại.    |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.5. Tải ảnh lên

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U005                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Tải ảnh lên                                                            |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng chọn ảnh từ thiết bị Android và tải lên không      |
|                            | gian lưu trữ cá nhân trên đám mây. Hệ thống kiểm tra dung lượng, lưu   |
|                            | tệp ảnh và thông báo riêng trạng thái lưu trữ với trạng thái xử lý     |
|                            | ảnh phục vụ tìm kiếm.                                                  |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Thiết bị có kết nối Internet.                                        |
|                            |                                                                        |
|                            | - Người dùng có quyền truy cập thư viện ảnh trên thiết bị.             |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Ảnh được lưu hoàn chỉnh trong kho lưu trữ và có thông tin tương      |
|                            |   ứng trong hệ thống.                                                  |
|                            |                                                                        |
|                            | - Dung lượng đã sử dụng được cập nhật sau khi lưu thành công.          |
|                            |                                                                        |
|                            | - Người dùng nhận được kết quả tải lên của từng ảnh.                   |
|                            |                                                                        |
|                            | - Trạng thái xử lý ảnh phục vụ tìm kiếm được thể hiện riêng nếu quá    |
|                            |   trình này chưa hoàn tất.                                             |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở chức năng tải ảnh lên.                                |
|                            |                                                                        |
|                            | 2. Hệ thống hiển thị giao diện chọn ảnh từ thiết bị.                   |
|                            |                                                                        |
|                            | 3. Người dùng chọn một hoặc nhiều ảnh cần tải lên.                     |
|                            |                                                                        |
|                            | 4. Người dùng xác nhận lựa chọn và bắt đầu tải lên.                    |
|                            |                                                                        |
|                            | 5. Ứng dụng gửi yêu cầu tải ảnh đến Backend.                           |
|                            |                                                                        |
|                            | 6. Backend kiểm tra phiên đăng nhập và quyền truy cập của người dùng.  |
|                            |                                                                        |
|                            | 7. Backend kiểm tra định dạng tệp và dung lượng cần thiết để lưu ảnh.  |
|                            |                                                                        |
|                            | 8. Nếu dung lượng còn đủ và tệp hợp lệ, hệ thống bắt đầu tải ảnh lên   |
|                            |    kho lưu trữ.                                                        |
|                            |                                                                        |
|                            | 9. Sau khi tệp được lưu hoàn chỉnh, hệ thống ghi nhận thông tin ảnh    |
|                            |    tương ứng trong cơ sở dữ liệu, bao gồm tài khoản sở hữu, tên ảnh,   |
|                            |    dung lượng và thông tin tham chiếu đến tệp.                         |
|                            |                                                                        |
|                            | 10. Hệ thống cập nhật dung lượng đã sử dụng của tài khoản.             |
|                            |                                                                        |
|                            | 11. Hệ thống đưa ảnh vào quá trình xử lý phục vụ tìm kiếm nếu có       |
|                            |     chức năng xử lý tương ứng.                                         |
|                            |                                                                        |
|                            | 12. Hệ thống trả kết quả tải lên và trạng thái xử lý của ảnh về        |
|                            |     ứng dụng.                                                          |
|                            |                                                                        |
|                            | 13. Ứng dụng hiển thị ảnh đã lưu thành công và trạng thái xử lý        |
|                            |     tương ứng.                                                         |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a. Người dùng không chọn ảnh:                                         |
|                            |                                                                        |
|                            | 3a.1. Người dùng đóng giao diện chọn ảnh hoặc không chọn tệp nào.      |
|                            |                                                                        |
|                            | 3a.2. Hệ thống không gửi yêu cầu tải lên và không thay đổi dữ liệu.    |
|                            |                                                                        |
|                            | 7a. Tệp không thuộc định dạng được hỗ trợ:                             |
|                            |                                                                        |
|                            | 7a.1. Hệ thống từ chối tệp không hợp lệ.                               |
|                            |                                                                        |
|                            | 7a.2. Hệ thống thông báo tệp không được hỗ trợ.                        |
|                            |                                                                        |
|                            | 7b. Dung lượng còn lại không đủ:                                       |
|                            |                                                                        |
|                            | 7b.1. Backend từ chối lưu ảnh do không đủ dung lượng.                  |
|                            |                                                                        |
|                            | 7b.2. Hệ thống thông báo dung lượng còn lại không đáp ứng yêu cầu.     |
|                            |                                                                        |
|                            | 7b.3. Ảnh không được ghi nhận là đã tải lên thành công.                |
|                            |                                                                        |
|                            | 8a. Quá trình tải tệp bị gián đoạn hoặc thất bại:                      |
|                            |                                                                        |
|                            | 8a.1. Hệ thống ghi nhận ảnh chưa được lưu hoàn chỉnh.                  |
|                            |                                                                        |
|                            | 8a.2. Hệ thống thông báo tải ảnh thất bại.                             |
|                            |                                                                        |
|                            | 8a.3. Hệ thống không cập nhật ảnh đó như một ảnh đã lưu thành công.    |
|                            |                                                                        |
|                            | 9a. Không thể ghi nhận thông tin ảnh sau khi tệp đã được tải lên:      |
|                            |                                                                        |
|                            | 9a.1. Hệ thống xử lý lỗi để tránh tạo dữ liệu ảnh không nhất quán      |
|                            |       giữa kho lưu trữ và cơ sở dữ liệu.                               |
|                            |                                                                        |
|                            | 9a.2. Hệ thống thông báo kết quả không thành công hoặc chưa hoàn tất;  |
|                            |       không hiển thị ảnh như một ảnh đã lưu hoàn chỉnh trong thư viện. |
|                            |                                                                        |
|                            | 11a. Ảnh đã lưu nhưng xử lý tìm kiếm chưa hoàn tất:                    |
|                            |                                                                        |
|                            | 11a.1. Hệ thống vẫn ghi nhận ảnh đã được lưu thành công.               |
|                            |                                                                        |
|                            | 11a.2. Hệ thống hiển thị trạng thái đang xử lý hoặc chưa sẵn sàng      |
|                            |        cho tìm kiếm.                                                   |
|                            |                                                                        |
|                            | 11a.3. Khi xử lý hoàn tất, hệ thống cập nhật trạng thái tương ứng.     |
|                            |                                                                        |
|                            | 12a. Một số ảnh trong lượt tải nhiều ảnh bị thất bại:                  |
|                            |                                                                        |
|                            | 12a.1. Hệ thống trả kết quả riêng cho từng ảnh.                        |
|                            |                                                                        |
|                            | 12a.2. Những ảnh đã lưu hoàn chỉnh được ghi nhận thành công; những     |
|                            |        ảnh thất bại không được ghi nhận là đã tải lên thành công.      |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.6. Xem thư viện ảnh

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U006                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xem thư viện ảnh                                                       |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng xem danh sách các ảnh đã lưu trong không gian      |
|                            | lưu trữ cá nhân trên đám mây để duyệt và lựa chọn ảnh cần xem chi      |
|                            | tiết hoặc thực hiện các chức năng quản lý tương ứng.                   |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Tài khoản có quyền truy cập thư viện ảnh.                            |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Danh sách ảnh thuộc tài khoản hiện tại được hiển thị trên ứng dụng.  |
|                            |                                                                        |
|                            | - Người dùng có thể lựa chọn một ảnh để xem chi tiết hoặc thực hiện    |
|                            |   các chức năng quản lý tương ứng.                                     |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng truy cập chức năng thư viện ảnh.                         |
|                            |                                                                        |
|                            | 2. Ứng dụng gửi yêu cầu lấy danh sách ảnh đến Backend.                 |
|                            |                                                                        |
|                            | 3. Backend kiểm tra phiên đăng nhập và quyền truy cập thư viện ảnh     |
|                            |    của người dùng.                                                     |
|                            |                                                                        |
|                            | 4. Backend truy vấn danh sách ảnh thuộc tài khoản hiện tại.            |
|                            |                                                                        |
|                            | 5. Backend trả danh sách ảnh về ứng dụng.                              |
|                            |                                                                        |
|                            | 6. Ứng dụng hiển thị danh sách ảnh, bao gồm hình ảnh xem trước và      |
|                            |    tên ảnh tương ứng.                                                  |
|                            |                                                                        |
|                            | 7. Người dùng duyệt danh sách và lựa chọn ảnh cần xem hoặc quản lý.    |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 4a. Thư viện chưa có ảnh:                                              |
|                            |                                                                        |
|                            | 4a.1. Backend truy vấn và nhận được danh sách ảnh rỗng.                |
|                            |                                                                        |
|                            | 4a.2. Backend trả về danh sách rỗng cho ứng dụng.                      |
|                            |                                                                        |
|                            | 4a.3. Ứng dụng hiển thị trạng thái thư viện trống và hướng dẫn người   |
|                            |       dùng tải ảnh lên.                                                |
|                            |                                                                        |
|                            | 4b. Không tìm thấy ảnh thuộc tài khoản:                                |
|                            |                                                                        |
|                            | 4b.1. Backend chỉ truy xuất dữ liệu ảnh thuộc tài khoản hiện tại.      |
|                            |                                                                        |
|                            | 4b.2. Hệ thống không hiển thị dữ liệu ảnh của tài khoản khác.          |
|                            |                                                                        |
|                            | 4b.3. Ứng dụng hiển thị danh sách rỗng.                                |
|                            |                                                                        |
|                            | 5a. Không thể tải danh sách ảnh:                                       |
|                            |                                                                        |
|                            | 5a.1. Hệ thống không thể kết nối đến Backend hoặc xảy ra lỗi truy      |
|                            |       xuất dữ liệu.                                                    |
|                            |                                                                        |
|                            | 5a.2. Hệ thống thông báo lỗi kết nối hoặc lỗi truy xuất dữ liệu.       |
|                            |                                                                        |
|                            | 5a.3. Người dùng có thể thực hiện tải lại danh sách ảnh.               |
|                            |                                                                        |
|                            | 6a. Không thể tải hình ảnh xem trước:                                  |
|                            |                                                                        |
|                            | 6a.1. Hệ thống vẫn hiển thị các thông tin ảnh có thể truy xuất được.   |
|                            |                                                                        |
|                            | 6a.2. Ứng dụng hiển thị trạng thái ảnh xem trước không khả dụng thay   |
|                            |       vì hiển thị ảnh sai hoặc ảnh không thuộc ảnh đó.                 |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.7. Xem thông tin ảnh

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U007                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xem thông tin ảnh                                                      |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng xem thông tin chi tiết của một ảnh đã lưu trong    |
|                            | thư viện cá nhân, bao gồm tên ảnh, dung lượng, thời điểm tải lên và    |
|                            | các metadata có sẵn như thời gian chụp hoặc địa điểm.                  |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Ảnh cần xem đã được lưu trong thư viện của người dùng.               |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Thông tin chi tiết của ảnh được hiển thị trên ứng dụng.              |
|                            |                                                                        |
|                            | - Người dùng có thể sử dụng thông tin này để nhận biết ảnh và thực     |
|                            |   hiện các thao tác quản lý khác.                                      |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở chức năng thư viện ảnh.                               |
|                            |                                                                        |
|                            | 2. Hệ thống hiển thị danh sách ảnh thuộc tài khoản hiện tại.           |
|                            |                                                                        |
|                            | 3. Người dùng lựa chọn một ảnh cần xem thông tin chi tiết.             |
|                            |                                                                        |
|                            | 4. Ứng dụng gửi yêu cầu lấy thông tin chi tiết của ảnh đến Backend.    |
|                            |                                                                        |
|                            | 5. Backend kiểm tra phiên đăng nhập và quyền sở hữu ảnh của người dùng.|
|                            |                                                                        |
|                            | 6. Backend truy xuất thông tin chi tiết của ảnh tương ứng.             |
|                            |                                                                        |
|                            | 7. Backend trả thông tin ảnh về ứng dụng.                              |
|                            |                                                                        |
|                            | 8. Ứng dụng hiển thị các thông tin chi tiết, bao gồm tên ảnh, dung     |
|                            |    lượng, thời điểm tải lên và các metadata có sẵn như thời gian       |
|                            |    chụp hoặc địa điểm.                                                 |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 5a. Ảnh không thuộc tài khoản hiện tại:                                |
|                            |                                                                        |
|                            | 5a.1. Backend từ chối yêu cầu truy cập ảnh.                            |
|                            |                                                                        |
|                            | 5a.2. Hệ thống thông báo người dùng không có quyền truy cập ảnh.       |
|                            |                                                                        |
|                            | 6a. Không tìm thấy ảnh:                                                |
|                            |                                                                        |
|                            | 6a.1. Backend trả về thông báo không tìm thấy dữ liệu ảnh.             |
|                            |                                                                        |
|                            | 6a.2. Ứng dụng thông báo ảnh không tồn tại hoặc không thể truy xuất.   |
|                            |                                                                        |
|                            | 8a. Ảnh không có metadata về thời gian chụp hoặc địa điểm:             |
|                            |                                                                        |
|                            | 8a.1. Hệ thống chỉ hiển thị những thông tin hiện có của ảnh.           |
|                            |                                                                        |
|                            | 8a.2. Những trường không có dữ liệu được thể hiện là chưa có thông tin.|
|                            |                                                                        |
|                            | 8a.3. Hệ thống không sử dụng thời điểm tải lên để thay thế thời gian   |
|                            |       chụp của ảnh.                                                    |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.8. Đổi tên ảnh

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U008                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Đổi tên ảnh                                                            |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng thay đổi tên một ảnh đã lưu trong thư viện cá      |
|                            | nhân để thuận tiện cho việc nhận biết và quản lý ảnh.                  |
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
| Kịch bản chính             | 1. Người dùng mở chức năng thư viện ảnh.                               |
|                            |                                                                        |
|                            | 2. Người dùng lựa chọn ảnh cần đổi tên.                                |
|                            |                                                                        |
|                            | 3. Người dùng chọn chức năng đổi tên ảnh.                              |
|                            |                                                                        |
|                            | 4. Hệ thống hiển thị tên hiện tại và trường nhập tên mới.              |
|                            |                                                                        |
|                            | 5. Người dùng nhập tên mới cho ảnh.                                    |
|                            |                                                                        |
|                            | 6. Người dùng xác nhận thay đổi tên ảnh.                               |
|                            |                                                                        |
|                            | 7. Hệ thống kiểm tra tính hợp lệ của tên mới.                          |
|                            |                                                                        |
|                            | 8. Backend kiểm tra quyền sở hữu ảnh của người dùng.                   |
|                            |                                                                        |
|                            | 9. Backend cập nhật tên ảnh trong cơ sở dữ liệu.                       |
|                            |                                                                        |
|                            | 10. Hệ thống thông báo đổi tên thành công và hiển thị tên ảnh mới.     |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 5a. Người dùng để trống tên mới:                                       |
|                            |                                                                        |
|                            | 5a.1. Hệ thống phát hiện trường tên ảnh chưa được nhập.                |
|                            |                                                                        |
|                            | 5a.2. Hệ thống thông báo tên ảnh không hợp lệ và yêu cầu người dùng    |
|                            |       nhập lại tên ảnh.                                                |
|                            |                                                                        |
|                            | 5b. Tên mới chứa dữ liệu không hợp lệ:                                 |
|                            |                                                                        |
|                            | 5b.1. Hệ thống kiểm tra và phát hiện tên mới không đáp ứng quy tắc     |
|                            |       đặt tên.                                                         |
|                            |                                                                        |
|                            | 5b.2. Hệ thống thông báo quy tắc đặt tên không được đáp ứng.           |
|                            |                                                                        |
|                            | 5b.3. Tên ảnh hiện tại được giữ nguyên.                                |
|                            |                                                                        |
|                            | 6a. Người dùng hủy thao tác:                                           |
|                            |                                                                        |
|                            | 6a.1. Hệ thống đóng giao diện đổi tên ảnh.                             |
|                            |                                                                        |
|                            | 6a.2. Tên ảnh không bị thay đổi.                                       |
|                            |                                                                        |
|                            | 8a. Ảnh không thuộc tài khoản hiện tại:                                |
|                            |                                                                        |
|                            | 8a.1. Backend từ chối yêu cầu đổi tên ảnh.                             |
|                            |                                                                        |
|                            | 8a.2. Hệ thống thông báo người dùng không có quyền đổi tên ảnh.        |
|                            |                                                                        |
|                            | 9a. Không thể cập nhật dữ liệu:                                        |
|                            |                                                                        |
|                            | 9a.1. Backend không thể cập nhật tên ảnh trong cơ sở dữ liệu.          |
|                            |                                                                        |
|                            | 9a.2. Hệ thống thông báo đổi tên thất bại.                             |
|                            |                                                                        |
|                            | 9a.3. Tên ảnh cũ được giữ nguyên và dữ liệu không bị thay đổi.         |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.9. Xóa ảnh

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U009                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xóa ảnh                                                                |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng xóa ảnh không còn cần thiết khỏi thư viện cá       |
|                            | nhân. Khi xóa ảnh thành công, hệ thống đồng thời loại bỏ các quan hệ   |
|                            | của ảnh đó với những album đang chứa ảnh và cập nhật dung lượng        |
|                            | sử dụng của tài khoản.                                                 |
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
| Kịch bản chính             | 1. Người dùng mở chức năng thư viện ảnh.                               |
|                            |                                                                        |
|                            | 2. Người dùng lựa chọn ảnh cần xóa.                                    |
|                            |                                                                        |
|                            | 3. Người dùng chọn chức năng xóa ảnh.                                  |
|                            |                                                                        |
|                            | 4. Hệ thống hiển thị thông tin ảnh và yêu cầu người dùng xác nhận      |
|                            |    thao tác xóa.                                                       |
|                            |                                                                        |
|                            | 5. Người dùng xác nhận thao tác xóa ảnh.                               |
|                            |                                                                        |
|                            | 6. Backend kiểm tra phiên đăng nhập và quyền sở hữu ảnh của người dùng.|
|                            |                                                                        |
|                            | 7. Backend xác định các album đang chứa ảnh được chọn.                 |
|                            |                                                                        |
|                            | 8. Hệ thống thực hiện xóa ảnh khỏi thư viện và loại bỏ các quan hệ     |
|                            |    album tương ứng.                                                    |
|                            |                                                                        |
|                            | 9. Hệ thống xóa tệp ảnh khỏi kho lưu trữ.                              |
|                            |                                                                        |
|                            | 10. Hệ thống cập nhật thông tin dung lượng đã sử dụng của tài khoản.   |
|                            |                                                                        |
|                            | 11. Hệ thống trả kết quả và thông báo xóa ảnh thành công.              |
|                            |                                                                        |
|                            | 12. Ứng dụng cập nhật danh sách thư viện và các album có liên quan.    |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 5a. Người dùng hủy thao tác:                                           |
|                            |                                                                        |
|                            | 5a.1. Hệ thống đóng hộp thoại xác nhận xóa.                            |
|                            |                                                                        |
|                            | 5a.2. Ảnh và các quan hệ album được giữ nguyên.                        |
|                            |                                                                        |
|                            | 6a. Ảnh không thuộc tài khoản hiện tại:                                |
|                            |                                                                        |
|                            | 6a.1. Backend từ chối yêu cầu xóa ảnh.                                 |
|                            |                                                                        |
|                            | 6a.2. Hệ thống thông báo người dùng không có quyền xóa ảnh.            |
|                            |                                                                        |
|                            | 6b. Ảnh không còn tồn tại:                                             |
|                            |                                                                        |
|                            | 6b.1. Backend thông báo không tìm thấy ảnh tương ứng.                  |
|                            |                                                                        |
|                            | 6b.2. Hệ thống cập nhật lại dữ liệu hiển thị nếu cần thiết.            |
|                            |                                                                        |
|                            | 9a. Xóa tệp ảnh thất bại:                                              |
|                            |                                                                        |
|                            | 9a.1. Hệ thống thông báo thao tác xóa chưa hoàn tất.                   |
|                            |                                                                        |
|                            | 9a.2. Hệ thống không ghi nhận việc xóa ảnh thành công hoặc giải phóng  |
|                            |       dung lượng khi tệp vẫn chưa được xóa theo quy định.              |
|                            |                                                                        |
|                            | 10a. Không thể cập nhật dung lượng:                                    |
|                            |                                                                        |
|                            | 10a.1. Hệ thống ghi nhận trạng thái cần xử lý để tránh sai lệch giữa   |
|                            |        dữ liệu ảnh và thông tin dung lượng.                            |
|                            |                                                                        |
|                            | 10a.2. Hệ thống không hiển thị số liệu dung lượng sai lệch như một     |
|                            |        kết quả đã hoàn tất.                                            |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.10. Tạo album

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U010                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Tạo album                                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng tạo album mới để phân loại và tổ chức ảnh theo     |
|                            | chủ đề, sự kiện hoặc mục đích sử dụng, giúp việc quản lý thư viện      |
|                            | ảnh cá nhân trở nên thuận tiện hơn.                                    |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Người dùng có quyền quản lý album cá nhân.                           |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Album mới được tạo và liên kết với tài khoản hiện tại.               |
|                            |                                                                        |
|                            | - Album mới xuất hiện trong danh sách album của người dùng.            |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở chức năng quản lý album.                              |
|                            |                                                                        |
|                            | 2. Người dùng chọn chức năng tạo album mới.                            |
|                            |                                                                        |
|                            | 3. Hệ thống hiển thị biểu mẫu nhập tên album.                          |
|                            |                                                                        |
|                            | 4. Người dùng nhập tên album cần tạo.                                  |
|                            |                                                                        |
|                            | 5. Người dùng xác nhận tạo album.                                      |
|                            |                                                                        |
|                            | 6. Hệ thống kiểm tra tính hợp lệ của tên album.                        |
|                            |                                                                        |
|                            | 7. Backend xác định tài khoản đang thực hiện yêu cầu.                  |
|                            |                                                                        |
|                            | 8. Backend tạo thông tin album và liên kết album với tài khoản hiện    |
|                            |    tại trong cơ sở dữ liệu.                                            |
|                            |                                                                        |
|                            | 9. Hệ thống thông báo tạo album thành công.                            |
|                            |                                                                        |
|                            | 10. Ứng dụng cập nhật và hiển thị danh sách album mới.                 |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 4a. Người dùng không nhập tên album:                                   |
|                            |                                                                        |
|                            | 4a.1. Hệ thống phát hiện trường tên album bị để trống.                 |
|                            |                                                                        |
|                            | 4a.2. Hệ thống thông báo tên album không được để trống và yêu cầu      |
|                            |       người dùng nhập lại.                                             |
|                            |                                                                        |
|                            | 4b. Tên album không hợp lệ:                                            |
|                            |                                                                        |
|                            | 4b.1. Hệ thống kiểm tra và phát hiện tên album không đáp ứng quy tắc   |
|                            |       đặt tên.                                                         |
|                            |                                                                        |
|                            | 4b.2. Hệ thống thông báo lỗi theo quy tắc đặt tên.                     |
|                            |                                                                        |
|                            | 4b.3. Album không được tạo.                                            |
|                            |                                                                        |
|                            | 5a. Người dùng hủy thao tác:                                           |
|                            |                                                                        |
|                            | 5a.1. Hệ thống đóng biểu mẫu tạo album.                                |
|                            |                                                                        |
|                            | 5a.2. Hệ thống không thực hiện yêu cầu tạo album.                      |
|                            |                                                                        |
|                            | 5a.3. Không có album mới được tạo trong tài khoản.                     |
|                            |                                                                        |
|                            | 8a. Tạo album thất bại:                                                |
|                            |                                                                        |
|                            | 8a.1. Backend không thể tạo hoặc lưu thông tin album trong cơ sở dữ    |
|                            |       liệu.                                                            |
|                            |                                                                        |
|                            | 8a.2. Hệ thống thông báo lỗi tạo album.                                |
|                            |                                                                        |
|                            | 8a.3. Album không được hiển thị như một album đã tạo thành công.       |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.11. Xem album

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U011                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xem album                                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng xem danh sách các album cá nhân đã tạo và xem      |
|                            | danh sách ảnh đang thuộc một album được lựa chọn.                      |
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
|                            | - Khi người dùng chọn một album, hệ thống hiển thị danh sách ảnh       |
|                            |   thuộc album đó.                                                      |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở chức năng quản lý album.                              |
|                            |                                                                        |
|                            | 2. Ứng dụng gửi yêu cầu lấy danh sách album đến Backend.               |
|                            |                                                                        |
|                            | 3. Backend kiểm tra phiên đăng nhập và quyền truy cập album của        |
|                            |    người dùng.                                                         |
|                            |                                                                        |
|                            | 4. Backend truy vấn danh sách album thuộc tài khoản hiện tại.          |
|                            |                                                                        |
|                            | 5. Backend trả danh sách album về ứng dụng và hệ thống hiển thị        |
|                            |    danh sách album cho người dùng.                                     |
|                            |                                                                        |
|                            | 6. Người dùng lựa chọn một album cần xem.                              |
|                            |                                                                        |
|                            | 7. Ứng dụng gửi yêu cầu lấy danh sách ảnh thuộc album được chọn        |
|                            |    đến Backend.                                                        |
|                            |                                                                        |
|                            | 8. Backend kiểm tra quyền sở hữu album và truy vấn các ảnh có quan     |
|                            |    hệ với album được chọn.                                             |
|                            |                                                                        |
|                            | 9. Backend trả danh sách ảnh thuộc album về ứng dụng.                  |
|                            |                                                                        |
|                            | 10. Ứng dụng hiển thị danh sách ảnh thuộc album được chọn.             |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 4a. Người dùng chưa tạo album nào:                                     |
|                            |                                                                        |
|                            | 4a.1. Backend truy vấn và nhận được danh sách album rỗng.              |
|                            |                                                                        |
|                            | 4a.2. Backend trả về danh sách rỗng cho ứng dụng.                      |
|                            |                                                                        |
|                            | 4a.3. Ứng dụng thông báo người dùng chưa có album và có thể hướng      |
|                            |       dẫn tạo album mới.                                               |
|                            |                                                                        |
|                            | 8a. Album không thuộc tài khoản hiện tại:                              |
|                            |                                                                        |
|                            | 8a.1. Backend từ chối yêu cầu truy cập album.                          |
|                            |                                                                        |
|                            | 8a.2. Hệ thống không trả về hoặc hiển thị danh sách ảnh của album      |
|                            |       không thuộc quyền sở hữu của người dùng.                         |
|                            |                                                                        |
|                            | 8b. Album chưa có ảnh:                                                 |
|                            |                                                                        |
|                            | 8b.1. Backend truy vấn và nhận được danh sách ảnh rỗng.                |
|                            |                                                                        |
|                            | 8b.2. Backend trả về danh sách ảnh rỗng cho ứng dụng.                  |
|                            |                                                                        |
|                            | 8b.3. Ứng dụng hiển thị album ở trạng thái chưa có ảnh.                |
|                            |                                                                        |
|                            | 8c. Album không tồn tại:                                               |
|                            |                                                                        |
|                            | 8c.1. Backend thông báo không tìm thấy album tương ứng.                |
|                            |                                                                        |
|                            | 8c.2. Ứng dụng thông báo album không còn tồn tại hoặc không thể        |
|                            |       truy xuất.                                                       |
|                            |                                                                        |
|                            | 8c.3. Ứng dụng quay lại danh sách album hoặc cập nhật dữ liệu hiển thị.|
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.12. Đổi tên album

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U012                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Đổi tên album                                                          |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng thay đổi tên một album đã tạo để dễ dàng nhận      |
|                            | biết, phân biệt và quản lý các nhóm ảnh theo từng chủ đề hoặc mục      |
|                            | đích sử dụng.                                                          |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Album cần đổi tên tồn tại và thuộc tài khoản hiện tại.               |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Tên album được cập nhật thành công trong hệ thống.                   |
|                            |                                                                        |
|                            | - Các ảnh đang thuộc album được giữ nguyên, không bị thay đổi.         |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở chức năng quản lý album.                              |
|                            |                                                                        |
|                            | 2. Người dùng lựa chọn album cần đổi tên.                              |
|                            |                                                                        |
|                            | 3. Người dùng chọn chức năng đổi tên album.                            |
|                            |                                                                        |
|                            | 4. Hệ thống hiển thị biểu mẫu đổi tên cùng tên hiện tại của album.     |
|                            |                                                                        |
|                            | 5. Người dùng nhập tên mới cho album.                                  |
|                            |                                                                        |
|                            | 6. Người dùng xác nhận thay đổi tên album.                             |
|                            |                                                                        |
|                            | 7. Hệ thống kiểm tra tính hợp lệ của tên mới.                          |
|                            |                                                                        |
|                            | 8. Backend kiểm tra quyền sở hữu album của người dùng.                 |
|                            |                                                                        |
|                            | 9. Backend cập nhật tên album trong cơ sở dữ liệu.                     |
|                            |                                                                        |
|                            | 10. Hệ thống thông báo đổi tên thành công và cập nhật tên mới trên     |
|                            |     giao diện.                                                         |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 5a. Tên mới bị bỏ trống hoặc không hợp lệ:                             |
|                            |                                                                        |
|                            | 5a.1. Hệ thống phát hiện tên album không đáp ứng yêu cầu hợp lệ.       |
|                            |                                                                        |
|                            | 5a.2. Hệ thống thông báo lỗi và yêu cầu người dùng nhập lại tên mới.   |
|                            |                                                                        |
|                            | 5a.3. Tên album cũ được giữ nguyên.                                    |
|                            |                                                                        |
|                            | 6a. Người dùng hủy thao tác:                                           |
|                            |                                                                        |
|                            | 6a.1. Hệ thống đóng biểu mẫu đổi tên album.                            |
|                            |                                                                        |
|                            | 6a.2. Album không bị thay đổi.                                         |
|                            |                                                                        |
|                            | 8a. Album không thuộc tài khoản hiện tại:                              |
|                            |                                                                        |
|                            | 8a.1. Backend từ chối yêu cầu đổi tên album.                           |
|                            |                                                                        |
|                            | 8a.2. Hệ thống thông báo người dùng không có quyền chỉnh sửa album.    |
|                            |                                                                        |
|                            | 9a. Cập nhật thất bại:                                                 |
|                            |                                                                        |
|                            | 9a.1. Backend không thể cập nhật tên album trong cơ sở dữ liệu.        |
|                            |                                                                        |
|                            | 9a.2. Hệ thống thông báo đổi tên album không thành công.               |
|                            |                                                                        |
|                            | 9a.3. Tên album cũ vẫn được giữ nguyên và dữ liệu không bị thay đổi.   |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.13. Xóa album

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U013                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xóa album                                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng xóa album không còn sử dụng khỏi thư viện cá       |
|                            | nhân. Việc xóa chỉ loại bỏ thông tin album và các quan hệ giữa album   |
|                            | với ảnh, không xóa các tệp ảnh gốc trong thư viện.                     |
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
| Kịch bản chính             | 1. Người dùng mở chức năng quản lý album.                              |
|                            |                                                                        |
|                            | 2. Người dùng lựa chọn album cần xóa.                                  |
|                            |                                                                        |
|                            | 3. Người dùng chọn chức năng xóa album.                                |
|                            |                                                                        |
|                            | 4. Hệ thống hiển thị tên album và yêu cầu người dùng xác nhận thao     |
|                            |    tác xóa.                                                            |
|                            |                                                                        |
|                            | 5. Người dùng xác nhận xóa album.                                      |
|                            |                                                                        |
|                            | 6. Backend kiểm tra phiên đăng nhập và quyền sở hữu album của người    |
|                            |    dùng.                                                               |
|                            |                                                                        |
|                            | 7. Backend xóa các quan hệ giữa album và những ảnh đang thuộc album.   |
|                            |                                                                        |
|                            | 8. Backend xóa thông tin album khỏi cơ sở dữ liệu.                     |
|                            |                                                                        |
|                            | 9. Hệ thống thông báo xóa album thành công.                            |
|                            |                                                                        |
|                            | 10. Ứng dụng cập nhật và hiển thị danh sách album mới.                 |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 5a. Người dùng hủy thao tác:                                           |
|                            |                                                                        |
|                            | 5a.1. Hệ thống đóng hộp thoại xác nhận xóa album.                      |
|                            |                                                                        |
|                            | 5a.2. Album và các quan hệ giữa album với ảnh được giữ nguyên.         |
|                            |                                                                        |
|                            | 6a. Album không thuộc tài khoản hiện tại:                              |
|                            |                                                                        |
|                            | 6a.1. Backend từ chối yêu cầu xóa album.                               |
|                            |                                                                        |
|                            | 6a.2. Hệ thống thông báo người dùng không có quyền xóa album.          |
|                            |                                                                        |
|                            | 6b. Album không tồn tại:                                               |
|                            |                                                                        |
|                            | 6b.1. Backend thông báo không tìm thấy album tương ứng.                |
|                            |                                                                        |
|                            | 6b.2. Hệ thống thông báo album không còn tồn tại hoặc không thể        |
|                            |       truy xuất.                                                       |
|                            |                                                                        |
|                            | 7a. Không thể xóa các quan hệ ảnh-album:                               |
|                            |                                                                        |
|                            | 7a.1. Backend không thể loại bỏ các quan hệ giữa album và ảnh.         |
|                            |                                                                        |
|                            | 7a.2. Hệ thống thông báo thao tác xóa album chưa hoàn tất.             |
|                            |                                                                        |
|                            | 7a.3. Hệ thống đảm bảo album không bị xóa khi các quan hệ dữ liệu      |
|                            |       chưa được xử lý nhất quán.                                       |
|                            |                                                                        |
|                            | 8a. Xóa album thất bại:                                                |
|                            |                                                                        |
|                            | 8a.1. Backend không thể xóa thông tin album khỏi cơ sở dữ liệu.        |
|                            |                                                                        |
|                            | 8a.2. Hệ thống thông báo lỗi xóa album.                                |
|                            |                                                                        |
|                            | 8a.3. Album không được hiển thị như đã xóa thành công và dữ liệu       |
|                            |       được giữ nguyên theo trạng thái thực tế của hệ thống.            |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.14. Thêm ảnh vào album

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U014                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Thêm ảnh vào album                                                     |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng lựa chọn các ảnh đã có trong thư viện cá nhân và   |
|                            | thêm chúng vào một album để tổ chức, phân loại ảnh theo chủ đề,        |
|                            | sự kiện hoặc mục đích sử dụng.                                         |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Album cần thêm ảnh tồn tại và thuộc tài khoản hiện tại.              |
|                            |                                                                        |
|                            | - Các ảnh cần thêm đã được lưu thành công trong thư viện của tài       |
|                            |   khoản.                                                               |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Các ảnh được chọn được liên kết với album tương ứng.                 |
|                            |                                                                        |
|                            | - Danh sách ảnh trong album được cập nhật sau khi thêm thành công.     |
|                            |                                                                        |
|                            | - Không tạo bản sao mới của các tệp ảnh gốc trong kho lưu trữ.         |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở chức năng quản lý album.                              |
|                            |                                                                        |
|                            | 2. Người dùng lựa chọn album cần thêm ảnh.                             |
|                            |                                                                        |
|                            | 3. Người dùng chọn chức năng thêm ảnh vào album.                       |
|                            |                                                                        |
|                            | 4. Hệ thống hiển thị danh sách ảnh hiện có trong thư viện cá nhân.     |
|                            |                                                                        |
|                            | 5. Người dùng lựa chọn một hoặc nhiều ảnh cần thêm vào album.          |
|                            |                                                                        |
|                            | 6. Người dùng xác nhận lựa chọn ảnh.                                   |
|                            |                                                                        |
|                            | 7. Backend kiểm tra quyền sở hữu album và các ảnh được chọn.           |
|                            |                                                                        |
|                            | 8. Backend kiểm tra các ảnh đã được lưu trong thư viện và xác định     |
|                            |    những ảnh chưa có quan hệ với album được chọn.                      |
|                            |                                                                        |
|                            | 9. Backend tạo các quan hệ giữa album và những ảnh hợp lệ tương ứng    |
|                            |    trong cơ sở dữ liệu.                                                |
|                            |                                                                        |
|                            | 10. Hệ thống trả kết quả thêm ảnh về ứng dụng.                         |
|                            |                                                                        |
|                            | 11. Ứng dụng thông báo kết quả và cập nhật danh sách ảnh trong album.  |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 5a. Người dùng không chọn ảnh nào:                                     |
|                            |                                                                        |
|                            | 5a.1. Người dùng xác nhận khi chưa lựa chọn ảnh hoặc đóng giao diện    |
|                            |       chọn ảnh.                                                        |
|                            |                                                                        |
|                            | 5a.2. Hệ thống không gửi yêu cầu thêm ảnh và không thực hiện thay đổi  |
|                            |       dữ liệu album.                                                   |
|                            |                                                                        |
|                            | 7a. Album hoặc ảnh không thuộc tài khoản hiện tại:                     |
|                            |                                                                        |
|                            | 7a.1. Backend kiểm tra và phát hiện album hoặc ảnh không thuộc quyền   |
|                            |       sở hữu của người dùng.                                           |
|                            |                                                                        |
|                            | 7a.2. Backend từ chối thao tác đối với dữ liệu không hợp lệ.           |
|                            |                                                                        |
|                            | 7a.3. Hệ thống thông báo không thể thêm ảnh được chọn vào album.       |
|                            |                                                                        |
|                            | 8a. Ảnh đã tồn tại trong album:                                        |
|                            |                                                                        |
|                            | 8a.1. Backend phát hiện ảnh đã có quan hệ với album được chọn.         |
|                            |                                                                        |
|                            | 8a.2. Hệ thống không tạo thêm quan hệ trùng lặp giữa ảnh và album.     |
|                            |                                                                        |
|                            | 8a.3. Hệ thống thông báo ảnh đã có trong album hoặc bỏ qua ảnh đó      |
|                            |       trong kết quả thêm ảnh.                                          |
|                            |                                                                        |
|                            | 8b. Ảnh không còn tồn tại trong thư viện:                              |
|                            |                                                                        |
|                            | 8b.1. Backend phát hiện ảnh không còn tồn tại hoặc không thể truy xuất.|
|                            |                                                                        |
|                            | 8b.2. Backend không tạo quan hệ album với ảnh không hợp lệ.            |
|                            |                                                                        |
|                            | 8b.3. Hệ thống thông báo ảnh không còn khả dụng.                       |
|                            |                                                                        |
|                            | 9a. Tạo quan hệ ảnh-album thất bại:                                    |
|                            |                                                                        |
|                            | 9a.1. Backend không thể tạo hoặc lưu các quan hệ ảnh-album trong       |
|                            |       cơ sở dữ liệu.                                                   |
|                            |                                                                        |
|                            | 9a.2. Hệ thống thông báo thao tác thêm ảnh không thành công.           |
|                            |                                                                        |
|                            | 9a.3. Danh sách album không hiển thị những ảnh chưa được liên kết      |
|                            |       thành công.                                                      |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.15. Gỡ ảnh khỏi album

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U015                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Gỡ ảnh khỏi album                                                      |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng loại bỏ một ảnh khỏi album khi ảnh đó không còn    |
|                            | phù hợp với nội dung album. Thao tác chỉ xóa quan hệ giữa ảnh và       |
|                            | album, không xóa tệp ảnh gốc khỏi thư viện cá nhân.                    |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Album cần thao tác tồn tại và thuộc tài khoản hiện tại.              |
|                            |                                                                        |
|                            | - Ảnh cần gỡ đang thuộc album được chọn.                               |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Quan hệ giữa ảnh và album được loại bỏ thành công.                   |
|                            |                                                                        |
|                            | - Ảnh không còn xuất hiện trong album đã chọn.                         |
|                            |                                                                        |
|                            | - Ảnh gốc vẫn được giữ nguyên trong thư viện cá nhân.                  |
|                            |                                                                        |
|                            | - Dung lượng lưu trữ của tài khoản không thay đổi.                     |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở chức năng quản lý album.                              |
|                            |                                                                        |
|                            | 2. Người dùng lựa chọn album cần chỉnh sửa.                            |
|                            |                                                                        |
|                            | 3. Hệ thống hiển thị danh sách các ảnh thuộc album được chọn.          |
|                            |                                                                        |
|                            | 4. Người dùng lựa chọn ảnh cần gỡ khỏi album.                          |
|                            |                                                                        |
|                            | 5. Người dùng chọn chức năng gỡ ảnh khỏi album.                        |
|                            |                                                                        |
|                            | 6. Hệ thống hiển thị thông tin ảnh và yêu cầu người dùng xác nhận      |
|                            |    thao tác gỡ ảnh.                                                    |
|                            |                                                                        |
|                            | 7. Người dùng xác nhận gỡ ảnh khỏi album.                              |
|                            |                                                                        |
|                            | 8. Backend kiểm tra quyền sở hữu album và ảnh của người dùng.          |
|                            |                                                                        |
|                            | 9. Backend kiểm tra sự tồn tại của quan hệ giữa ảnh và album được      |
|                            |    chọn.                                                               |
|                            |                                                                        |
|                            | 10. Backend xóa quan hệ ảnh-album tương ứng trong cơ sở dữ liệu.       |
|                            |                                                                        |
|                            | 11. Hệ thống thông báo gỡ ảnh khỏi album thành công.                   |
|                            |                                                                        |
|                            | 12. Ứng dụng cập nhật và hiển thị lại danh sách ảnh trong album.       |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 7a. Người dùng hủy thao tác:                                           |
|                            |                                                                        |
|                            | 7a.1. Hệ thống đóng hộp thoại xác nhận gỡ ảnh.                         |
|                            |                                                                        |
|                            | 7a.2. Quan hệ giữa ảnh và album được giữ nguyên.                       |
|                            |                                                                        |
|                            | 7a.3. Danh sách ảnh trong album không bị thay đổi.                     |
|                            |                                                                        |
|                            | 8a. Ảnh hoặc album không thuộc tài khoản hiện tại:                     |
|                            |                                                                        |
|                            | 8a.1. Backend phát hiện ảnh hoặc album không thuộc quyền sở hữu        |
|                            |       của người dùng.                                                  |
|                            |                                                                        |
|                            | 8a.2. Backend từ chối yêu cầu gỡ ảnh khỏi album.                       |
|                            |                                                                        |
|                            | 8a.3. Hệ thống thông báo người dùng không có quyền thực hiện thao tác. |
|                            |                                                                        |
|                            | 9a. Ảnh không thuộc album được chọn:                                   |
|                            |                                                                        |
|                            | 9a.1. Backend không tìm thấy quan hệ giữa ảnh và album tương ứng.      |
|                            |                                                                        |
|                            | 9a.2. Hệ thống thông báo ảnh không tồn tại trong album được chọn.      |
|                            |                                                                        |
|                            | 9a.3. Hệ thống không thực hiện thay đổi dữ liệu.                       |
|                            |                                                                        |
|                            | 10a. Xóa quan hệ ảnh-album thất bại:                                   |
|                            |                                                                        |
|                            | 10a.1. Backend không thể xóa quan hệ ảnh-album trong cơ sở dữ liệu.    |
|                            |                                                                        |
|                            | 10a.2. Hệ thống thông báo thao tác gỡ ảnh không thành công.            |
|                            |                                                                        |
|                            | 10a.3. Ảnh vẫn được hiển thị trong album nếu quan hệ chưa được xóa     |
|                            |        thành công.                                                     |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.16. Xem dung lượng lưu trữ

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U016                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xem dung lượng lưu trữ                                                 |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Cho phép người dùng theo dõi dung lượng lưu trữ đã sử dụng và giới     |
|                            | hạn lưu trữ của gói hiện tại để chủ động quản lý thư viện ảnh,         |
|                            | cân đối dung lượng và kiểm soát việc tải thêm ảnh lên hệ thống.        |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có phiên hợp lệ.                          |
|                            |                                                                        |
|                            | - Tài khoản đã được thiết lập thông tin giới hạn lưu trữ.              |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Dung lượng đã sử dụng và giới hạn lưu trữ của tài khoản được         |
|                            |   hiển thị trên ứng dụng.                                              |
|                            |                                                                        |
|                            | - Dung lượng còn lại được xác định và hiển thị cho người dùng.         |
|                            |                                                                        |
|                            | - Người dùng biết được khả năng lưu trữ còn lại để cân nhắc việc       |
|                            |   tải thêm ảnh hoặc xóa những ảnh không còn cần thiết.                 |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng truy cập khu vực thông tin dung lượng lưu trữ.           |
|                            |                                                                        |
|                            | 2. Ứng dụng gửi yêu cầu lấy thông tin dung lượng đến Backend.          |
|                            |                                                                        |
|                            | 3. Backend kiểm tra phiên đăng nhập và quyền truy cập thông tin        |
|                            |    lưu trữ của người dùng.                                             |
|                            |                                                                        |
|                            | 4. Backend truy xuất thông tin dung lượng đã sử dụng và giới hạn       |
|                            |    lưu trữ của tài khoản hiện tại.                                     |
|                            |                                                                        |
|                            | 5. Backend xác định dung lượng còn lại dựa trên giới hạn lưu trữ       |
|                            |    và dung lượng đã sử dụng của tài khoản.                             |
|                            |                                                                        |
|                            | 6. Backend trả thông tin dung lượng về ứng dụng.                       |
|                            |                                                                        |
|                            | 7. Ứng dụng hiển thị dung lượng đã sử dụng, giới hạn lưu trữ và        |
|                            |    dung lượng còn lại cho người dùng.                                  |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 4a. Không tìm thấy thông tin giới hạn lưu trữ:                         |
|                            |                                                                        |
|                            | 4a.1. Backend không tìm thấy thông tin giới hạn lưu trữ của tài khoản. |
|                            |                                                                        |
|                            | 4a.2. Hệ thống thông báo chưa thể lấy thông tin dung lượng lưu trữ.    |
|                            |                                                                        |
|                            | 4a.3. Hệ thống không tự ý hiển thị một giới hạn lưu trữ chưa được      |
|                            |       xác định.                                                        |
|                            |                                                                        |
|                            | 4b. Không thể truy xuất dung lượng đã sử dụng:                         |
|                            |                                                                        |
|                            | 4b.1. Backend không thể truy xuất thông tin dung lượng đã sử dụng      |
|                            |       của tài khoản.                                                   |
|                            |                                                                        |
|                            | 4b.2. Hệ thống thông báo lỗi khi lấy dữ liệu dung lượng lưu trữ.       |
|                            |                                                                        |
|                            | 4b.3. Người dùng có thể thực hiện tải lại thông tin dung lượng.        |
|                            |                                                                        |
|                            | 5a. Dung lượng đã sử dụng đạt giới hạn lưu trữ:                        |
|                            |                                                                        |
|                            | 5a.1. Backend xác định dung lượng đã sử dụng bằng hoặc vượt giới hạn   |
|                            |       lưu trữ của tài khoản.                                           |
|                            |                                                                        |
|                            | 5a.2. Hệ thống xác định và hiển thị dung lượng còn lại bằng không      |
|                            |       khi dung lượng đã sử dụng đạt giới hạn.                          |
|                            |                                                                        |
|                            | 5a.3. Hệ thống thông báo người dùng cần giải phóng dung lượng trước    |
|                            |       khi có thể tải thêm ảnh lên thư viện.                            |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ thống nhất.                                                        |
+----------------------------+------------------------------------------------------------------------+
:::

## 5. Bản mẫu (Prototype)

*Nhóm sinh viên trình bày hình vẽ prototype, wireframe của phần mềm ở mục này, có thể sử dụng các công cụ Pencil, Axure RP, Balsamiq Mockups, ... để thực hiện.*

[Hình prototype, wireframe]


<!-- Khi bổ sung nhiều hình, nhóm theo chức năng và ghi tên hoặc Use Case liên quan.
     Chưa cần mã màn hình riêng. -->
