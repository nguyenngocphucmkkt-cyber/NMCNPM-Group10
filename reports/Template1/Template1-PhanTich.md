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
|                     |                         | - Dùng bộ mã hóa ảnh PE-Core-L14-336 tạo vector ảnh    |
|                     |                         |   1.024 chiều. Lưu theo mã ảnh, tên và phiên bản mô    |
|                     |                         |   hình, liên kết với tài khoản sở hữu.                 |
|                     |                         |                                                        |
|                     |                         | - Dùng PaddleOCR nhận dạng chữ tiếng Việt và tiếng     |
|                     |                         |   Anh. Lưu văn bản gốc và bản chuẩn hóa để tìm kiếm.   |
|                     |                         |   Không có chữ là kết quả rỗng, không phải lỗi.        |
|                     |                         |                                                        |
|                     |                         | - PostgreSQL lưu metadata, OCR và trạng thái. Tiện ích |
|                     |                         |   pgvector lưu embedding với cột vector(1024). Ghi     |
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
|                     |                         | - Dịch mô tả nội dung tiếng Việt sang tiếng Anh bằng   |
|                     |                         |   Helsinki-NLP/opus-mt-vi-en tự chạy. Mô tả đã là      |
|                     |                         |   tiếng Anh thì bỏ qua bước dịch.                      |
|                     |                         |                                                        |
|                     |                         | - Chỉ dịch mô tả nội dung. Giữ nguyên từ khóa OCR, tên |
|                     |                         |   ảnh, album và giá trị các bộ lọc.                    |
|                     |                         |                                                        |
|                     |                         | - Dùng bộ mã hóa văn bản đi kèm PE-Core-L14-336 tạo    |
|                     |                         |   vector truy vấn 1.024 chiều. Dùng pgvector so sánh   |
|                     |                         |   cosine với vector ảnh được tạo cùng checkpoint.      |
|                     |                         |                                                        |
|                     |                         | - Kiểm tra mô tả sau dịch bằng tokenizer của PE. Nếu   |
|                     |                         |   vượt giới hạn 32 token, yêu cầu người dùng rút gọn   |
|                     |                         |   và giữ đầu vào. Không tự cắt điều kiện.              |
|                     |                         |                                                        |
|                     |                         | - Khi dịch hoặc tạo embedding lỗi, báo tìm kiếm chưa   |
|                     |                         |   hoàn tất và cho thử lại. Không tự bỏ phần tìm nội    |
|                     |                         |   dung hoặc thông báo kết quả rỗng.                    |
|                     |                         |                                                        |
|                     |                         | - Không dịch hoặc tạo embedding khi yêu cầu chỉ tìm    |
|                     |                         |   theo chữ OCR hoặc dùng bộ lọc.                       |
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
|                     |                         | - Backend kiểm tra giới hạn gửi trước khi phân tích,   |
|                     |                         |   dịch hoặc tạo embedding. Áp dụng chung cho tìm trực  |
|                     |                         |   tiếp và tìm qua tác nhân thông minh.                 |
|                     |                         |                                                        |
|                     |                         | - Mức ban đầu là 10 yêu cầu mới/phút/tài khoản và tối  |
|                     |                         |   đa một yêu cầu tìm đang chạy. Các mức này được cấu   |
|                     |                         |   hình và điều chỉnh sau kiểm thử.                     |
|                     |                         |                                                        |
|                     |                         | - Vượt giới hạn thì trả HTTP 429, thông báo thời gian  |
|                     |                         |   chờ và giữ đầu vào. Không tự gửi lại liên tục hoặc   |
|                     |                         |   tạo truy vấn lịch sử cho lượt bị chặn.               |
|                     |                         |                                                        |
|                     |                         | - Gửi lại cùng mã yêu cầu thì trả trạng thái hoặc kết  |
|                     |                         |   quả đã có. Không chạy tìm kiếm hoặc ghi lịch sử hai  |
|                     |                         |   lần.                                                 |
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
|                     |                         | - Tìm kiếm trong phạm vi các bộ lọc đã chọn. Các luồng |
|                     |                         |   chấm điểm cho từng mã ảnh theo nội dung, chữ OCR và  |
|                     |                         |   metadata. Tổng hợp điểm để xếp hạng, ưu tiên ảnh phù |
|                     |                         |   hợp nhiều tiêu chí hơn.                              |
|                     |                         |                                                        |
|                     |                         | - Với tìm theo nội dung, chỉ giữ ảnh đạt ngưỡng phù    |
|                     |                         |   hợp được xác định qua kiểm thử.                      |
|                     |                         |                                                        |
|                     |                         | - Khi tìm theo nội dung hoặc chữ, xếp ảnh theo điểm    |
|                     |                         |   tổng hợp từ cao xuống thấp.                          |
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
| Tương tác với tác   | 1\. Truy vấn thư viện   | Người dùng nhập yêu cầu tìm ảnh hoặc xem thông tin     |
| nhân thông minh     | bằng ngôn ngữ tự nhiên  | ảnh, album bằng tiếng Việt.                            |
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
|                     | kiếm                    | thực hiện qua tác nhân thông minh.                     |
|                     |                         |                                                        |
|                     |                         | - Lưu câu yêu cầu, điều kiện đã hiểu, thời điểm và     |
|                     |                         |   trạng thái tìm kiếm theo tài khoản. Mỗi lượt có mã   |
|                     |                         |   truy vấn riêng.                                      |
|                     |                         |                                                        |
|                     |                         | - Lưu danh sách mã ảnh kết quả theo từng truy vấn, giữ |
|                     |                         |   thứ tự hiển thị và số lượng kết quả đã trả. Không    |
|                     |                         |   sao chép tệp ảnh hoặc lưu URL có thời hạn.           |
|                     |                         |                                                        |
|                     |                         | - Mỗi tài khoản lưu tối đa 10 lượt tìm gần nhất. Giới  |
|                     |                         |   hạn tính theo lượt tìm, không theo số ảnh trong kết  |
|                     |                         |   quả.                                                 |
|                     |                         |                                                        |
|                     |                         | - Khi lưu lượt mới vượt giới hạn, tự xóa mục cũ nhất   |
|                     |                         |   cùng danh sách kết quả lịch sử tương ứng. Chỉ loại   |
|                     |                         |   mục cũ khi lưu lượt mới thành công. Không xóa ảnh    |
|                     |                         |   hoặc album trong thư viện.                           |
|                     |                         |                                                        |
|                     |                         | - Lượt tìm không có kết quả vẫn được lưu. Xem lại hoặc |
|                     |                         |   thử lưu lại cùng mã không tạo lượt mới và không thay |
|                     |                         |   đổi thứ tự lịch sử.                                  |
|                     |                         |                                                        |
|                     |                         | - Hiển thị lịch sử từ mới đến cũ. Mở một mục để xem    |
|                     |                         |   câu yêu cầu, điều kiện, thời điểm, trạng thái và     |
|                     |                         |   danh sách ảnh kết quả theo thứ tự đã lưu.            |
|                     |                         |                                                        |
|                     |                         | - Xem lịch sử không tự chạy lại tìm kiếm. Backend kiểm |
|                     |                         |   tra quyền và cấp URL mới cho ảnh còn được phép xem.  |
|                     |                         |   Cho mở ảnh để xem chi tiết.                          |
|                     |                         |                                                        |
|                     |                         | - Ảnh đã xóa hoặc không còn quyền truy cập được đánh   |
|                     |                         |   dấu “Ảnh không còn khả dụng”. Không thay bằng ảnh    |
|                     |                         |   khác hoặc tự tìm lại để bù kết quả.                  |
|                     |                         |                                                        |
|                     |                         | - Cho sửa điều kiện hoặc tìm lại bằng điều kiện đã     |
|                     |                         |   lưu. Tìm lại sử dụng dữ liệu thư viện hiện tại, tạo  |
|                     |                         |   mã truy vấn mới và lưu kết quả riêng. Không ghi đè   |
|                     |                         |   yêu cầu hoặc kết quả của lượt cũ.                    |
|                     |                         |                                                        |
|                     |                         | - Cho xóa từng mục hoặc toàn bộ lịch sử sau khi xác    |
|                     |                         |   nhận. Xóa câu yêu cầu, điều kiện và danh sách kết    |
|                     |                         |   quả đã lưu của các lượt tìm được chọn. Không xóa tệp |
|                     |                         |   ảnh hoặc album trong thư viện.                       |
|                     |                         |                                                        |
|                     |                         | - Không tự đưa lịch sử vào ngữ cảnh của yêu cầu mới.   |
|                     |                         |                                                        |
|                     |                         | - Nếu lưu lịch sử thất bại, vẫn hiển thị kết quả tìm   |
|                     |                         |   kiếm và báo “Chưa lưu được lịch sử tìm kiếm”. Cho    |
|                     |                         |   thử lưu lại bằng cùng mã truy vấn, không chạy lại    |
|                     |                         |   tìm kiếm hoặc tạo bản ghi trùng.                     |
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

