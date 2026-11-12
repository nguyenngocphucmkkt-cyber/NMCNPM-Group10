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
| Truy vấn hình ảnh   | 1\. Tiếp nhận và xử lý  | Hệ thống chuẩn bị dữ liệu tìm kiếm sau khi chức năng   |
|                     | hình ảnh                | tải lên đã lưu ảnh thành công.                         |
|                     |                         |                                                        |
|                     |                         | - Tiếp nhận mã ảnh và vị trí tệp đã lưu trên Supabase  |
|                     |                         |   Storage. Tự động xử lý nền, người dùng vẫn xem được  |
|                     |                         |   ảnh và trạng thái xử lý.                             |
|                     |                         |                                                        |
|                     |                         | - Đọc định dạng, dung lượng, độ phân giải và EXIF bằng |
|                     |                         |   Pillow. Ghi thời gian chụp, múi giờ và GPS nếu có.   |
|                     |                         |   Thời gian tải lên do máy chủ ghi riêng.              |
|                     |                         |                                                        |
|                     |                         | - Metadata thiếu hoặc không hợp lệ được ghi nhận rõ.   |
|                     |                         |   Không thay ngày chụp bằng ngày tải lên, không suy    |
|                     |                         |   GPS từ cảnh vật hoặc dùng tọa độ mặc định.           |
|                     |                         |                                                        |
|                     |                         | - Dùng bộ mã hóa ảnh clip-ViT-B-32, tương thích với    |
|                     |                         |   Multilingual CLIP, tạo vector ảnh 512 chiều. Lưu     |
|                     |                         |   theo mã ảnh, tên và phiên bản mô hình, liên kết với  |
|                     |                         |   tài khoản sở hữu.                                    |
|                     |                         |                                                        |
|                     |                         | - Dùng PaddleOCR nhận dạng chữ tiếng Việt và tiếng     |
|                     |                         |   Anh. Lưu văn bản gốc và bản chuẩn hóa để tìm kiếm.   |
|                     |                         |   Không có chữ là kết quả rỗng, không phải lỗi.        |
|                     |                         |                                                        |
|                     |                         | - PostgreSQL lưu metadata, OCR và trạng thái. Tiện ích |
|                     |                         |   pgvector lưu embedding với cột vector(512). Ghi      |
|                     |                         |   riêng trạng thái metadata, embedding và OCR: chờ,    |
|                     |                         |   đang xử lý, thành công hoặc thất bại.                |
|                     |                         |                                                        |
|                     |                         | - Ghi việc cần xử lý vào hàng đợi trong PostgreSQL.    |
|                     |                         |   Trong phương án demo, worker Python xử lý nền trên   |
|                     |                         |   máy tính của một thành viên nhóm. Khi lỗi, chỉ thử   |
|                     |                         |   lại phần thất bại, giữ kết quả hợp lệ và không ghi   |
|                     |                         |   lặp.                                                 |
|                     |                         |                                                        |
|                     |                         | - Khi nhận sự kiện ảnh đã bị xóa từ chức năng quản lý  |
|                     |                         |   thư viện, loại dữ liệu tìm kiếm liên quan và bỏ kết  |
|                     |                         |   quả xử lý đến muộn. Việc xóa tệp gốc thuộc chức năng |
|                     |                         |   quản lý thư viện.                                    |
|                     |                         |                                                        |
|                     |                         | - Đổi tên ảnh hoặc thay đổi album không chạy lại OCR,  |
|                     |                         |   embedding.                                           |
|                     +-------------------------+--------------------------------------------------------+
|                     | 2\. Tìm kiếm hình ảnh   | Người dùng tìm ảnh bằng nội dung, văn bản trong ảnh,   |
|                     |                         | thời gian, địa điểm hoặc kết hợp các điều kiện.        |
|                     |                         |                                                        |
|                     |                         | - Yêu cầu đăng nhập. Backend xác thực tài khoản và chỉ |
|                     |                         |   truy vấn dữ liệu của chủ sở hữu trong Supabase       |
|                     |                         |   PostgreSQL.                                          |
|                     |                         |                                                        |
|                     |                         | - Dùng clip-ViT-B-32-multilingual-v1 của Multilingual  |
|                     |                         |   CLIP tạo embedding truy vấn. Dùng pgvector so sánh   |
|                     |                         |   cosine với embedding ảnh clip-ViT-B-32 đã lưu.       |
|                     |                         |                                                        |
|                     |                         | - Với tìm kiếm theo chữ, đối chiếu văn bản OCR đã      |
|                     |                         |   chuẩn hóa trong PostgreSQL, hỗ trợ gõ không dấu và   |
|                     |                         |   sai khác nhỏ theo ngưỡng kiểm thử. Không chạy lại    |
|                     |                         |   OCR cho mỗi lượt tìm.                                |
|                     |                         |                                                        |
|                     |                         | - Cho phép lọc theo thời gian chụp hoặc tải lên, từ    |
|                     |                         |   đầu ngày bắt đầu đến hết ngày kết thúc theo múi giờ  |
|                     |                         |   Việt Nam.                                            |
|                     |                         |                                                        |
|                     |                         | - Cho chọn tỉnh/thành trong danh mục được hỗ trợ.      |
|                     |                         |   PostGIS đối chiếu GPS với ranh giới đã kiểm tra.     |
|                     |                         |   Thiếu GPS hoặc chưa xác định được vùng thì không đáp |
|                     |                         |   ứng bộ lọc địa điểm. Khung cảnh được tìm theo nội    |
|                     |                         |   dung ảnh.                                            |
|                     |                         |                                                        |
|                     |                         | - Áp dụng đồng thời tất cả bộ lọc đã chọn. Không tự bỏ |
|                     |                         |   điều kiện. Ảnh thiếu metadata không đáp ứng bộ lọc   |
|                     |                         |   cần dữ liệu đó.                                      |
|                     |                         |                                                        |
|                     |                         | - Yêu cầu ít nhất một mô tả, từ khóa hoặc bộ lọc.      |
|                     |                         |   Thông báo lỗi nếu ngày bắt đầu sau ngày kết thúc.    |
|                     |                         |                                                        |
|                     |                         | - Chỉ truy vấn phần dữ liệu đã xử lý thành công cho    |
|                     |                         |   hình thức tìm kiếm tương ứng.                        |
|                     |                         |                                                        |
|                     |                         | - Cho phép sửa mô tả, từ khóa, thêm, đổi hoặc bỏ bộ    |
|                     |                         |   lọc rồi tìm lại. Giữ các điều kiện không thay đổi.   |
|                     +-------------------------+--------------------------------------------------------+
|                     | 3\. Tổng hợp kết quả    | Hệ thống tổng hợp, sắp xếp và hiển thị kết quả theo    |
|                     | tìm kiếm                | điều kiện tìm kiếm đang áp dụng.                       |
|                     |                         |                                                        |
|                     |                         | - Tổng hợp kết quả từ các nguồn được sử dụng trong     |
|                     |                         |   truy vấn. Nếu cùng một ảnh xuất hiện ở nhiều nguồn,  |
|                     |                         |   chỉ hiển thị ảnh đó một lần.                         |
|                     |                         |                                                        |
|                     |                         | - Với tìm theo nội dung, chỉ giữ ảnh đạt ngưỡng phù    |
|                     |                         |   hợp được xác định qua kiểm thử.                      |
|                     |                         |                                                        |
|                     |                         | - Khi tìm theo nội dung hoặc chữ, xếp ảnh theo mức độ  |
|                     |                         |   phù hợp.                                             |
|                     |                         |                                                        |
|                     |                         | - Khi chỉ dùng bộ lọc, xếp ảnh mới đến cũ theo loại    |
|                     |                         |   thời gian đã chọn. Nếu chỉ lọc địa điểm, xếp theo    |
|                     |                         |   thời gian tải lên.                                   |
|                     |                         |                                                        |
|                     |                         | - Backend cấp URL có thời hạn từ Supabase Storage cho  |
|                     |                         |   ảnh được phép xem. Hiển thị lưới ảnh thu nhỏ, tên và |
|                     |                         |   điều kiện đang áp dụng. Cho phép mở ảnh để xem chi   |
|                     |                         |   tiết.                                                |
|                     |                         |                                                        |
|                     |                         | - Không hiển thị ảnh đã bị xóa hoặc không còn quyền    |
|                     |                         |   truy cập.                                            |
|                     |                         |                                                        |
|                     |                         | - Hiển thị trạng thái đang tìm trong lúc chờ. Khi hoàn |
|                     |                         |   tất mà không có ảnh phù hợp, thông báo không tìm     |
|                     |                         |   thấy kết quả.                                        |
|                     |                         |                                                        |
|                     |                         | - Khi lỗi hoặc mất kết nối, báo tìm kiếm chưa hoàn     |
|                     |                         |   tất, giữ điều kiện và cho phép thử lại. Không hiển   |
|                     |                         |   thị như kết quả rỗng.                                |
|                     |                         |                                                        |
|                     |                         | - Nếu một nguồn tìm kiếm thất bại, báo kết quả chưa    |
|                     |                         |   đầy đủ. Không thông báo đã tìm kiếm hoàn tất.        |
|                     |                         |                                                        |
|                     |                         | - Kết quả đến muộn của lượt trước không được ghi đè    |
|                     |                         |   kết quả của lượt tìm mới.                            |
+---------------------+-------------------------+--------------------------------------------------------+
| Tương tác với Trợ   | 1\. Truy vấn thư viện   | Người dùng nhập yêu cầu tìm ảnh hoặc xem thông tin     |
| lý AI               | bằng ngôn ngữ tự nhiên  | ảnh, album bằng tiếng Việt.                            |
|                     |                         |                                                        |
|                     |                         | - Mỗi yêu cầu được xử lý độc lập, không sử dụng ngữ    |
|                     |                         |   cảnh của các lần tìm trước.                          |
|                     |                         |                                                        |
|                     |                         | - Phân tích ý định, đối tượng và điều kiện tìm kiếm.   |
|                     |                         |   Chuyển thành dữ liệu có cấu trúc để Backend kiểm     |
|                     |                         |   tra.                                                 |
|                     |                         |                                                        |
|                     |                         | - Nếu yêu cầu thiếu thông tin hoặc mơ hồ, thông báo để |
|                     |                         |   người dùng bổ sung hoặc chọn trên giao diện.         |
|                     |                         |                                                        |
|                     |                         | - Nếu không nêu loại thời gian, mặc định dùng thời     |
|                     |                         |   gian tải lên. Mốc thời gian tương đối được tính theo |
|                     |                         |   thời điểm gửi và múi giờ Việt Nam.                   |
|                     |                         |                                                        |
|                     |                         | - Hiển thị điều kiện đã hiểu. Tìm và tổng hợp ảnh theo |
|                     |                         |   các chức năng của nhóm Truy vấn hình ảnh.            |
|                     |                         |                                                        |
|                     |                         | - Với yêu cầu xem thông tin, trả dữ liệu hiện có từ    |
|                     |                         |   Backend. Thông báo rõ thông tin thiếu, không tự suy  |
|                     |                         |   đoán.                                                |
|                     |                         |                                                        |
|                     |                         | - Chỉ truy cập dữ liệu của tài khoản hiện tại. Yêu cầu |
|                     |                         |   ngoài phạm vi hỗ trợ phải được thông báo rõ.         |
|                     +-------------------------+--------------------------------------------------------+
|                     | 2\. Quản lý ảnh và      | Người dùng yêu cầu tạo album, đổi tên, tổ chức ảnh     |
|                     | album                   | trong album hoặc xóa dữ liệu bằng tiếng Việt.          |
|                     |                         |                                                        |
|                     |                         | - Cho phép tạo album rỗng hoặc từ ảnh được chọn. Nếu   |
|                     |                         |   cần tìm ảnh, thực hiện trong cùng yêu cầu.           |
|                     |                         |                                                        |
|                     |                         | - Cho phép đổi tên ảnh hoặc album. Kiểm tra tên không  |
|                     |                         |   trống và không trùng với đối tượng cùng loại trong   |
|                     |                         |   tài khoản.                                           |
|                     |                         |                                                        |
|                     |                         | - Cho phép thêm hoặc loại ảnh khỏi album. Bỏ qua ảnh   |
|                     |                         |   đã có khi thêm. Loại khỏi album vẫn giữ ảnh gốc.     |
|                     |                         |                                                        |
|                     |                         | - Xóa album vẫn giữ ảnh gốc. Xóa ảnh khỏi thư viện     |
|                     |                         |   loại ảnh khỏi các album liên quan và không thể khôi  |
|                     |                         |   phục qua ứng dụng.                                   |
|                     |                         |                                                        |
|                     |                         | - Nếu chưa rõ đối tượng hoặc phạm vi thao tác, yêu cầu |
|                     |                         |   người dùng bổ sung hoặc lựa chọn trên giao diện.     |
|                     |                         |                                                        |
|                     |                         | - Hiển thị thao tác, đối tượng và nội dung thay đổi    |
|                     |                         |   trước khi xác nhận. Cho phép sửa đề xuất hoặc hủy.   |
|                     |                         |                                                        |
|                     |                         | - Chỉ thực hiện sau khi xác nhận. Xác nhận gắn với đề  |
|                     |                         |   xuất hiện tại. Hủy khi chưa thực hiện thì giữ nguyên |
|                     |                         |   dữ liệu.                                             |
|                     |                         |                                                        |
|                     |                         | - Backend kiểm tra lại quyền và dữ liệu trước khi thực |
|                     |                         |   hiện. Nếu đề xuất phải thay đổi, yêu cầu xác nhận    |
|                     |                         |   lại.                                                 |
|                     +-------------------------+--------------------------------------------------------+
|                     | 3\. Thông báo kết quả   | Hệ thống theo dõi tác vụ, thông báo kết quả và hỗ trợ  |
|                     | và xử lý gián đoạn      | tiếp tục khi xảy ra gián đoạn.                         |
|                     |                         |                                                        |
|                     |                         | - Lưu trạng thái theo mã yêu cầu. Hiển thị đang xử lý, |
|                     |                         |   thành công, thất bại hoặc hoàn thành một phần.       |
|                     |                         |                                                        |
|                     |                         | - Thông báo dựa trên kết quả Backend đã ghi nhận. Phân |
|                     |                         |   biệt không tìm thấy ảnh với truy vấn gặp lỗi.        |
|                     |                         |                                                        |
|                     |                         | - Khi mất kết nối hoặc dịch vụ lỗi, giữ nội dung yêu   |
|                     |                         |   cầu và cho phép kiểm tra trạng thái, thử lại.        |
|                     |                         |                                                        |
|                     |                         | - Nếu chưa biết thao tác đã thành công hay chưa, kiểm  |
|                     |                         |   tra kết quả trước khi cho thực hiện lại.             |
|                     |                         |                                                        |
|                     |                         | - Nếu hoàn thành một phần, nêu rõ phần đã làm và phần  |
|                     |                         |   còn thiếu. Khi thử lại, chỉ xử lý phần chưa hoàn     |
|                     |                         |   thành.                                               |
|                     |                         |                                                        |
|                     |                         | - Gửi lại cùng một xác nhận không làm lặp thao tác đã  |
|                     |                         |   thành công.                                          |
|                     |                         |                                                        |
|                     |                         | - Trước khi tiếp tục, kiểm tra lại quyền và dữ liệu.   |
|                     |                         |   Nếu nội dung thay đổi so với đề xuất đã duyệt, yêu   |
|                     |                         |   cầu xác nhận lại.                                    |
|                     |                         |                                                        |
|                     |                         | - Kết quả đến muộn của yêu cầu trước không được ghi đè |
|                     |                         |   kết quả đang hiển thị của yêu cầu mới.               |
|                     +-------------------------+--------------------------------------------------------+
|                     | 4\. Quản lý lịch sử tìm | Người dùng xem và sử dụng lại các yêu cầu tìm kiếm đã  |
|                     | kiếm                    | thực hiện qua Trợ lý AI.                               |
|                     |                         |                                                        |
|                     |                         | - Lưu câu yêu cầu, điều kiện đã hiểu, thời điểm và     |
|                     |                         |   trạng thái tìm kiếm theo tài khoản.                  |
|                     |                         |                                                        |
|                     |                         | - Hiển thị lịch sử từ mới đến cũ. Cho phép mở một mục  |
|                     |                         |   để xem lại yêu cầu và điều kiện đã áp dụng.          |
|                     |                         |                                                        |
|                     |                         | - Cho phép sửa điều kiện hoặc tìm lại bằng điều kiện   |
|                     |                         |   đã lưu. Lượt tìm mới sử dụng dữ liệu thư viện hiện   |
|                     |                         |   tại.                                                 |
|                     |                         |                                                        |
|                     |                         | - Cho phép xóa từng mục hoặc toàn bộ lịch sử sau khi   |
|                     |                         |   xác nhận. Không làm mất ảnh hoặc album.              |
|                     |                         |                                                        |
|                     |                         | - Không tự đưa lịch sử vào ngữ cảnh của yêu cầu mới.   |
|                     |                         |                                                        |
|                     |                         | - Nếu chưa có lịch sử hoặc không tải được dữ liệu,     |
|                     |                         |   thông báo trạng thái tương ứng và cho phép thử lại   |
|                     |                         |   khi lỗi.                                             |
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

#### 4.2.17. Tìm kiếm hình ảnh

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U017                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Tìm kiếm hình ảnh                                                    |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Tìm ảnh bằng nội dung, chữ trong ảnh, thời gian, địa điểm hoặc kết   |
|                          | hợp điều kiện.                                                       |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập và có kết nối Internet.                      |
+--------------------------+----------------------------------------------------------------------+
| Kết quả                  | Hiển thị ảnh đáp ứng điều kiện hoặc thông báo trạng thái tìm kiếm.   |
|                          | Không thay đổi thư viện.                                             |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản chính           | 1. Người dùng mở màn hình tìm kiếm.                                  |
|                          |                                                                      |
|                          | 2. Nhập mô tả hoặc chữ cần tìm và chọn bộ lọc. Ví dụ: nhập “ảnh đi   |
|                          | biển”, chọn thời gian tải lên trong năm 2026 rồi nhấn Tìm kiếm.      |
|                          |                                                                      |
|                          | 3. Ứng dụng kiểm tra đầu vào và hiển thị trạng thái đang tìm.        |
|                          |                                                                      |
|                          | 4. Hệ thống tìm trong dữ liệu của tài khoản hiện tại. Chỉ dùng dữ    |
|                          | liệu đã xử lý thành công cho cách tìm tương ứng.                     |
|                          |                                                                      |
|                          | 5. Hệ thống kết hợp các điều kiện, chỉ giữ ảnh phù hợp, loại kết quả |
|                          | lặp và xếp hạng.                                                     |
|                          |                                                                      |
|                          | 6. Ứng dụng hiển thị ảnh thu nhỏ, tên và điều kiện đang áp dụng.     |
|                          | Người dùng mở chi tiết hoặc sửa điều kiện để tìm lại.                |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản phụ             | **3a. Thiếu điều kiện:** báo “Vui lòng nhập nội dung tìm kiếm hoặc   |
|                          | chọn bộ lọc”. Quay lại bước 2.                                       |
|                          |                                                                      |
|                          | **3b. Khoảng ngày sai:** báo ngày bắt đầu sau ngày kết thúc và giữ   |
|                          | đầu vào. Quay lại bước 2.                                            |
|                          |                                                                      |
|                          | **4a. Còn ảnh chưa xử lý:** báo kết quả chỉ dựa trên phần dữ liệu    |
|                          | sẵn sàng. Cho tìm lại khi xử lý xong.                                |
|                          |                                                                      |
|                          | **4b. Lỗi hoặc mất kết nối:** báo chưa hoàn tất. Giữ điều kiện và    |
|                          | cho thử lại từ bước 3. Một nguồn lỗi thì báo chưa đầy đủ.            |
|                          |                                                                      |
|                          | **5a. Không có ảnh phù hợp:** báo “Không tìm thấy ảnh phù hợp”.      |
|                          | Không tự bỏ bộ lọc. Người dùng có thể sửa điều kiện tại bước 2.      |
|                          |                                                                      |
|                          | **6a. Ảnh không còn khả dụng:** báo khi mở chi tiết và loại ảnh khỏi |
|                          | danh sách hiện tại.                                                  |
|                          |                                                                      |
|                          | **6b. Có lượt tìm mới:** phản hồi cũ không ghi đè kết quả mới.       |
+--------------------------+----------------------------------------------------------------------+
| Ràng buộc phi chức năng  | - Bảo mật và quyền riêng tư: chỉ trả ảnh của tài khoản hiện tại,     |
|                          |   kiểm tra quyền khi mở chi tiết hoặc cấp lại đường dẫn.             |
|                          |                                                                      |
|                          | - Chất lượng tìm kiếm: mọi ảnh thỏa các bộ lọc. Xếp theo mức độ phù  |
|                          |   hợp khi có nội dung hoặc chữ, theo loại thời gian đã chọn khi chỉ  |
|                          |   lọc. Chỉ lọc địa điểm thì dùng thời gian tải lên.                  |
|                          |                                                                      |
|                          | - Hiệu năng và khả năng đáp ứng: báo đang tìm trong tối đa 1 giây.   |
|                          |   Tải ảnh thu nhỏ theo từng phần và không khóa giao diện.            |
+--------------------------+----------------------------------------------------------------------+
:::