#### 4.2.17. Tìm kiếm hình ảnh trực tiếp

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U017                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Tìm kiếm hình ảnh trực tiếp                                          |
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
|                          | 3. Backend xác thực, kiểm tra đầu vào, giới hạn gửi và mã yêu cầu.   |
|                          | Ứng dụng hiển thị đang tìm khi yêu cầu được tiếp nhận.               |
|                          |                                                                      |
|                          | 4. Với tìm nội dung, hệ thống dịch mô tả sang tiếng Anh, kiểm tra    |
|                          | giới hạn token rồi tạo embedding bằng PE-Core-L14-336. Tìm trong dữ  |
|                          | liệu đã xử lý thành công của tài khoản hiện tại. Tìm chữ OCR và lọc  |
|                          | metadata sử dụng dữ liệu gốc, không qua bước dịch.                   |
|                          |                                                                      |
|                          | 5. Hệ thống chấm điểm cho từng mã ảnh qua các luồng tìm kiếm và tổng |
|                          | hợp điểm để xếp hạng. Ưu tiên ảnh phù hợp nhiều tiêu chí hơn, trong  |
|                          | phạm vi các bộ lọc đã chọn.                                          |
|                          |                                                                      |
|                          | 6. Ứng dụng hiển thị ảnh thu nhỏ, tên và điều kiện đang áp dụng.     |
|                          | Người dùng mở chi tiết hoặc sửa điều kiện để tìm lại.                |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản phụ             | **3a. Thiếu điều kiện:** báo “Vui lòng nhập nội dung tìm kiếm hoặc   |
|                          | chọn bộ lọc”. Quay lại bước 2.                                       |
|                          |                                                                      |
|                          | **3b. Khoảng ngày sai:** báo ngày bắt đầu sau ngày kết thúc. Giữ đầu |
|                          | vào và quay lại bước 2.                                              |
|                          |                                                                      |
|                          | **3c. Vượt giới hạn gửi:** trả HTTP 429 và báo “Bạn tìm kiếm quá     |
|                          | nhanh. Vui lòng thử lại sau {số giây} giây”. Giữ đầu vào, không tạo  |
|                          | tác vụ tìm kiếm hoặc truy vấn lịch sử cho lượt bị chặn.              |
|                          |                                                                      |
|                          | **3d. Đang xử lý hoặc gửi trùng:** thông báo yêu cầu đang chạy. Gửi  |
|                          | lại cùng mã thì trả trạng thái hoặc kết quả đã có, không chạy tìm    |
|                          | kiếm lần thứ hai.                                                    |
|                          |                                                                      |
|                          | **4a. Còn ảnh chưa xử lý:** báo kết quả chỉ dựa trên phần dữ liệu    |
|                          | sẵn sàng. Cho tìm lại khi xử lý xong.                                |
|                          |                                                                      |
|                          | **4b. Lỗi hoặc mất kết nối:** báo chưa hoàn tất. Giữ điều kiện và    |
|                          | cho thử lại từ bước 3. Một nguồn lỗi thì báo chưa đầy đủ.            |
|                          |                                                                      |
|                          | **4c. Dịch hoặc tạo embedding lỗi:** báo “Chưa xử lý được mô tả tìm  |
|                          | kiếm”. Giữ đầu vào và cho thử lại, không báo kết quả rỗng.           |
|                          |                                                                      |
|                          | **4d. Mô tả vượt 32 token sau dịch:** báo “Mô tả tìm kiếm quá dài.   |
|                          | Vui lòng rút gọn”. Quay lại bước 2, không tự cắt điều kiện.          |
|                          |                                                                      |
|                          | **5a. Không có ảnh phù hợp:** báo “Không tìm thấy ảnh phù hợp”.      |
|                          | Không tự bỏ bộ lọc. Người dùng có thể sửa điều kiện tại bước 2.      |
|                          |                                                                      |
|                          | **6a. Ảnh không còn khả dụng:** báo khi mở chi tiết và loại ảnh khỏi |
|                          | danh sách hiện tại.                                                  |
|                          |                                                                      |
|                          | **6b. Có lượt tìm mới:** phản hồi cũ không ghi đè kết quả mới.       |
+--------------------------+----------------------------------------------------------------------+
| Ràng buộc phi chức năng  | - Bảo mật và quyền riêng tư: chỉ trả ảnh của tài khoản hiện tại.     |
|                          |   Kiểm tra quyền khi mở chi tiết hoặc cấp lại đường dẫn.             |
|                          |                                                                      |
|                          | - Chất lượng tìm kiếm: ảnh và truy vấn dùng cùng checkpoint PE Core, |
|                          |   vector 1.024 chiều. Mọi ảnh phải thỏa các bộ lọc đã chọn.          |
|                          |                                                                      |
|                          | - Thứ tự kết quả: khi tìm theo nội dung hoặc chữ, xếp theo điểm tổng |
|                          |   hợp từ các luồng. Khi chỉ dùng bộ lọc, xếp mới đến cũ theo loại    |
|                          |   thời gian đã chọn. Chỉ lọc địa điểm thì dùng thời gian tải lên.    |
|                          |                                                                      |
|                          | - Kiểm soát tải: mức ban đầu là 10 yêu cầu mới/phút/tài khoản và tối |
|                          |   đa một yêu cầu tìm đang chạy. Kiểm tra tại Backend, áp dụng chung  |
|                          |   với tác nhân thông minh. Các mức được cấu hình sau kiểm thử.       |
|                          |                                                                      |
|                          | - Hiệu năng: báo trạng thái trong tối đa 1 giây. Tải ảnh thu nhỏ     |
|                          |   theo từng phần và không khóa giao diện.                            |
+--------------------------+----------------------------------------------------------------------+
:::