#### 4.2.18. Tìm kiếm ảnh bằng ngôn ngữ tự nhiên

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U018                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Tìm kiếm ảnh bằng ngôn ngữ tự nhiên                                  |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Chuyển yêu cầu tiếng Việt thành điều kiện tìm ảnh trong một lượt độc |
|                          | lập.                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình Trợ lý   |
|                          | AI.                                                                  |
+--------------------------+----------------------------------------------------------------------+
| Kết quả                  | Hiển thị điều kiện đã hiểu và kết quả tìm kiếm. Lượt tìm được ghi    |
|                          | vào lịch sử nếu lưu thành công.                                      |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản chính           | 1. Người dùng gửi “Tìm ảnh đi biển ở Đà Nẵng năm 2026”.              |
|                          |                                                                      |
|                          | 2. Hệ thống xác định nội dung, chữ cần tìm, thời gian và địa điểm.   |
|                          | Nếu nêu thời gian nhưng thiếu loại, mặc định là thời gian tải lên.   |
|                          |                                                                      |
|                          | 3. Ứng dụng hiển thị điều kiện đã hiểu. Backend kiểm tra tham số và  |
|                          | quyền truy cập.                                                      |
|                          |                                                                      |
|                          | 4. Hệ thống thực hiện phần tìm kiếm và tổng hợp kết quả của U017.    |
|                          |                                                                      |
|                          | 5. Ứng dụng hiển thị kết quả và ghi lịch sử. Người dùng có thể sửa   |
|                          | điều kiện rồi gửi lượt tìm mới.                                      |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản phụ             | **1a. Yêu cầu trống:** báo “Vui lòng nhập yêu cầu” và không gửi. Giữ |
|                          | màn hình nhập.                                                       |
|                          |                                                                      |
|                          | **2a. Điều kiện chưa rõ:** hiển thị trường bổ sung hoặc lựa chọn.    |
|                          | Người dùng hoàn thiện rồi tiếp tục từ bước 2.                        |
|                          |                                                                      |
|                          | **2b. Địa danh chưa hỗ trợ hoặc yêu cầu ngoài phạm vi:** báo giới    |
|                          | hạn. Cho sửa hoặc bỏ điều kiện tại bước 1.                           |
|                          |                                                                      |
|                          | **3a. Điều kiện không hợp lệ:** nêu trường cần sửa. Chưa gọi tìm     |
|                          | kiếm. Quay lại bước 2.                                               |
|                          |                                                                      |
|                          | **4a. Lỗi, chưa đầy đủ hoặc không có kết quả:** áp dụng các nhánh    |
|                          | tương ứng của U017. Không tự nới điều kiện.                          |
|                          |                                                                      |
|                          | **5a. Lưu lịch sử lỗi:** vẫn hiển thị kết quả. Báo riêng lỗi lưu và  |
|                          | cho thử lưu lại mà không chạy lại tìm kiếm.                          |
+--------------------------+----------------------------------------------------------------------+
| Ràng buộc phi chức năng  | - Bảo mật và quyền riêng tư: chỉ phân tích dữ liệu cần cho yêu cầu   |
|                          |   hiện tại và chỉ truy vấn thư viện của tài khoản hiện tại.          |
|                          |                                                                      |
|                          | - Tính dễ sử dụng và tương thích: hiển thị điều kiện đã hiểu, không  |
|                          |   dùng ngữ cảnh của lần tìm trước. Ngày tương đối tính tại lúc gửi   |
|                          |   theo múi giờ Việt Nam.                                             |
|                          |                                                                      |
|                          | - Độ tin cậy và an toàn thao tác: phân biệt lỗi tìm và lỗi lưu lịch  |
|                          |   sử. Không ghi thêm mục lịch sử khi thử lưu lại cùng lượt tìm.      |
|                          |                                                                      |
|                          | - Hiệu năng và khả năng đáp ứng: báo đang xử lý trong tối đa 1 giây  |
|                          |   và giữ yêu cầu khi lỗi.                                            |
+--------------------------+----------------------------------------------------------------------+
:::

#### 4.2.19. Tạo album từ ảnh tìm được bằng Trợ lý AI

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U019                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Tạo album từ ảnh tìm được bằng Trợ lý AI                             |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Tìm ảnh theo yêu cầu và tạo album từ danh sách đã được người dùng    |
|                          | duyệt.                                                               |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình Trợ lý   |
|                          | AI.                                                                  |
+--------------------------+----------------------------------------------------------------------+
| Kết quả                  | Album và danh sách ảnh được cập nhật theo xác nhận. Nếu chưa hoàn    |
|                          | tất, hiển thị đúng phần đã làm và còn thiếu.                         |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản chính           | 1. Người dùng gửi “Tạo album Biển 2026 từ ảnh đi biển tải lên năm    |
|                          | 2026”.                                                               |
|                          |                                                                      |
|                          | 2. Hệ thống xác định điều kiện và tìm ảnh theo U017.                 |
|                          |                                                                      |
|                          | 3. Ứng dụng hiển thị tên album dự kiến và danh sách ảnh đề xuất.     |
|                          |                                                                      |
|                          | 4. Người dùng sửa tên, thêm hoặc bỏ ảnh rồi xác nhận đề xuất hiện    |
|                          | tại.                                                                 |
|                          |                                                                      |
|                          | 5. Backend kiểm tra lại quyền, tên album và tình trạng các ảnh đã    |
|                          | duyệt.                                                               |
|                          |                                                                      |
|                          | 6. Hệ thống tạo album, thêm các ảnh đã duyệt và ghi trạng thái thực  |
|                          | hiện.                                                                |
|                          |                                                                      |
|                          | 7. Ứng dụng thông báo số ảnh đã thêm và cho mở album.                |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản phụ             | **2a. Thiếu điều kiện:** cho bổ sung trên giao diện. Tiếp tục từ     |
|                          | bước 2.                                                              |
|                          |                                                                      |
|                          | **2b. Tìm kiếm lỗi hoặc chưa đầy đủ:** báo rõ phạm vi. Chỉ lập đề    |
|                          | xuất từ phần ảnh đã tìm được nếu người dùng chọn tiếp tục.           |
|                          |                                                                      |
|                          | **2c. Không tìm thấy ảnh:** chưa tạo album. Cho sửa điều kiện và tìm |
|                          | lại từ bước 2.                                                       |
|                          |                                                                      |
|                          | **4a. Người dùng hủy:** đóng đề xuất. Không tạo album.               |
|                          |                                                                      |
|                          | **4b. Danh sách ảnh đã bỏ hết:** cho chọn thêm ảnh hoặc chuyển U022  |
|                          | nếu người dùng muốn tạo album rỗng.                                  |
|                          |                                                                      |
|                          | **5a. Tên trùng, không hợp lệ hoặc ảnh không khả dụng:** nếu trùng   |
|                          | tên, báo “Tên album đã được sử dụng”. Với lỗi khác, chỉ rõ tên hoặc  |
|                          | ảnh cần sửa. Cập nhật đề xuất và xác nhận lại tại bước 4.            |
|                          |                                                                      |
|                          | **6a. Chỉ thêm được một phần:** báo album đã tạo và các ảnh còn      |
|                          | thiếu. Thử lại chỉ thêm phần chưa hoàn thành vào album đó.           |
|                          |                                                                      |
|                          | **6b. Chưa rõ kết quả sau mất mạng:** kiểm tra mã yêu cầu trước khi  |
|                          | tiếp tục. Không tạo lại album đã tạo.                                |
+--------------------------+----------------------------------------------------------------------+
| Ràng buộc phi chức năng  | - Độ tin cậy và an toàn thao tác: xác nhận gắn với đúng tên và danh  |
|                          |   sách ảnh. Gửi lại cùng xác nhận không tạo album thứ hai.           |
|                          |                                                                      |
|                          | - Toàn vẹn và nhất quán dữ liệu: chỉ thêm ảnh thuộc tài khoản, không |
|                          |   lặp quan hệ ảnh–album và không nhân bản tệp ảnh.                   |
|                          |                                                                      |
|                          | - Hiệu năng và khả năng đáp ứng: hiển thị trạng thái khi thực hiện.  |
|                          |   Cho rời màn hình và tra cứu tác vụ mà không gửi lại yêu cầu.       |
+--------------------------+----------------------------------------------------------------------+
:::