#### 4.2.18. Tìm kiếm ảnh bằng tác nhân thông minh

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U018                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Tìm kiếm ảnh bằng tác nhân thông minh                                |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Chuyển yêu cầu tiếng Việt thành điều kiện tìm ảnh trong một lượt độc |
|                          | lập. Lưu yêu cầu và danh sách ảnh kết quả vào lịch sử.               |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình tác nhân |
|                          | thông minh.                                                          |
+--------------------------+----------------------------------------------------------------------+
| Kết quả                  | Hiển thị điều kiện đã hiểu và kết quả tìm kiếm. Lưu lượt tìm cùng    |
|                          | danh sách ảnh kết quả nếu ghi lịch sử thành công.                    |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản chính           | 1. Người dùng gửi “Tìm ảnh đi biển ở Đà Nẵng năm 2026”. Backend xác  |
|                          | thực, kiểm tra giới hạn gửi và mã yêu cầu trước khi phân tích.       |
|                          |                                                                      |
|                          | 2. Hệ thống xác định nội dung, chữ cần tìm, thời gian và địa điểm.   |
|                          | Nếu nêu thời gian nhưng thiếu loại, mặc định là thời gian tải lên.   |
|                          |                                                                      |
|                          | 3. Ứng dụng hiển thị điều kiện đã hiểu. Backend kiểm tra tham số và  |
|                          | quyền truy cập.                                                      |
|                          |                                                                      |
|                          | 4. Hệ thống thực hiện phần tìm kiếm và tổng hợp kết quả của U017, sử |
|                          | dụng cùng mã yêu cầu đã tiếp nhận.                                   |
|                          |                                                                      |
|                          | 5. Ứng dụng hiển thị kết quả. Hệ thống lưu mã truy vấn, câu yêu cầu, |
|                          | điều kiện, thời điểm, trạng thái và danh sách mã ảnh theo thứ tự.    |
|                          | Nếu vượt 10 lượt lịch sử, chỉ loại mục cũ nhất khi lưu mới thành     |
|                          | công. Người dùng có thể sửa điều kiện rồi gửi lượt tìm mới.          |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản phụ             | **1a. Yêu cầu trống:** báo “Vui lòng nhập yêu cầu” và không gửi. Giữ |
|                          | màn hình nhập.                                                       |
|                          |                                                                      |
|                          | **1b. Vượt giới hạn, đang xử lý hoặc gửi trùng:** xử lý theo U017.   |
|                          | Kiểm tra trước bước phân tích. Lượt gọi nội bộ U017 không tính thành |
|                          | yêu cầu mới hoặc ghi lịch sử hai lần.                                |
|                          |                                                                      |
|                          | **2a. Điều kiện chưa rõ:** hiển thị trường bổ sung hoặc lựa chọn.    |
|                          | Người dùng hoàn thiện rồi tiếp tục từ bước 2.                        |
|                          |                                                                      |
|                          | **2b. Địa danh chưa hỗ trợ hoặc yêu cầu ngoài phạm vi:** báo giới    |
|                          | hạn. Cho sửa hoặc bỏ điều kiện tại bước 1.                           |
|                          |                                                                      |
|                          | **3a. Điều kiện không hợp lệ:** nêu trường cần sửa. Chưa gọi tìm     |
|                          | kiếm và quay lại bước 2.                                             |
|                          |                                                                      |
|                          | **4a. Dịch lỗi, mô tả quá dài hoặc tìm kiếm lỗi:** áp dụng nhánh     |
|                          | tương ứng của U017. Giữ yêu cầu và cho sửa hoặc thử lại.             |
|                          |                                                                      |
|                          | **4b. Không có kết quả hoặc kết quả chưa đầy đủ:** thông báo đúng    |
|                          | trạng thái và lưu lượt tìm tương ứng. Không tự nới điều kiện.        |
|                          |                                                                      |
|                          | **5a. Lưu lịch sử lỗi:** vẫn hiển thị kết quả và báo “Chưa lưu được  |
|                          | lịch sử tìm kiếm”. Cho thử lưu cùng mã, không chạy lại tìm kiếm hoặc |
|                          | xóa mục lịch sử cũ khi chưa lưu được lượt mới.                       |
+--------------------------+----------------------------------------------------------------------+
| Ràng buộc phi chức năng  | - Bảo mật và quyền riêng tư: chỉ phân tích dữ liệu cần cho yêu cầu   |
|                          |   hiện tại và chỉ truy vấn thư viện của tài khoản hiện tại.          |
|                          |                                                                      |
|                          | - Tính dễ sử dụng: hiển thị điều kiện đã hiểu. Mỗi yêu cầu xử lý độc |
|                          |   lập, không lấy lịch sử làm ngữ cảnh. Ngày tương đối tính tại lúc   |
|                          |   gửi theo múi giờ Việt Nam.                                         |
|                          |                                                                      |
|                          | - Toàn vẹn dữ liệu: mỗi lượt có mã truy vấn riêng. Lưu mã ảnh và thứ |
|                          |   tự kết quả, không sao chép tệp hoặc lưu URL có thời hạn. Thử lưu   |
|                          |   lại cùng lượt không tạo bản ghi trùng.                             |
|                          |                                                                      |
|                          | - Giới hạn lưu: tối đa 10 lượt gần nhất/tài khoản. Lượt không có kết |
|                          |   quả vẫn được lưu. Loại lịch sử cũ không xóa ảnh hoặc album.        |
|                          |                                                                      |
|                          | - Hiệu năng: báo đang xử lý trong tối đa 1 giây và giữ yêu cầu khi   |
|                          |   lỗi.                                                               |
+--------------------------+----------------------------------------------------------------------+
:::