#### 4.2.20. Quản lý lịch sử tìm kiếm bằng Trợ lý AI

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U020                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Quản lý lịch sử tìm kiếm bằng Trợ lý AI                              |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Xem, dùng lại hoặc xóa các lần tìm kiếm đã gửi qua Trợ lý AI.        |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập và có kết nối Internet.                      |
+--------------------------+----------------------------------------------------------------------+
| Kết quả                  | Hiển thị lịch sử, tạo lượt tìm mới hoặc xóa lịch sử được xác nhận.   |
|                          | Không thay đổi ảnh và album.                                         |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản chính           | 1. Người dùng mở Lịch sử tìm kiếm.                                   |
|                          |                                                                      |
|                          | 2. Ứng dụng tải các mục của tài khoản hiện tại, xếp từ mới đến cũ.   |
|                          |                                                                      |
|                          | 3. Người dùng chọn mục “Tìm ảnh đi biển năm 2026” để xem yêu cầu,    |
|                          | điều kiện, thời điểm và trạng thái.                                  |
|                          |                                                                      |
|                          | 4. Người dùng chọn Tìm lại, kiểm tra và sửa điều kiện nếu cần rồi    |
|                          | gửi.                                                                 |
|                          |                                                                      |
|                          | 5. Hệ thống tìm trên thư viện hiện tại theo U018 và lưu thành lượt   |
|                          | tìm mới.                                                             |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản phụ             | **2a. Chưa có lịch sử:** báo “Bạn chưa có lịch sử tìm kiếm”. Cho mở  |
|                          | màn hình Trợ lý AI.                                                  |
|                          |                                                                      |
|                          | **2b. Không tải được danh sách:** báo lỗi, không xem là lịch sử      |
|                          | trống. Cho thử lại bước 2.                                           |
|                          |                                                                      |
|                          | **3a. Không tải được chi tiết hoặc mục đã bị xóa:** báo trạng thái.  |
|                          | Cho thử tải lại hoặc trở về danh sách.                               |
|                          |                                                                      |
|                          | **3b. Xóa một mục hoặc toàn bộ:** hiển thị phạm vi và yêu cầu xác    |
|                          | nhận. Xác nhận thì xóa các mục đã hiển thị, hủy thì giữ nguyên. Mục  |
|                          | mới phát sinh sau lúc xem đề xuất không bị xóa.                      |
|                          |                                                                      |
|                          | **3c. Xóa gặp gián đoạn:** kiểm tra trạng thái trước khi thử lại.    |
|                          | Tải lại danh sách sau khi đã xác định kết quả.                       |
|                          |                                                                      |
|                          | **5a. Thư viện đã thay đổi:** trả kết quả hiện tại, không khôi phục  |
|                          | kết quả cũ hoặc tự lặp thao tác quản lý ảnh từ yêu cầu cũ.           |
+--------------------------+----------------------------------------------------------------------+
| Ràng buộc phi chức năng  | - Bảo mật và quyền riêng tư: chỉ xem, tìm lại và xóa lịch sử của tài |
|                          |   khoản hiện tại. Không dùng lịch sử làm ngữ cảnh tự động.           |
|                          |                                                                      |
|                          | - Toàn vẹn và nhất quán dữ liệu: tìm lại tạo lượt mới. Xóa lịch sử   |
|                          |   không xóa ảnh, album hoặc hủy tác vụ đang thực hiện.               |
|                          |                                                                      |
|                          | - Tính dễ sử dụng và tương thích: phân biệt lịch sử trống với lỗi    |
|                          |   tải và giữ điều kiện khi sửa để tìm lại.                           |
+--------------------------+----------------------------------------------------------------------+
:::

#### 4.2.21. Xem thông tin ảnh hoặc album bằng Trợ lý AI

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U021                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Xem thông tin ảnh hoặc album bằng Trợ lý AI                          |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Đọc thông tin hiện có của một ảnh hoặc album được xác định trong yêu |
|                          | cầu.                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình Trợ lý   |
|                          | AI.                                                                  |
+--------------------------+----------------------------------------------------------------------+
| Kết quả                  | Hiển thị thông tin thực tế hoặc báo thông tin chưa có. Không thay    |
|                          | đổi thư viện.                                                        |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản chính           | 1. Người dùng gửi “Album Biển 2026 có bao nhiêu ảnh?”.               |
|                          |                                                                      |
|                          | 2. Hệ thống xác định ảnh hoặc album và trường thông tin cần đọc.     |
|                          |                                                                      |
|                          | 3. Backend kiểm tra quyền, tình trạng đối tượng và lấy dữ liệu hiện  |
|                          | tại.                                                                 |
|                          |                                                                      |
|                          | 4. Ứng dụng hiển thị thông tin.                                      |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản phụ             | **2a. Đối tượng chưa rõ hoặc có nhiều kết quả:** hiển thị danh sách  |
|                          | lựa chọn. Sau khi chọn, tiếp tục từ bước 3.                          |
|                          |                                                                      |
|                          | **2b. Không tìm thấy đối tượng hoặc thông tin ngoài phạm vi:** báo   |
|                          | rõ và cho sửa yêu cầu tại bước 1.                                    |
|                          |                                                                      |
|                          | **3a. Thông tin được hỏi chưa có:** báo “Thông tin này chưa có trong |
|                          | thư viện” và chỉ rõ trường thiếu. Không tự suy đoán.                 |
|                          |                                                                      |
|                          | **3b. Đối tượng đã xóa hoặc mất quyền:** thông báo không còn khả     |
|                          | dụng và kết thúc lượt yêu cầu.                                       |
|                          |                                                                      |
|                          | **3c. Lỗi hoặc mất mạng:** giữ yêu cầu, cho thử lại sau khi kiểm tra |
|                          | phiên và quyền.                                                      |
+--------------------------+----------------------------------------------------------------------+
| Ràng buộc phi chức năng  | - Bảo mật và quyền riêng tư: chỉ trả các trường được phép đọc của    |
|                          |   đối tượng thuộc tài khoản hiện tại.                                |
|                          |                                                                      |
|                          | - Toàn vẹn và nhất quán dữ liệu: lấy dữ liệu hiện tại. Không dùng    |
|                          |   kết quả cũ như thông tin đã được kiểm tra lại.                     |
|                          |                                                                      |
|                          | - Tính dễ sử dụng và tương thích: phân biệt thông tin không có, đối  |
|                          |   tượng không còn và lỗi truy cập.                                   |
+--------------------------+----------------------------------------------------------------------+
:::

#### 4.2.22. Tạo album rỗng bằng Trợ lý AI

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U022                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Tạo album rỗng bằng Trợ lý AI                                        |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Tạo album chưa chứa ảnh với tên đã xác nhận.                         |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình Trợ lý   |
|                          | AI.                                                                  |
+--------------------------+----------------------------------------------------------------------+
| Kết quả                  | Album được tạo đúng tên và chưa chứa ảnh, hoặc báo rõ trạng thái     |
|                          | chưa hoàn tất.                                                       |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản chính           | 1. Người dùng gửi “Tạo album rỗng tên Gia đình”.                     |
|                          |                                                                      |
|                          | 2. Ứng dụng hiển thị tên dự kiến và ghi rõ album chưa có ảnh.        |
|                          |                                                                      |
|                          | 3. Người dùng sửa tên nếu cần rồi xác nhận.                          |
|                          |                                                                      |
|                          | 4. Backend kiểm tra lại quyền và tên, tạo album và ghi trạng thái.   |
|                          |                                                                      |
|                          | 5. Ứng dụng thông báo kết quả và cho mở album.                       |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản phụ             | **2a. Thiếu tên:** hiển thị trường nhập. Bổ sung rồi quay lại bước   |
|                          | 2.                                                                   |
|                          |                                                                      |
|                          | **3a. Người dùng hủy:** đóng đề xuất. Không tạo album.               |
|                          |                                                                      |
|                          | **4a. Tên trống, trùng hoặc không hợp lệ:** nếu tên trùng, báo “Tên  |
|                          | album đã được sử dụng”. Với tên trống hoặc không hợp lệ, nêu yêu cầu |
|                          | cần sửa. Cho sửa tên và xác nhận lại tại bước 3.                     |
|                          |                                                                      |
|                          | **4b. Lỗi, gián đoạn hoặc xác nhận lặp:** kiểm tra trạng thái. Album |
|                          | đã tạo thì trả kết quả cũ, chưa tạo thì cho thử lại cùng yêu cầu.    |
+--------------------------+----------------------------------------------------------------------+
| Ràng buộc phi chức năng  | - Độ tin cậy và an toàn thao tác: chỉ tạo sau xác nhận. Một xác nhận |
|                          |   không tạo nhiều album.                                             |
|                          |                                                                      |
|                          | - Toàn vẹn và nhất quán dữ liệu: tên album duy nhất theo tài khoản,  |
|                          |   album mới không có quan hệ ảnh–album.                              |
|                          |                                                                      |
|                          | - Hiệu năng và khả năng đáp ứng: báo đang thực hiện trong tối đa 1   |
|                          |   giây và giữ đề xuất khi lỗi.                                       |
+--------------------------+----------------------------------------------------------------------+
:::