#### 4.2.19. Tạo album từ ảnh tìm được bằng tác nhân thông minh

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U019                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Tạo album từ ảnh tìm được bằng tác nhân thông minh                   |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Tìm ảnh theo yêu cầu và tạo album từ danh sách đã được người dùng    |
|                          | duyệt.                                                               |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình tác nhân |
|                          | thông minh.                                                          |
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

#### 4.2.20. Quản lý lịch sử tìm kiếm bằng tác nhân thông minh

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U020                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Quản lý lịch sử tìm kiếm bằng tác nhân thông minh                    |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Xem yêu cầu và ảnh kết quả đã lưu, tìm lại hoặc xóa lịch sử tìm kiếm |
|                          | thực hiện qua tác nhân thông minh.                                   |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập và có kết nối Internet.                      |
+--------------------------+----------------------------------------------------------------------+
| Kết quả                  | Hiển thị lịch sử cùng ảnh kết quả, tạo lượt tìm mới hoặc xóa đúng    |
|                          | lịch sử đã xác nhận. Không thay đổi ảnh và album trong thư viện.     |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản chính           | 1. Người dùng mở Lịch sử tìm kiếm.                                   |
|                          |                                                                      |
|                          | 2. Ứng dụng tải tối đa 10 lượt gần nhất của tài khoản hiện tại, xếp  |
|                          | từ mới đến cũ theo thời điểm tìm.                                    |
|                          |                                                                      |
|                          | 3. Người dùng chọn mục “Tìm ảnh đi biển năm 2026”. Ứng dụng hiển thị |
|                          | câu yêu cầu, điều kiện, thời điểm, trạng thái và danh sách ảnh kết   |
|                          | quả theo thứ tự đã lưu. Backend kiểm tra quyền và cấp URL mới cho    |
|                          | ảnh còn khả dụng. Việc xem lịch sử không chạy lại tìm kiếm.          |
|                          |                                                                      |
|                          | 4. Người dùng chọn Tìm lại, kiểm tra và sửa điều kiện nếu cần rồi    |
|                          | gửi.                                                                 |
|                          |                                                                      |
|                          | 5. Hệ thống tìm trên thư viện hiện tại theo U018. Tạo mã truy vấn    |
|                          | mới và lưu kết quả riêng, không ghi đè lượt cũ. Nếu vượt giới hạn,   |
|                          | chỉ loại mục cũ nhất sau khi lưu lượt mới thành công.                |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản phụ             | **2a. Chưa có lịch sử:** báo “Bạn chưa có lịch sử tìm kiếm”. Cho mở  |
|                          | màn hình tác nhân thông minh.                                        |
|                          |                                                                      |
|                          | **2b. Không tải được danh sách:** báo lỗi, không xem là lịch sử      |
|                          | trống. Cho thử lại bước 2.                                           |
|                          |                                                                      |
|                          | **3a. Không tải được chi tiết:** báo lỗi và cho thử lại. Không tự    |
|                          | chạy tìm kiếm để thay kết quả đã lưu.                                |
|                          |                                                                      |
|                          | **3b. Mục đã xóa hoặc bị loại do giới hạn lưu:** báo “Lượt tìm này   |
|                          | không còn trong lịch sử” và tải lại danh sách.                       |
|                          |                                                                      |
|                          | **3c. Ảnh đã xóa hoặc mất quyền:** đánh dấu “Ảnh không còn khả       |
|                          | dụng”, không cấp URL hoặc thay bằng ảnh khác. Giữ thông tin lượt tìm |
|                          | và cho người dùng chủ động chọn Tìm lại.                             |
|                          |                                                                      |
|                          | **3d. Lượt tìm không có ảnh hoặc chỉ có kết quả một phần:** hiển thị |
|                          | đúng trạng thái và phần kết quả đã lưu. Không báo như lỗi tải.       |
|                          |                                                                      |
|                          | **3e. Xóa một mục hoặc toàn bộ:** hiển thị phạm vi và yêu cầu xác    |
|                          | nhận. Xác nhận thì xóa yêu cầu, điều kiện và danh sách kết quả lịch  |
|                          | sử tương ứng. Hủy thì giữ nguyên. Mục mới phát sinh ngoài phạm vi đã |
|                          | xác nhận không bị xóa.                                               |
|                          |                                                                      |
|                          | **3f. Xóa gặp gián đoạn:** kiểm tra trạng thái trước khi thử lại.    |
|                          | Tải lại danh sách khi đã xác định kết quả.                           |
|                          |                                                                      |
|                          | **5a. Thư viện đã thay đổi:** trả kết quả hiện tại, có thể khác kết  |
|                          | quả lịch sử. Không khôi phục ảnh đã xóa hoặc tự thực hiện lại thao   |
|                          | tác quản lý ảnh từ yêu cầu cũ.                                       |
|                          |                                                                      |
|                          | **5b. Vượt giới hạn gửi hoặc lỗi lưu:** áp dụng nhánh tương ứng của  |
|                          | U018. Không tạo lượt trùng khi thử lưu lại cùng mã truy vấn.         |
+--------------------------+----------------------------------------------------------------------+
| Ràng buộc phi chức năng  | - Bảo mật và quyền riêng tư: chỉ xem, tìm lại và xóa lịch sử của tài |
|                          |   khoản hiện tại. Không dùng lịch sử làm ngữ cảnh tự động.           |
|                          |                                                                      |
|                          | - Giới hạn lưu: tối đa 10 lượt gần nhất/tài khoản. Xem lại hoặc thử  |
|                          |   lưu lại cùng mã không thay đổi thứ tự lịch sử.                     |
|                          |                                                                      |
|                          | - Toàn vẹn dữ liệu: lưu yêu cầu, điều kiện, trạng thái và danh sách  |
|                          |   mã ảnh theo thứ tự trong PostgreSQL. Không nhân bản tệp ảnh hoặc   |
|                          |   lưu URL có thời hạn.                                               |
|                          |                                                                      |
|                          | - Nhất quán kết quả: xem lại dùng danh sách đã lưu. Tìm lại dùng thư |
|                          |   viện hiện tại và tạo lượt mới. Lọc thời gian dùng khoảng ngày đã   |
|                          |   lưu, trừ khi người dùng sửa điều kiện.                             |
|                          |                                                                      |
|                          | - An toàn dữ liệu: xóa hoặc tự loại lịch sử không xóa ảnh, album     |
|                          |   hoặc hủy tác vụ đang thực hiện.                                    |
|                          |                                                                      |
|                          | - Tính dễ sử dụng: phân biệt lịch sử trống, lỗi tải, kết quả chưa    |
|                          |   đầy đủ và ảnh không còn khả dụng.                                  |
+--------------------------+----------------------------------------------------------------------+
:::