#### 4.2.23. Đổi tên ảnh hoặc album bằng Trợ lý AI

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U023                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Đổi tên ảnh hoặc album bằng Trợ lý AI                                |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Đổi tên một ảnh hoặc album sau khi xem và xác nhận đề xuất.          |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình Trợ lý   |
|                          | AI.                                                                  |
+--------------------------+----------------------------------------------------------------------+
| Kết quả                  | Đúng đối tượng hiển thị tên mới đã xác nhận. Các dữ liệu khác được   |
|                          | giữ nguyên.                                                          |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản chính           | 1. Người dùng gửi “Đổi tên album Biển 2026 thành Hè 2026”.           |
|                          |                                                                      |
|                          | 2. Hệ thống xác định đối tượng, hiển thị tên cũ và tên mới.          |
|                          |                                                                      |
|                          | 3. Người dùng kiểm tra rồi xác nhận đề xuất hiện tại.                |
|                          |                                                                      |
|                          | 4. Backend kiểm tra lại quyền, đối tượng và tên mới rồi cập nhật.    |
|                          |                                                                      |
|                          | 5. Ứng dụng thông báo kết quả và hiển thị tên sau cập nhật.          |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản phụ             | **2a. Thiếu tên hoặc có nhiều đối tượng phù hợp:** cho nhập bổ sung  |
|                          | hoặc chọn đối tượng. Tiếp tục tại bước 2.                            |
|                          |                                                                      |
|                          | **2b. Tên mới bằng tên hiện tại:** thông báo không có thay đổi và    |
|                          | kết thúc.                                                            |
|                          |                                                                      |
|                          | **3a. Người dùng hủy:** giữ nguyên tên.                              |
|                          |                                                                      |
|                          | **4a. Tên trùng hoặc không hợp lệ:** nếu tên trùng, báo “Tên này đã  |
|                          | được sử dụng”. Với tên không hợp lệ, chỉ rõ yêu cầu cần sửa. Cho sửa |
|                          | đề xuất và xác nhận lại tại bước 3.                                  |
|                          |                                                                      |
|                          | **4b. Đối tượng đã đổi hoặc bị xóa:** trình lại dữ liệu hiện tại để  |
|                          | xác nhận, hoặc kết thúc nếu đối tượng không còn.                     |
|                          |                                                                      |
|                          | **4c. Lỗi hoặc chưa rõ kết quả:** kiểm tra trạng thái trước khi thử  |
|                          | lại. Không thực hiện lại phần đã thành công.                         |
+--------------------------+----------------------------------------------------------------------+
| Ràng buộc phi chức năng  | - Bảo mật và quyền riêng tư: kiểm tra quyền trên đúng mã đối tượng,  |
|                          |   không chỉ dựa vào tên.                                             |
|                          |                                                                      |
|                          | - Toàn vẹn và nhất quán dữ liệu: kiểm tra trùng riêng cho ảnh và     |
|                          |   album trong tài khoản. Đổi tên không thay đổi tệp, thành viên      |
|                          |   album, OCR hoặc embedding.                                         |
|                          |                                                                      |
|                          | - Độ tin cậy và an toàn thao tác: xác nhận áp dụng đúng tên cũ, tên  |
|                          |   mới và đối tượng đã hiển thị.                                      |
+--------------------------+----------------------------------------------------------------------+
:::

#### 4.2.24. Thêm hoặc loại ảnh khỏi album bằng Trợ lý AI

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U024                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Thêm hoặc loại ảnh khỏi album bằng Trợ lý AI                         |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Cập nhật thành viên album theo danh sách ảnh đã xác nhận.            |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình Trợ lý   |
|                          | AI.                                                                  |
+--------------------------+----------------------------------------------------------------------+
| Kết quả                  | Album được cập nhật đúng danh sách đã duyệt. Ảnh bị loại khỏi album  |
|                          | vẫn còn trong thư viện.                                              |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản chính           | 1. Người dùng gửi yêu cầu nêu album và ảnh hoặc điều kiện tìm. Ví    |
|                          | dụ: “Thêm ảnh đi biển năm 2026 vào album Hè 2026”.                   |
|                          |                                                                      |
|                          | 2. Hệ thống xác định album và danh sách ảnh. Nếu cần tìm, thực hiện  |
|                          | trong cùng yêu cầu. Bỏ qua ảnh đã có khi thêm và ảnh không thuộc     |
|                          | album khi loại.                                                      |
|                          |                                                                      |
|                          | 3. Ứng dụng hiển thị danh sách thực sự thay đổi. Khi loại khỏi       |
|                          | album, ghi rõ ảnh gốc vẫn còn.                                       |
|                          |                                                                      |
|                          | 4. Người dùng chỉnh danh sách nếu cần rồi xác nhận.                  |
|                          |                                                                      |
|                          | 5. Backend kiểm tra lại quyền và dữ liệu, cập nhật quan hệ ảnh–album |
|                          | và ghi trạng thái.                                                   |
|                          |                                                                      |
|                          | 6. Ứng dụng thông báo số ảnh đã thêm hoặc loại và cho mở album.      |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản phụ             | **2a. Album hoặc ảnh chưa rõ:** cho bổ sung hoặc chọn trên giao      |
|                          | diện. Tiếp tục từ bước 2.                                            |
|                          |                                                                      |
|                          | **2b. Không còn ảnh cần cập nhật:** nếu ảnh cần thêm đều đã có, báo  |
|                          | “Album đã có đủ các ảnh được chọn”. Nếu không còn ảnh cần loại, báo  |
|                          | “Không có ảnh cần loại khỏi album”. Kết thúc mà không ghi thay đổi.  |
|                          |                                                                      |
|                          | **4a. Người dùng hủy:** giữ nguyên album.                            |
|                          |                                                                      |
|                          | **5a. Danh sách thay đổi hoặc ảnh không khả dụng:** hiển thị phạm vi |
|                          | cập nhật và yêu cầu xác nhận lại tại bước 4.                         |
|                          |                                                                      |
|                          | **5b. Chỉ hoàn thành một phần:** báo các ảnh đã cập nhật và còn      |
|                          | thiếu. Thử lại chỉ xử lý phần chưa hoàn thành.                       |
|                          |                                                                      |
|                          | **5c. Mất mạng, chưa rõ kết quả:** kiểm tra mã yêu cầu và quan hệ đã |
|                          | cập nhật trước khi tiếp tục.                                         |
+--------------------------+----------------------------------------------------------------------+
| Ràng buộc phi chức năng  | - Toàn vẹn và nhất quán dữ liệu: không lặp quan hệ ảnh–album, không  |
|                          |   sao chép hoặc xóa tệp gốc khi thêm, loại ảnh.                      |
|                          |                                                                      |
|                          | - Độ tin cậy và an toàn thao tác: xác nhận gắn với album và danh     |
|                          |   sách thực sự thay đổi. Gửi lại không lặp phần đã hoàn thành.       |
|                          |                                                                      |
|                          | - Bảo mật và quyền riêng tư: album cùng mọi ảnh được chọn đều phải   |
|                          |   thuộc tài khoản hiện tại.                                          |
+--------------------------+----------------------------------------------------------------------+
:::

#### 4.2.25. Xóa ảnh hoặc album bằng Trợ lý AI

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U025                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Xóa ảnh hoặc album bằng Trợ lý AI                                    |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Xóa đúng đối tượng và phạm vi người dùng đã xem, xác nhận.           |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình Trợ lý   |
|                          | AI.                                                                  |
+--------------------------+----------------------------------------------------------------------+
| Kết quả                  | Xóa album giữ ảnh gốc. Xóa ảnh loại ảnh khỏi thư viện, các album và  |
|                          | tìm kiếm. Báo rõ phần dọn dữ liệu còn chờ.                           |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản chính           | 1. Người dùng gửi “Xóa album Hè 2026”.                               |
|                          |                                                                      |
|                          | 2. Hệ thống xác định đối tượng và phạm vi xóa.                       |
|                          |                                                                      |
|                          | 3. Ứng dụng hiển thị đối tượng, số ảnh ảnh hưởng và hậu quả. Nêu rõ  |
|                          | xóa album giữ ảnh gốc, xóa ảnh khỏi thư viện không thể khôi phục qua |
|                          | ứng dụng.                                                            |
|                          |                                                                      |
|                          | 4. Người dùng kiểm tra rồi xác nhận đề xuất hiện tại.                |
|                          |                                                                      |
|                          | 5. Backend kiểm tra lại quyền và dữ liệu rồi thực hiện xóa, cập nhật |
|                          | trạng thái.                                                          |
|                          |                                                                      |
|                          | 6. Ứng dụng thông báo đối tượng đã xóa và phần chưa hoàn tất nếu có. |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản phụ             | **2a. Chưa rõ phạm vi:** cho chọn loại khỏi album hoặc xóa khỏi thư  |
|                          | viện. Nếu chỉ loại khỏi album, chuyển U024.                          |
|                          |                                                                      |
|                          | **2b. Có nhiều đối tượng phù hợp:** cho chọn trước khi hiển thị đề   |
|                          | xuất.                                                                |
|                          |                                                                      |
|                          | **4a. Người dùng hủy:** giữ nguyên dữ liệu.                          |
|                          |                                                                      |
|                          | **5a. Phạm vi đã thay đổi:** báo “Dữ liệu đã thay đổi. Vui lòng kiểm |
|                          | tra và xác nhận lại”. Hiển thị đề xuất mới và quay lại bước 4. Nếu   |
|                          | đối tượng đã bị xóa, thông báo và kết thúc.                          |
|                          |                                                                      |
|                          | **5b. Chỉ xóa được một phần:** nêu rõ đối tượng đã xóa và chưa xóa.  |
|                          | Chỉ tiếp tục phần còn thiếu sau khi kiểm tra lại quyền, phạm vi.     |
|                          |                                                                      |
|                          | **5c. Lỗi dọn tệp hoặc dữ liệu xử lý:** ảnh đã đánh dấu xóa không    |
|                          | được tìm hoặc mở lại. Ghi nhận phần còn chờ để thử lại.              |
|                          |                                                                      |
|                          | **5d. Mất mạng, chưa rõ kết quả:** tra cứu trạng thái trước khi cho  |
|                          | thực hiện lại.                                                       |
+--------------------------+----------------------------------------------------------------------+
| Ràng buộc phi chức năng  | - Độ tin cậy và an toàn thao tác: không xóa ngoài phạm vi đã duyệt.  |
|                          |   Xác nhận lặp không lặp phần đã thành công.                         |
|                          |                                                                      |
|                          | - Toàn vẹn và nhất quán dữ liệu: ảnh bị xóa không còn trong thư      |
|                          |   viện, album hoặc tìm kiếm. Xóa album giữ nguyên ảnh và dung lượng  |
|                          |   ảnh gốc.                                                           |
|                          |                                                                      |
|                          | - Bảo mật và quyền riêng tư: kiểm tra quyền tại lúc xóa và khi truy  |
|                          |   cập lại ảnh. Không cấp mới đường dẫn cho ảnh đã xóa.               |
|                          |                                                                      |
|                          | - Tính dễ sử dụng và tương thích: thông báo rõ không thể khôi phục   |
|                          |   ảnh qua ứng dụng, phân biệt hoàn tất với còn chờ dọn dữ liệu.      |
+--------------------------+----------------------------------------------------------------------+
:::

## 5. Bản mẫu (Prototype)

*Nhóm sinh viên trình bày hình vẽ prototype, wireframe của phần mềm ở mục này, có thể sử dụng các công cụ Pencil, Axure RP, Balsamiq Mockups, ... để thực hiện.*

[Hình prototype, wireframe]


<!-- Khi bổ sung nhiều hình, nhóm theo chức năng và ghi tên hoặc Use Case liên quan.
     Chưa cần mã màn hình riêng. -->