#### 4.2.21. Xem thông tin ảnh hoặc album bằng tác nhân thông minh

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U021                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Xem thông tin ảnh hoặc album bằng tác nhân thông minh                |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Đọc thông tin hiện có của một ảnh hoặc album được xác định trong yêu |
|                          | cầu.                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình tác nhân |
|                          | thông minh.                                                          |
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

#### 4.2.22. Tạo album rỗng bằng tác nhân thông minh

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U022                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Tạo album rỗng bằng tác nhân thông minh                              |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Tạo album chưa chứa ảnh với tên đã xác nhận.                         |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình tác nhân |
|                          | thông minh.                                                          |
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

#### 4.2.23. Đổi tên ảnh hoặc album bằng tác nhân thông minh

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U023                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Đổi tên ảnh hoặc album bằng tác nhân thông minh                      |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Đổi tên một ảnh hoặc album sau khi xem và xác nhận đề xuất.          |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình tác nhân |
|                          | thông minh.                                                          |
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

#### 4.2.24. Thêm hoặc loại ảnh khỏi album bằng tác nhân thông minh

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U024                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Thêm hoặc loại ảnh khỏi album bằng tác nhân thông minh               |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Cập nhật thành viên album theo danh sách ảnh đã xác nhận.            |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình tác nhân |
|                          | thông minh.                                                          |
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

#### 4.2.25. Xóa ảnh hoặc album bằng tác nhân thông minh

::: {.usecase}
+--------------------------+----------------------------------------------------------------------+
| Use case ID              | U025                                                                 |
+--------------------------+----------------------------------------------------------------------+
| Tên Use Case             | Xóa ảnh hoặc album bằng tác nhân thông minh                          |
+--------------------------+----------------------------------------------------------------------+
| Tóm tắt                  | Xóa đúng đối tượng và phạm vi người dùng đã xem, xác nhận.           |
+--------------------------+----------------------------------------------------------------------+
| Tác nhân                 | Người dùng                                                           |
+--------------------------+----------------------------------------------------------------------+
| Điều kiện tiên quyết     | Người dùng đã đăng nhập, có kết nối Internet và mở màn hình tác nhân |
|                          | thông minh.                                                          |
+--------------------------+----------------------------------------------------------------------+
| Kết quả                  | Xóa album vẫn giữ ảnh gốc. Xóa ảnh loại ảnh khỏi thư viện, các album |
|                          | và tìm kiếm. Báo rõ phần đã xóa và phần chưa hoàn tất.               |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản chính           | 1. Người dùng gửi “Xóa album Hè 2026”.                               |
|                          |                                                                      |
|                          | 2. Hệ thống xác định đối tượng và phạm vi xóa.                       |
|                          |                                                                      |
|                          | 3. Ứng dụng hiển thị đối tượng, số ảnh ảnh hưởng và hậu quả. Nêu rõ  |
|                          | xóa album vẫn giữ ảnh gốc, xóa ảnh khỏi thư viện thì không thể khôi  |
|                          | phục qua ứng dụng.                                                   |
|                          |                                                                      |
|                          | 4. Người dùng kiểm tra rồi xác nhận đề xuất hiện tại.                |
|                          |                                                                      |
|                          | 5. Backend kiểm tra lại quyền và dữ liệu rồi thực hiện xóa, cập nhật |
|                          | trạng thái.                                                          |
|                          |                                                                      |
|                          | 6. Ứng dụng thông báo đối tượng đã xóa và phần chưa hoàn tất nếu có. |
+--------------------------+----------------------------------------------------------------------+
| Kịch bản phụ             | **2a. Yêu cầu bỏ ảnh chưa rõ:** hỏi người dùng muốn loại ảnh khỏi    |
|                          | album hay xóa ảnh khỏi thư viện. Chỉ lập đề xuất sau khi làm rõ. Nếu |
|                          | chỉ loại khỏi album, chuyển U024.                                    |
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
|                          | **5b. Xóa chưa hoàn tất:** thông báo đối tượng đã xóa và phần chưa   |
|                          | hoàn tất. Ảnh đã được hệ thống ghi nhận xóa không được xem hoặc tìm  |
|                          | kiếm. Khi thử lại, chỉ xử lý phần chưa hoàn tất sau khi kiểm tra lại |
|                          | quyền và phạm vi.                                                    |
|                          |                                                                      |
|                          | **5c. Mất mạng, chưa rõ kết quả:** tra cứu trạng thái trước khi cho  |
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
|                          | ảnh qua ứng dụng, phân biệt đã xóa với xóa chưa hoàn tất.            |
+--------------------------+----------------------------------------------------------------------+
:::

## 5. Bản mẫu (Prototype)

*Nhóm sinh viên trình bày hình vẽ prototype, wireframe của phần mềm ở mục này, có thể sử dụng các công cụ Pencil, Axure RP, Balsamiq Mockups, ... để thực hiện.*

[Hình prototype, wireframe]


<!-- Khi bổ sung nhiều hình, nhóm theo chức năng và ghi tên hoặc Use Case liên quan.
     Chưa cần mã màn hình riêng. -->
