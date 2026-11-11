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
| Truy vấn hình ảnh   | 1\. Tìm kiếm ảnh bằng   | Người dùng có thể tìm ảnh trong thư viện của mình bằng |
|                     | mô tả                   | cách mô tả những gì còn nhớ, chọn bộ lọc hoặc kết hợp  |
|                     |                         | cả hai. Chẳng hạn, người dùng có thể nhập “ảnh có      |
|                     |                         | người mặc áo đỏ”. Nếu chỉ nhớ ảnh được chụp vào tháng  |
|                     |                         | nào, người dùng có thể lọc theo thời gian chụp.        |
|                     |                         |                                                        |
|                     |                         | - Sau khi đăng nhập, người dùng mở màn hình tìm kiếm,  |
|                     |                         |   nhập mô tả bằng tiếng Việt rồi nhấn **Tìm kiếm**. Mô |
|                     |                         |   tả có thể đề cập đến đồ vật, khung cảnh hoặc đặc     |
|                     |                         |   điểm nhìn thấy trong ảnh.                            |
|                     |                         | - Nếu ô mô tả trống hoặc chỉ có khoảng trắng, người    |
|                     |                         |   dùng vẫn có thể tìm bằng bộ lọc đã chọn. Nếu cả mô   |
|                     |                         |   tả lẫn bộ lọc đều trống, ứng dụng nhắc “Bạn hãy nhập |
|                     |                         |   mô tả hoặc chọn bộ lọc để tìm ảnh.”                  |
|                     |                         | - Trong lúc chờ kết quả, ứng dụng hiển thị trạng thái  |
|                     |                         |   đang tìm.                                            |
|                     +-------------------------+--------------------------------------------------------+
|                     | 2\. Lọc ảnh theo thời   | - Người dùng chọn **Thời gian chụp** hoặc **Thời gian  |
|                     | gian                    |   tải lên**, sau đó chọn **Từ ngày** và **Đến ngày**.  |
|                     |                         |   Khoảng lọc tính cả ngày đầu và ngày cuối. Để tìm ảnh |
|                     |                         |   trong một ngày, người dùng chọn cùng ngày ở hai ô.   |
|                     |                         | - Người dùng có thể chọn nhanh **Hôm nay**, **Tháng    |
|                     |                         |   này** hoặc **Năm nay**. Ứng dụng điền sẵn khoảng     |
|                     |                         |   ngày vào hai ô để người dùng kiểm tra hoặc chỉnh lại |
|                     |                         |   trước khi nhấn **Áp dụng**.                          |
|                     |                         | - Ứng dụng dùng múi giờ Việt Nam để tính khoảng ngày.  |
|                     |                         |   Quy tắc này áp dụng cả trên màn hình tìm kiếm và     |
|                     |                         |   trong hội thoại.                                     |
|                     |                         | - Người dùng nhấn **Áp dụng** để tìm theo khoảng ngày  |
|                     |                         |   vừa chọn. Nếu ngày bắt đầu sau ngày kết thúc, ứng    |
|                     |                         |   dụng chỉ rõ lỗi để người dùng sửa và giữ nguyên bộ   |
|                     |                         |   lọc đang áp dụng.                                    |
|                     |                         | - Thời gian chụp lấy từ thông tin đi kèm ảnh, còn thời |
|                     |                         |   gian tải lên do hệ thống ghi nhận. Ảnh thiếu ngày    |
|                     |                         |   chụp bị loại khỏi kết quả lọc theo ngày chụp. Ảnh đó |
|                     |                         |   vẫn có thể xuất hiện khi lọc theo ngày tải lên nếu   |
|                     |                         |   đáp ứng điều kiện.                                   |
|                     |                         | - Ví dụ, ảnh chụp ngày 20/12/2025 và tải lên ngày      |
|                     |                         |   03/01/2026 thỏa bộ lọc theo ngày tải lên trong tháng |
|                     |                         |   01/2026. Khi chuyển sang lọc theo ngày chụp trong    |
|                     |                         |   cùng tháng, ảnh đó nằm ngoài khoảng lọc.             |
|                     +-------------------------+--------------------------------------------------------+
|                     | 3\. Lọc ảnh theo địa    | - Người dùng chọn một tỉnh hoặc thành phố tại Việt Nam |
|                     | điểm                    |   từ danh sách được hỗ trợ. Có thể gõ tên để tìm nhanh |
|                     |                         |   trong danh sách.                                     |
|                     |                         | - Hệ thống đối chiếu địa điểm đã chọn với thông tin vị |
|                     |                         |   trí đi kèm ảnh. Nếu ảnh thiếu vị trí hoặc vị trí     |
|                     |                         |   chưa đối chiếu được với tỉnh, thành phố trong danh   |
|                     |                         |   sách, ảnh sẽ không xuất hiện khi áp dụng bộ lọc địa  |
|                     |                         |   điểm.                                                |
|                     |                         | - Khi có nhiều bộ lọc, ảnh phải đáp ứng tất cả điều    |
|                     |                         |   kiện đã chọn. Ví dụ, với mô tả “đi biển”, địa điểm   |
|                     |                         |   Đà Nẵng và thời gian chụp trong năm 2026, hệ thống   |
|                     |                         |   tìm theo nội dung trong những ảnh đáp ứng cả bộ lọc  |
|                     |                         |   địa điểm lẫn thời gian.                              |
|                     +-------------------------+--------------------------------------------------------+
|                     | 4\. Hiển thị và xem kết | - Ứng dụng hiển thị kết quả dưới dạng lưới ảnh thu nhỏ |
|                     | quả                     |   kèm tên. Người dùng có thể chạm vào ảnh để mở màn    |
|                     |                         |   hình xem chi tiết của thư viện.                      |
|                     |                         | - Khi tìm theo mô tả, hệ thống chỉ hiển thị ảnh đạt    |
|                     |                         |   mức phù hợp tối thiểu và đưa ảnh phù hợp hơn lên     |
|                     |                         |   trước. Nhóm xác định mức này bằng bộ ảnh và câu truy |
|                     |                         |   vấn tiếng Việt. Nếu không có ảnh đạt mức tối thiểu,  |
|                     |                         |   ứng dụng báo không tìm thấy ảnh theo điều kiện hiện  |
|                     |                         |   tại.                                                 |
|                     |                         | - Ảnh mới tải lên còn đang xử lý có thể xuất hiện khi  |
|                     |                         |   người dùng chỉ lọc theo thời gian hoặc địa điểm, nếu |
|                     |                         |   thông tin tương ứng đã có. Khi truy vấn có mô tả, hệ |
|                     |                         |   thống chỉ xét ảnh sau khi xử lý xong nội dung.       |
|                     |                         | - Khi chỉ dùng bộ lọc, ứng dụng xếp ảnh từ mới đến cũ  |
|                     |                         |   theo loại thời gian đã chọn. Nếu chỉ lọc theo địa    |
|                     |                         |   điểm, ứng dụng xếp theo thời gian tải lên.           |
|                     |                         | - Mô tả và các bộ lọc đang áp dụng được hiển thị cùng  |
|                     |                         |   kết quả để người dùng kiểm tra.                      |
|                     +-------------------------+--------------------------------------------------------+
|                     | 5\. Điều chỉnh và thực  | - Người dùng có thể sửa mô tả, thay đổi hoặc bỏ từng   |
|                     | hiện lại tìm kiếm       |   bộ lọc rồi tìm lại. Khi bỏ một bộ lọc, ứng dụng giữ  |
|                     |                         |   mô tả và các bộ lọc còn lại. Nếu bỏ bộ lọc cuối cùng |
|                     |                         |   trong khi ô mô tả đang trống, ứng dụng nhắc người    |
|                     |                         |   dùng nhập mô tả hoặc chọn bộ lọc trước khi tìm lại.  |
|                     |                         | - Nếu truy vấn hoàn tất mà không có ảnh phù hợp, ứng   |
|                     |                         |   dụng báo không tìm thấy ảnh theo điều kiện hiện tại. |
|                     |                         |   Người dùng có thể chỉnh lại mô tả hoặc bộ lọc.       |
|                     |                         | - Nếu mất kết nối hoặc xảy ra lỗi xử lý, ứng dụng báo  |
|                     |                         |   lần tìm kiếm chưa hoàn tất, giữ lại các điều kiện đã |
|                     |                         |   nhập và cho phép thử lại.                            |
|                     |                         | - Nếu người dùng gửi yêu cầu mới trong lúc yêu cầu     |
|                     |                         |   trước còn đang xử lý, kết quả đến muộn của yêu cầu   |
|                     |                         |   trước sẽ không ghi đè kết quả của yêu cầu mới.       |
+---------------------+-------------------------+--------------------------------------------------------+
| Tương tác với tác   | 1\. Gửi yêu cầu và nhận | Tác nhân giúp người dùng tìm kiếm, xem thông tin và    |
| nhân thông minh     | phản hồi                | quản lý ảnh hoặc album qua hội thoại. Tác nhân chỉ sử  |
|                     |                         | dụng các chức năng ứng dụng hỗ trợ và chỉ làm việc với |
|                     |                         | dữ liệu của tài khoản đang đăng nhập.                  |
|                     |                         |                                                        |
|                     |                         | - Người dùng nhập yêu cầu bằng ngôn ngữ tự nhiên trên  |
|                     |                         |   màn hình hội thoại. Ứng dụng chỉ cho gửi khi tin     |
|                     |                         |   nhắn có nội dung ngoài khoảng trắng.                 |
|                     |                         | - Khi gửi thành công, ứng dụng hiển thị tin nhắn và    |
|                     |                         |   trạng thái đang xử lý. Tùy yêu cầu, người dùng có    |
|                     |                         |   thể nhận được thông tin, danh sách ảnh, câu hỏi bổ   |
|                     |                         |   sung hoặc đề xuất thao tác.                          |
|                     |                         | - Nếu tin nhắn chưa gửi được, ứng dụng giữ lại nội     |
|                     |                         |   dung và cho phép người dùng thử gửi lại khi có mạng. |
|                     |                         |   Nếu chưa rõ hệ thống đã nhận tin hay chưa, ứng dụng  |
|                     |                         |   kiểm tra trạng thái của lần gửi trước để tránh gửi   |
|                     |                         |   trùng.                                               |
|                     |                         | - Nếu yêu cầu nằm ngoài phạm vi hỗ trợ, tác nhân giải  |
|                     |                         |   thích giới hạn. Ví dụ, với yêu cầu “xóa người đứng   |
|                     |                         |   phía sau trong ảnh”, tác nhân báo rằng ứng dụng chưa |
|                     |                         |   hỗ trợ chỉnh sửa nội dung ảnh.                       |
|                     +-------------------------+--------------------------------------------------------+
|                     | 2\. Tìm kiếm và điều    | - Tác nhân xác định nội dung cần tìm và các bộ lọc từ  |
|                     | chỉnh yêu cầu qua hội   |   câu chat, rồi dùng chức năng truy vấn hình ảnh. Ứng  |
|                     | thoại                   |   dụng hiển thị các điều kiện mà tác nhân đã hiểu để   |
|                     |                         |   người dùng kiểm tra.                                 |
|                     |                         | - Khi người dùng nêu ngày hoặc khoảng thời gian nhưng  |
|                     |                         |   chưa nói rõ loại, tác nhân mặc định dùng thời gian   |
|                     |                         |   tải ảnh lên. Ví dụ, “tìm ảnh đi biển năm 2026” được  |
|                     |                         |   hiểu là tìm ảnh đi biển đã tải lên trong năm 2026.   |
|                     |                         |   Nếu người dùng nói “ảnh chụp năm 2026”, tác nhân lọc |
|                     |                         |   theo thời gian chụp. Nếu câu chat không nhắc đến     |
|                     |                         |   thời gian và lượt tìm hiện tại chưa có bộ lọc thời   |
|                     |                         |   gian, tác nhân tìm theo các điều kiện còn lại. Nếu   |
|                     |                         |   chưa xác định được khoảng ngày từ lời nhắn và ngữ    |
|                     |                         |   cảnh, tác nhân hỏi lại. Các cụm như “hôm qua” được   |
|                     |                         |   hiểu theo múi giờ Việt Nam. Ví dụ, “ảnh tải lên hôm  |
|                     |                         |   qua” là ảnh được tải lên trong ngày liền trước theo  |
|                     |                         |   giờ Việt Nam.                                        |
|                     |                         | - Địa danh cụ thể thuộc phạm vi hỗ trợ được dùng để    |
|                     |                         |   lọc theo thông tin vị trí của ảnh. Những cụm mô tả   |
|                     |                         |   khung cảnh như “bãi biển” hoặc “hồ bơi” được dùng để |
|                     |                         |   tìm theo nội dung ảnh. Nếu chưa rõ người dùng đang   |
|                     |                         |   nói tới địa danh nào, tác nhân hỏi lại. Nếu đã hiểu  |
|                     |                         |   địa danh nhưng hệ thống chưa hỗ trợ, tác nhân báo    |
|                     |                         |   giới hạn.                                            |
|                     |                         | - Trong cùng cuộc trò chuyện, người dùng có thể thêm,  |
|                     |                         |   sửa hoặc bỏ điều kiện của lượt tìm trước. Ví dụ, sau |
|                     |                         |   câu “Tìm ảnh đi biển năm 2026”, câu “Đổi sang năm    |
|                     |                         |   2025” giữ lại mô tả “đi biển” và chỉ đổi năm tải     |
|                     |                         |   lên. Với yêu cầu tìm mới, tác nhân chỉ dùng lại điều |
|                     |                         |   kiện cũ khi người dùng yêu cầu. Nếu chưa rõ người    |
|                     |                         |   dùng muốn tìm mới hay sửa lượt trước, tác nhân hỏi   |
|                     |                         |   lại. Mỗi cuộc trò chuyện mới có ngữ cảnh tìm kiếm    |
|                     |                         |   riêng.                                               |
|                     |                         | - Nếu truy vấn có bộ lọc địa điểm đã hoàn tất mà không |
|                     |                         |   có ảnh đáp ứng các điều kiện, tác nhân báo không tìm |
|                     |                         |   thấy ảnh và đưa ra lựa chọn **Tìm gần đúng**. Tác    |
|                     |                         |   nhân cho người dùng xem mô tả tìm kiếm có nhắc đến   |
|                     |                         |   địa danh và các điều kiện sẽ giữ lại. Sau khi người  |
|                     |                         |   dùng đồng ý, hệ thống bỏ bộ lọc địa điểm rồi tìm     |
|                     |                         |   lại. Kết quả được ghi rõ là chưa xác minh địa điểm   |
|                     |                         |   bằng thông tin vị trí của ảnh.                       |
|                     +-------------------------+--------------------------------------------------------+
|                     | 3\. Hỏi lại khi yêu cầu | - Tác nhân hỏi đúng thông tin còn thiếu. Ví dụ, với    |
|                     | chưa rõ                 |   câu “Đổi tên album Du lịch”, tác nhân hỏi người dùng |
|                     |                         |   muốn đặt tên mới là gì.                              |
|                     |                         | - Với thao tác cần xác định một ảnh hoặc album cụ thể, |
|                     |                         |   nếu có nhiều đối tượng phù hợp, tác nhân hiển thị    |
|                     |                         |   các lựa chọn để người dùng chọn. Nếu không tìm thấy  |
|                     |                         |   đối tượng, tác nhân báo kết quả để người dùng có thể |
|                     |                         |   sửa yêu cầu.                                         |
|                     |                         | - Thời gian và địa điểm là điều kiện tùy chọn khi tìm  |
|                     |                         |   ảnh. Tác nhân chỉ hỏi thêm khi cần hiểu đúng yêu     |
|                     |                         |   cầu. Nếu đã tìm xong mà không có ảnh, tác nhân báo   |
|                     |                         |   kết quả theo các điều kiện hiện tại.                 |
|                     +-------------------------+--------------------------------------------------------+
|                     | 4\. Xem và xác nhận đề  | - Với yêu cầu tìm ảnh hoặc xem thông tin, tác nhân trả |
|                     | xuất                    |   kết quả sau khi đã hiểu yêu cầu và hệ thống đã kiểm  |
|                     |                         |   tra quyền truy cập.                                  |
|                     |                         | - Trước khi tạo, đổi tên, thêm, loại hoặc xóa dữ liệu, |
|                     |                         |   tác nhân hiển thị đề xuất để người dùng kiểm tra. Đề |
|                     |                         |   xuất cho biết thao tác sẽ thực hiện, ảnh hoặc album  |
|                     |                         |   nào bị ảnh hưởng và nội dung sẽ thay đổi. Với thao   |
|                     |                         |   tác xóa, tác nhân nói rõ ảnh gốc có còn trong thư    |
|                     |                         |   viện hay không.                                      |
|                     |                         | - Nếu người dùng sửa tên, đổi album đích hoặc thay     |
|                     |                         |   danh sách ảnh, ứng dụng cập nhật đề xuất. Nút **Xác  |
|                     |                         |   nhận** chỉ áp dụng cho nội dung đang hiển thị. Nếu   |
|                     |                         |   người dùng bấm **Hủy** khi đề xuất còn chờ xác nhận, |
|                     |                         |   ứng dụng đóng đề xuất và giữ nguyên dữ liệu.         |
|                     |                         | - Sau khi người dùng xác nhận, hệ thống kiểm tra lại   |
|                     |                         |   quyền truy cập và tình trạng của ảnh, album trước    |
|                     |                         |   khi thực hiện. Nếu thay đổi khiến hệ thống phải dùng |
|                     |                         |   một danh sách ảnh, tên hoặc đối tượng khác với nội   |
|                     |                         |   dung đã duyệt, tác nhân hiển thị phương án mới và    |
|                     |                         |   chờ xác nhận lại. Ví dụ, nếu một trong tám ảnh đã    |
|                     |                         |   chọn không còn trong thư viện, tác nhân hỏi người    |
|                     |                         |   dùng có muốn tạo album với bảy ảnh còn lại không.    |
|                     |                         | - Khi đã nhận xác nhận, ứng dụng hiển thị trạng thái   |
|                     |                         |   đang thực hiện. Nếu người dùng bấm **Xác nhận** lần  |
|                     |                         |   nữa hoặc gửi lại cùng xác nhận sau khi mất mạng, hệ  |
|                     |                         |   thống trả về trạng thái của lần thực hiện trước. Nếu |
|                     |                         |   chưa biết kết quả, ứng dụng báo đang kiểm tra và chỉ |
|                     |                         |   cho phép thử lại sau khi xác định phần nào đã hoàn   |
|                     |                         |   thành.                                               |
|                     +-------------------------+--------------------------------------------------------+
|                     | 5\. Tạo album từ kết   | - Với yêu cầu như “Tạo album ảnh đi biển năm 2026”,    |
|                     | quả tìm kiếm            |   tác nhân tìm ảnh rồi đưa ra tên album dự kiến và     |
|                     |                         |   danh sách ảnh đề xuất.                               |
|                     |                         | - Trước khi xác nhận, người dùng có thể xem danh sách, |
|                     |                         |   bỏ ảnh không phù hợp, chọn thêm ảnh trong thư viện   |
|                     |                         |   hoặc sửa tên album.                                  |
|                     |                         | - Sau khi người dùng xác nhận, hệ thống kiểm tra quyền |
|                     |                         |   truy cập, tính hợp lệ của tên album và tình trạng    |
|                     |                         |   của các ảnh đã chọn. Nếu mọi điều kiện đều hợp lệ,   |
|                     |                         |   hệ thống tạo album theo danh sách đã duyệt. Khi hoàn |
|                     |                         |   tất, ứng dụng báo số ảnh đã thêm và cho phép mở      |
|                     |                         |   album.                                               |
|                     |                         | - Nếu không tìm thấy ảnh phù hợp để đưa vào album, tác |
|                     |                         |   nhân báo kết quả và cho người dùng sửa điều kiện để  |
|                     |                         |   tìm lại.                                             |
|                     +-------------------------+--------------------------------------------------------+
|                     | 6\. Xem thông tin và   | - **Tạo album rỗng.** Khi người dùng yêu cầu tạo album |
|                     | quản lý ảnh, album qua  |   chưa có ảnh, tác nhân hiển thị tên dự kiến và ghi rõ |
|                     | hội thoại               |   album chưa chứa ảnh. Hệ thống tạo album sau khi      |
|                     |                         |   người dùng xác nhận và tên album hợp lệ.             |
|                     |                         | - **Xem thông tin ảnh hoặc album.** Tác nhân xác định  |
|                     |                         |   đối tượng rồi trả thông tin đang có, chẳng hạn tên   |
|                     |                         |   ảnh hoặc số ảnh trong album. Nếu thông tin được hỏi  |
|                     |                         |   chưa có, tác nhân báo rõ.                            |
|                     |                         | - **Đổi tên ảnh hoặc album.** Tác nhân xác định đối    |
|                     |                         |   tượng và kiểm tra tên mới theo quy tắc của thư viện. |
|                     |                         |   Đề xuất hiển thị tên cũ và tên mới để người dùng đối |
|                     |                         |   chiếu.                                               |
|                     |                         | - **Thêm ảnh vào album.** Tác nhân xác định album đích |
|                     |                         |   và các ảnh người dùng muốn thêm. Ảnh đã có trong     |
|                     |                         |   album được bỏ qua. Đề xuất hiển thị các ảnh thực sự  |
|                     |                         |   sẽ được thêm.                                        |
|                     |                         | - **Loại ảnh khỏi album.** Tác nhân hiển thị album và  |
|                     |                         |   các ảnh sẽ bị loại. Ảnh gốc vẫn nằm trong thư viện.  |
|                     |                         | - **Xóa album.** Tác nhân hiển thị album cần xóa và    |
|                     |                         |   cho biết ảnh gốc vẫn được giữ trong thư viện.        |
|                     |                         | - **Xóa ảnh khỏi thư viện.** Tác nhân hiển thị các ảnh |
|                     |                         |   sẽ xóa và cho biết chúng cũng sẽ bị loại khỏi mọi    |
|                     |                         |   album đang chứa chúng. Nếu câu “xóa ảnh này” chưa rõ |
|                     |                         |   phạm vi, tác nhân hỏi người dùng muốn loại ảnh khỏi  |
|                     |                         |   album hay xóa khỏi thư viện trước khi đưa ra đề      |
|                     |                         |   xuất. Trước khi người dùng xác nhận xóa, ứng dụng    |
|                     |                         |   thông báo rằng ảnh đã xóa khỏi thư viện không thể    |
|                     |                         |   khôi phục qua ứng dụng.                              |
|                     |                         |                                                        |
|                     |                         |                                                        |
|                     |                         |                                                        |
|                     |                         | Các thao tác qua hội thoại áp dụng cùng quy tắc với    |
|                     |                         | thao tác trực tiếp trong thư viện. Trước khi thực hiện |
|                     |                         | thay đổi đã được xác nhận, hệ thống kiểm tra lại quyền |
|                     |                         | truy cập và tính hợp lệ của dữ liệu.                   |
|                     |                         |                                                        |
|                     |                         | Trong mỗi tài khoản, tên ảnh và tên album được kiểm    |
|                     |                         | tra trùng riêng theo từng loại. Nếu tên đã được dùng   |
|                     |                         | khi đổi tên ảnh, tạo album hoặc đổi tên album, ứng     |
|                     |                         | dụng báo trùng và yêu cầu chọn tên khác. Khi tải lên   |
|                     |                         | ảnh trùng tên, hệ thống thêm số vào tên ảnh mới, chẳng |
|                     |                         | hạn `bien (1).jpg`, và giữ cả hai ảnh.                 |
|                     +-------------------------+--------------------------------------------------------+
|                     | 7\. Thông báo kết quả  | - Tác nhân thông báo kết quả dựa trên trạng thái hệ    |
|                     | và xử lý gián đoạn      |   thống ghi nhận. Nếu yêu cầu có nhiều bước và mới     |
|                     |                         |   hoàn thành một phần, tác nhân cho biết phần đã làm   |
|                     |                         |   và phần còn thiếu. Ví dụ, album đã được tạo nhưng    |
|                     |                         |   mới thêm được tám trong mười ảnh đã duyệt.           |
|                     |                         | - Khi người dùng thử lại, hệ thống kiểm tra trạng thái |
|                     |                         |   và quyền truy cập rồi chỉ tiếp tục phần còn thiếu.   |
|                     |                         |   Nếu nội dung cần thực hiện đã thay đổi so với đề     |
|                     |                         |   xuất được duyệt, người dùng phải xác nhận lại trước  |
|                     |                         |   khi tiếp tục.                                        |
|                     |                         | - Nếu chưa biết thao tác đã hoàn tất hay chưa, ứng     |
|                     |                         |   dụng báo đang kiểm tra kết quả. Ví dụ, khi mất mạng  |
|                     |                         |   ngay sau lúc bấm xác nhận tạo album, hệ thống kiểm   |
|                     |                         |   tra album đã được tạo hay chưa rồi mới cho phép thử  |
|                     |                         |   lại. Việc gửi lại cùng một xác nhận không làm lặp    |
|                     |                         |   thao tác đã thành công.                              |
|                     +-------------------------+--------------------------------------------------------+
|                     | 8\. Xem lại lịch sử    | - Ứng dụng lưu các cuộc trò chuyện theo tài khoản.     |
|                     | hội thoại               |   Người dùng có thể mở danh sách cuộc trò chuyện trước |
|                     |                         |   đó và chọn một cuộc để xem lại tin nhắn cùng phản    |
|                     |                         |   hồi của tác nhân.                                    |
|                     |                         | - Người dùng có thể gửi tiếp tin nhắn trong cuộc trò   |
|                     |                         |   chuyện đã mở lại. Ví dụ, nếu trước đó người dùng tìm |
|                     |                         |   “ảnh đi biển tải lên năm 2026”, câu “đổi sang năm    |
|                     |                         |   2025” giữ mô tả “đi biển” và chỉ đổi năm tải lên.    |
|                     |                         |   Nếu chưa rõ người dùng muốn tiếp tục lượt tìm cũ hay |
|                     |                         |   bắt đầu yêu cầu mới, tác nhân hỏi lại.               |
|                     |                         | - Khi chọn **Cuộc trò chuyện mới**, người dùng bắt đầu |
|                     |                         |   với ngữ cảnh tìm kiếm riêng. Các cuộc trò chuyện     |
|                     |                         |   trước vẫn có thể mở lại từ lịch sử.                  |
|                     |                         | - Nếu người dùng muốn thực hiện lại một yêu cầu thay   |
|                     |                         |   đổi dữ liệu từ cuộc trò chuyện cũ, tác nhân kiểm tra |
|                     |                         |   dữ liệu hiện tại và đưa ra đề xuất để người dùng xác |
|                     |                         |   nhận.                                                |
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

Các Use Case thay đổi dữ liệu qua hội thoại áp dụng quy tắc tại mục **Xem và xác nhận đề xuất** và **Thông báo kết quả và xử lý gián đoạn**. Nếu kiểm tra lại mà người dùng không còn quyền thực hiện, ứng dụng báo lý do và dừng thao tác. Nếu mất kết nối sau khi xác nhận, hệ thống kiểm tra kết quả trước khi cho thử lại. Khi tác vụ đã hoàn thành một phần, ứng dụng cho biết phần đã làm và chỉ tiếp tục phần còn thiếu. Nếu nội dung cần thực hiện khác với đề xuất đã duyệt, ứng dụng yêu cầu xác nhận lại.

#### 4.2.17. Tìm kiếm hình ảnh

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U017                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Tìm kiếm hình ảnh                                                      |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng tìm ảnh trong thư viện của mình bằng mô tả, bộ lọc hoặc cả  |
|                            | hai.                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng                                                             |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | Ứng dụng hiển thị danh sách ảnh theo điều kiện tìm kiếm hoặc thông báo |
|                            | không tìm thấy ảnh phù hợp.                                            |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở màn hình tìm kiếm.                                    |
|                            |                                                                        |
|                            | 2. Người dùng nhập mô tả, chẳng hạn “ảnh đi biển”, chọn bộ lọc nếu cần |
|                            |    rồi nhấn **Tìm kiếm** hoặc **Áp dụng**.                             |
|                            |                                                                        |
|                            | 3. Ứng dụng kiểm tra điều kiện tìm kiếm và hiển thị trạng thái đang    |
|                            |    tìm.                                                                |
|                            |                                                                        |
|                            | 4. Hệ thống tìm trong thư viện của tài khoản hiện tại. Nếu có bộ lọc,  |
|                            |    ảnh phải đáp ứng tất cả điều kiện đã chọn.                          |
|                            |                                                                        |
|                            | 5. Ứng dụng hiển thị lưới ảnh thu nhỏ kèm tên ảnh và các điều kiện     |
|                            |    đang áp dụng. Nếu có mô tả, ảnh phù hợp hơn được đưa lên trước. Nếu |
|                            |    chỉ lọc, ảnh được xếp từ mới đến cũ theo loại thời gian đã chọn     |
|                            |    hoặc theo thời gian tải lên nếu chỉ lọc địa điểm.                   |
|                            |                                                                        |
|                            | 6. Người dùng có thể chạm vào ảnh để xem chi tiết hoặc chỉnh điều kiện |
|                            |    rồi tìm lại từ bước 2.                                              |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | **3a. Thiếu điều kiện tìm kiếm.** Nếu ô mô tả trống và chưa có bộ lọc, |
|                            | ứng dụng nhắc người dùng nhập mô tả hoặc chọn bộ lọc. Quay lại bước 2. |
|                            |                                                                        |
|                            | **3b. Khoảng ngày không hợp lệ.** Nếu ngày bắt đầu sau ngày kết thúc,  |
|                            | ứng dụng báo để người dùng sửa và giữ bộ lọc đang áp dụng. Quay lại    |
|                            | bước 2.                                                                |
|                            |                                                                        |
|                            | **4a. Mất kết nối hoặc lỗi xử lý.** Ứng dụng báo lần tìm kiếm chưa     |
|                            | hoàn tất, giữ điều kiện đã nhập và cho phép thử lại từ bước 3.         |
|                            |                                                                        |
|                            | **5a. Không có ảnh phù hợp.** Ứng dụng thông báo không tìm thấy ảnh    |
|                            | theo điều kiện hiện tại. Người dùng có thể chỉnh điều kiện rồi quay    |
|                            | lại bước 2.                                                            |
|                            |                                                                        |
|                            | **5b. Người dùng đã gửi lượt tìm mới.** Kết quả đến muộn của lượt      |
|                            | trước không ghi đè kết quả của lượt mới.                               |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ đối chiếu với các yêu cầu liên quan ở mục 3.2.2.                   |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.18. Tìm kiếm ảnh qua hội thoại

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U018                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Tìm kiếm ảnh qua hội thoại                                             |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng nhờ tác nhân tìm ảnh bằng lời nhắn và có thể điều chỉnh     |
|                            | điều kiện qua các lượt trao đổi.                                       |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng                                                             |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | Ứng dụng hiển thị các điều kiện tác nhân đã hiểu và danh sách ảnh tìm  |
|                            | được, hoặc thông báo không có ảnh phù hợp.                             |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở một cuộc trò chuyện và gửi yêu cầu “Tìm ảnh đi biển ở |
|                            |    Đà Nẵng năm 2026”.                                                  |
|                            |                                                                        |
|                            | 2. Tác nhân hiểu “đi biển” là mô tả nội dung ảnh, “Đà Nẵng” là địa     |
|                            |    điểm và “năm 2026” là năm tải lên vì người dùng chưa nêu loại thời  |
|                            |    gian.                                                               |
|                            |                                                                        |
|                            | 3. Ứng dụng hiển thị các điều kiện đã hiểu. Hệ thống tìm ảnh trong thư |
|                            |    viện của tài khoản hiện tại.                                        |
|                            |                                                                        |
|                            | 4. Ứng dụng hiển thị kết quả theo quy tắc của nhóm **Truy vấn hình     |
|                            |    ảnh**. Nếu có mô tả, ảnh phù hợp hơn được đưa lên trước. Nếu chỉ có |
|                            |    bộ lọc, ảnh được xếp theo loại thời gian đã chọn, hoặc theo thời    |
|                            |    gian tải lên nếu chỉ lọc địa điểm. Người dùng có thể chạm vào ảnh   |
|                            |    để xem chi tiết.                                                    |
|                            |                                                                        |
|                            | 5. Nếu người dùng nói tiếp “Đổi sang năm 2025”, tác nhân giữ mô tả và  |
|                            |    địa điểm, đổi năm tải lên rồi thực hiện lại từ bước 3.              |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | **2a. Yêu cầu chưa rõ.** Nếu chưa xác định được địa danh, khoảng ngày  |
|                            | hoặc chưa rõ người dùng muốn tìm mới hay chỉnh lượt trước, tác nhân    |
|                            | hỏi lại. Khi người dùng trả lời, tác nhân tiếp tục từ bước 2.          |
|                            |                                                                        |
|                            | **2b. Địa danh chưa được hỗ trợ.** Tác nhân báo giới hạn để người dùng |
|                            | có thể đổi hoặc bỏ điều kiện địa điểm. Sau khi người dùng đổi hoặc bỏ  |
|                            | điều kiện địa điểm, quay lại bước 2.                                   |
|                            |                                                                        |
|                            | **3a. Mất kết nối hoặc lỗi xử lý.** Ứng dụng báo lần tìm kiếm chưa     |
|                            | hoàn tất và cho phép thử lại với các điều kiện đã hiểu.                |
|                            |                                                                        |
|                            | **4a. Không có ảnh phù hợp.** Tác nhân thông báo không tìm thấy ảnh    |
|                            | theo các điều kiện hiện tại. Nếu truy vấn có bộ lọc địa điểm, tác nhân |
|                            | đưa ra lựa chọn **Tìm gần đúng** và hiển thị mô tả thay thế cùng các   |
|                            | điều kiện sẽ giữ. Khi người dùng đồng ý, hệ thống bỏ bộ lọc địa điểm,  |
|                            | tìm lại theo mô tả thay thế và ghi rõ địa điểm trong kết quả chưa được |
|                            | xác minh.                                                              |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ đối chiếu với các yêu cầu liên quan ở mục 3.2.2.                   |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.19. Tạo album từ ảnh tìm được

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U019                                                                  |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Tạo album từ ảnh tìm được                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng nhờ tác nhân tìm ảnh và tạo album từ danh sách ảnh đã xem   |
|                            | lại và xác nhận.                                                       |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng                                                             |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | Người dùng đã đăng nhập và đang ở màn hình hội thoại với tác nhân.     |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | Khi thành công, album chứa đúng các ảnh đã được xác nhận. Ứng dụng báo |
|                            | số ảnh đã thêm và cho phép mở album.                                   |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng gửi yêu cầu, chẳng hạn “Tạo album ảnh đi biển năm 2026”. |
|                            |                                                                        |
|                            | 2. Tác nhân xác định điều kiện và tìm ảnh trong thư viện của tài khoản |
|                            |    hiện tại. Trong ví dụ này, năm 2026 được hiểu là năm tải lên.       |
|                            |                                                                        |
|                            | 3. Tác nhân hiển thị tên album dự kiến và danh sách ảnh tìm được.      |
|                            |                                                                        |
|                            | 4. Người dùng xem lại đề xuất. Người dùng có thể đổi tên album, bỏ ảnh |
|                            |    hoặc chọn thêm ảnh trong thư viện trước khi bấm **Xác nhận**.       |
|                            |                                                                        |
|                            | 5. Hệ thống kiểm tra lại quyền truy cập, tên album và tình trạng của   |
|                            |    các ảnh trong danh sách đã xác nhận.                                |
|                            |                                                                        |
|                            | 6. Hệ thống tạo album và thêm các ảnh đã duyệt.                        |
|                            |                                                                        |
|                            | 7. Ứng dụng thông báo tạo album thành công, hiển thị số ảnh đã thêm và |
|                            |    cho phép mở album.                                                  |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | **2a. Yêu cầu chưa rõ.** Tác nhân hỏi thêm về điều kiện cần làm rõ.    |
|                            | Khi người dùng trả lời, quay lại bước 2.                               |
|                            |                                                                        |
|                            | **2b. Không tìm thấy ảnh phù hợp.** Tác nhân thông báo kết quả và cho  |
|                            | phép người dùng chỉnh điều kiện rồi tìm lại từ bước 2.                 |
|                            |                                                                        |
|                            | **2c. Mất kết nối hoặc lỗi khi tìm ảnh.** Ứng dụng báo chưa hoàn tất   |
|                            | tìm kiếm và giữ lại yêu cầu để người dùng thử lại từ bước 2.           |
|                            |                                                                        |
|                            | **4a. Người dùng hủy.** Ứng dụng đóng đề xuất và kết thúc lượt yêu     |
|                            | cầu. Album chưa được tạo.                                              |
|                            |                                                                        |
|                            | **5a. Tên album bị trùng hoặc có ảnh không còn khả dụng.** Ứng dụng    |
|                            | chỉ rõ tên bị trùng hoặc ảnh không còn khả dụng. Người dùng sửa đề     |
|                            | xuất và xác nhận lại từ bước 4.                                        |
|                            |                                                                        |
|                            | **6a. Album đã được tạo nhưng chưa thêm đủ ảnh.** Ứng dụng cho biết    |
|                            | album đã tạo, các ảnh đã thêm và các ảnh còn thiếu. Nếu người dùng thử |
|                            | lại, hệ thống kiểm tra quyền và trạng thái hiện tại rồi chỉ thêm những |
|                            | ảnh còn thiếu vào album đó. Nếu danh sách cần thêm đã thay đổi, ứng    |
|                            | dụng yêu cầu xác nhận lại.                                             |
|                            |                                                                        |
|                            | **6b. Mất kết nối và chưa xác định được kết quả.** Khi kết nối trở     |
|                            | lại, hệ thống kiểm tra album đã được tạo hay chưa và những ảnh nào đã  |
|                            | được thêm trước khi cho phép thử lại.                                  |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ đối chiếu với các yêu cầu liên quan ở mục 3.2.2.                   |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.20. Xem lại và tiếp tục hội thoại

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U020                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xem lại và tiếp tục hội thoại                                          |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng mở một cuộc trò chuyện đã lưu để xem lại hoặc gửi tiếp tin  |
|                            | nhắn.                                                                  |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng                                                             |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | Ứng dụng hiển thị tin nhắn của cuộc trò chuyện đã chọn. Nếu người dùng |
|                            | gửi tiếp, tin nhắn mới được ghi vào cuộc trò chuyện đó.                |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng mở lịch sử hội thoại.                                    |
|                            |                                                                        |
|                            | 2. Ứng dụng hiển thị các cuộc trò chuyện của tài khoản hiện tại.       |
|                            |                                                                        |
|                            | 3. Người dùng chọn một cuộc trò chuyện.                                |
|                            |                                                                        |
|                            | 4. Ứng dụng hiển thị tin nhắn đã gửi và phản hồi của tác nhân.         |
|                            |                                                                        |
|                            | 5. Nếu muốn tiếp tục, người dùng gửi tin nhắn mới. Ví dụ, sau khi mở   |
|                            |    lại cuộc trò chuyện có yêu cầu “Tìm ảnh đi biển tải lên năm 2026”,  |
|                            |    người dùng nói “Đổi sang năm 2025”. Tác nhân giữ mô tả “đi biển” và |
|                            |    cập nhật năm tải lên.                                               |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | **2a. Chưa có cuộc trò chuyện.** Ứng dụng thông báo lịch sử đang trống |
|                            | và cho phép bắt đầu cuộc trò chuyện mới.                               |
|                            |                                                                        |
|                            | **2b. Không tải được lịch sử hoặc tin nhắn.** Ứng dụng báo chưa tải    |
|                            | được và cho phép thử lại. Nếu lỗi xảy ra khi tải danh sách cuộc trò    |
|                            | chuyện, quay lại bước 2. Nếu lỗi xảy ra khi mở một cuộc trò chuyện,    |
|                            | quay lại bước 4.                                                       |
|                            |                                                                        |
|                            | **3a. Người dùng chọn Cuộc trò chuyện mới.** Ứng dụng mở cuộc trò      |
|                            | chuyện với ngữ cảnh riêng.                                             |
|                            |                                                                        |
|                            | **5a. Chưa rõ người dùng muốn tiếp tục yêu cầu cũ hay bắt đầu yêu cầu  |
|                            | mới.** Tác nhân hỏi lại để xác định các điều kiện cần giữ.             |
|                            |                                                                        |
|                            | **5b. Người dùng muốn thực hiện lại một yêu cầu thay đổi dữ liệu.**    |
|                            | Tác nhân kiểm tra dữ liệu hiện tại và đưa ra đề xuất để người dùng xác |
|                            | nhận.                                                                  |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ đối chiếu với mục 3.2.2.                                           |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.21. Xem thông tin ảnh hoặc album qua hội thoại

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U021                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xem thông tin ảnh hoặc album qua hội thoại                             |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng hỏi về một ảnh hoặc album trong thư viện của mình.          |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng                                                             |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | Người dùng đã đăng nhập và mở màn hình hội thoại.                      |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | Tác nhân hiển thị thông tin đang có của ảnh hoặc album được hỏi.       |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng gửi yêu cầu, chẳng hạn “Album Đi biển có bao nhiêu       |
|                            |    ảnh?”.                                                              |
|                            |                                                                        |
|                            | 2. Tác nhân xác định album Đi biển và thông tin người dùng muốn xem.   |
|                            |                                                                        |
|                            | 3. Hệ thống kiểm tra quyền truy cập và lấy số ảnh trong album.         |
|                            |                                                                        |
|                            | 4. Tác nhân trả kết quả trong cuộc trò chuyện.                         |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | **2a. Chưa xác định được đối tượng.** Tác nhân hỏi thêm hoặc đưa ra    |
|                            | các ảnh, album phù hợp để người dùng chọn.                             |
|                            |                                                                        |
|                            | **2b. Không tìm thấy đối tượng.** Tác nhân thông báo để người dùng     |
|                            | kiểm tra lại tên hoặc mô tả.                                           |
|                            |                                                                        |
|                            | **3a. Thông tin được hỏi chưa có.** Tác nhân báo rõ thông tin nào chưa |
|                            | có.                                                                    |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ đối chiếu với mục 3.2.2.                                           |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.22. Tạo album rỗng qua hội thoại

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U022                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Tạo album rỗng qua hội thoại                                           |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng yêu cầu tác nhân tạo một album chưa có ảnh.                 |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng                                                             |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | Người dùng đã đăng nhập và mở màn hình hội thoại.                      |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | Album được tạo với tên đã xác nhận và chưa chứa ảnh.                   |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng gửi yêu cầu, chẳng hạn “Tạo album rỗng tên Du lịch hè”.  |
|                            |                                                                        |
|                            | 2. Tác nhân hiển thị tên dự kiến và ghi rõ album chưa có ảnh.          |
|                            |                                                                        |
|                            | 3. Người dùng xem lại, có thể sửa tên rồi bấm **Xác nhận**.            |
|                            |                                                                        |
|                            | 4. Hệ thống kiểm tra quyền và tính hợp lệ của tên album.               |
|                            |                                                                        |
|                            | 5. Hệ thống tạo album và ứng dụng thông báo kết quả.                   |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | **2a. Chưa có tên album.** Tác nhân hỏi tên trước khi hiển thị đề      |
|                            | xuất.                                                                  |
|                            |                                                                        |
|                            | **3a. Người dùng hủy.** Ứng dụng đóng đề xuất và kết thúc yêu cầu.     |
|                            |                                                                        |
|                            | **4a. Tên album bị trùng hoặc không hợp lệ.** Ứng dụng báo lý do và    |
|                            | cho phép người dùng sửa tên rồi xác nhận lại.                          |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ đối chiếu với mục 3.2.2.                                           |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.23. Đổi tên ảnh hoặc album qua hội thoại

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U023                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Đổi tên ảnh hoặc album qua hội thoại                                   |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng nhờ tác nhân đổi tên một ảnh hoặc album trong thư viện.     |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng                                                             |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | Người dùng đã đăng nhập và mở màn hình hội thoại.                      |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | Ảnh hoặc album hiển thị tên mới đã được xác nhận.                      |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng gửi yêu cầu, chẳng hạn “Đổi tên album Đi biển thành Hè   |
|                            |    2026”.                                                              |
|                            |                                                                        |
|                            | 2. Tác nhân xác định album cần đổi và hiển thị tên cũ cùng tên mới.    |
|                            |                                                                        |
|                            | 3. Người dùng kiểm tra đề xuất rồi bấm **Xác nhận**.                   |
|                            |                                                                        |
|                            | 4. Hệ thống kiểm tra lại quyền, tình trạng của album và tính hợp lệ    |
|                            |    của tên mới.                                                        |
|                            |                                                                        |
|                            | 5. Hệ thống đổi tên và ứng dụng thông báo kết quả.                     |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | **2a. Chưa rõ ảnh hoặc album cần đổi, hoặc chưa có tên mới.** Tác nhân |
|                            | hỏi thêm hoặc cho người dùng chọn đúng đối tượng trước khi hiển thị đề |
|                            | xuất.                                                                  |
|                            |                                                                        |
|                            | **3a. Người dùng hủy.** Ứng dụng đóng đề xuất và giữ tên hiện tại.     |
|                            |                                                                        |
|                            | **4a. Tên mới bị trùng hoặc không hợp lệ.** Ứng dụng báo lý do và cho  |
|                            | phép sửa tên rồi xác nhận lại.                                         |
|                            |                                                                        |
|                            | **4b. Đề xuất đã cũ.** Nếu dữ liệu thay đổi khiến đề xuất không còn    |
|                            | đúng, ứng dụng trình bày lại phương án nếu còn thực hiện được và yêu   |
|                            | cầu xác nhận mới. Nếu đối tượng đã bị xóa, ứng dụng thông báo và kết   |
|                            | thúc yêu cầu.                                                          |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ đối chiếu với mục 3.2.2.                                           |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.24. Thêm hoặc loại ảnh khỏi album qua hội thoại

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U024                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Thêm hoặc loại ảnh khỏi album qua hội thoại                            |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng nhờ tác nhân thêm ảnh vào album hoặc loại ảnh khỏi album.   |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng                                                             |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | Người dùng đã đăng nhập và mở màn hình hội thoại.                      |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | Danh sách ảnh trong album được cập nhật theo đề xuất đã xác nhận. Ảnh  |
|                            | bị loại khỏi album vẫn còn trong thư viện.                             |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng gửi yêu cầu, chẳng hạn “Thêm ba ảnh vừa tìm vào album Đi |
|                            |    biển”.                                                              |
|                            |                                                                        |
|                            | 2. Tác nhân xác định album, danh sách ảnh và thao tác cần thực hiện.   |
|                            |    Khi thêm ảnh, hệ thống bỏ qua ảnh đã có trong album.                |
|                            |                                                                        |
|                            | 3. Tác nhân hiển thị album và những ảnh sẽ được thêm hoặc loại. Với    |
|                            |    thao tác loại ảnh, tác nhân ghi rõ ảnh gốc vẫn còn trong thư viện.  |
|                            |                                                                        |
|                            | 4. Người dùng kiểm tra đề xuất rồi bấm **Xác nhận**.                   |
|                            |                                                                        |
|                            | 5. Hệ thống kiểm tra lại quyền và tình trạng của album, ảnh trước khi  |
|                            |    cập nhật. Ứng dụng thông báo kết quả.                               |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | **2a. Chưa rõ album hoặc ảnh cần thao tác.** Tác nhân hỏi thêm hoặc    |
|                            | hiển thị các lựa chọn để người dùng chọn.                              |
|                            |                                                                        |
|                            | **2b. Tất cả ảnh cần thêm đã có trong album.** Tác nhân thông báo      |
|                            | album đã có đủ các ảnh được yêu cầu.                                   |
|                            |                                                                        |
|                            | **4a. Người dùng hủy.** Ứng dụng đóng đề xuất và giữ nguyên album.     |
|                            |                                                                        |
|                            | **5a. Danh sách ảnh sẽ thay đổi so với đề xuất.** Ứng dụng hiển thị    |
|                            | danh sách cập nhật để người dùng xác nhận lại.                         |
|                            |                                                                        |
|                            | **5b. Chỉ cập nhật được một phần.** Ứng dụng báo ảnh nào đã được cập   |
|                            | nhật và ảnh nào còn thiếu. Khi thử lại, hệ thống kiểm tra trạng thái   |
|                            | rồi chỉ xử lý phần còn thiếu.                                          |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ đối chiếu với mục 3.2.2.                                           |
+----------------------------+------------------------------------------------------------------------+
:::

#### 4.2.25. Xóa ảnh hoặc album qua hội thoại

::: {.usecase}
+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U025                                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tên Use Case               | Xóa ảnh hoặc album qua hội thoại                                       |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng nhờ tác nhân xóa ảnh khỏi thư viện hoặc xóa một album.      |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng                                                             |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | Người dùng đã đăng nhập và mở màn hình hội thoại.                      |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | Hệ thống xóa đúng dữ liệu đã xác nhận. Khi xóa album, ảnh gốc vẫn còn  |
|                            | trong thư viện. Khi xóa ảnh khỏi thư viện, ảnh cũng bị loại khỏi mọi   |
|                            | album đang chứa ảnh đó.                                                |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng gửi yêu cầu xóa ảnh hoặc album.                          |
|                            |                                                                        |
|                            | 2. Tác nhân xác định đối tượng và phạm vi xóa.                         |
|                            |                                                                        |
|                            | 3. Tác nhân hiển thị đề xuất và hậu quả của thao tác. Với xóa album,   |
|                            |    tác nhân ghi rõ ảnh gốc vẫn còn. Với xóa ảnh khỏi thư viện, tác     |
|                            |    nhân thông báo ảnh sẽ bị loại khỏi các album liên quan và không thể |
|                            |    khôi phục qua ứng dụng.                                             |
|                            |                                                                        |
|                            | 4. Người dùng kiểm tra đề xuất rồi bấm **Xác nhận**.                   |
|                            |                                                                        |
|                            | 5. Hệ thống kiểm tra lại quyền và đối tượng trước khi xóa. Ứng dụng    |
|                            |    thông báo kết quả.                                                  |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | **2a. Chưa rõ phạm vi xóa ảnh.** Tác nhân hỏi người dùng muốn loại ảnh |
|                            | khỏi album hay xóa khỏi thư viện. Nếu người dùng chọn loại ảnh khỏi    |
|                            | album, tiếp tục theo Use Case **Thêm hoặc loại ảnh khỏi album qua hội  |
|                            | thoại**.                                                               |
|                            |                                                                        |
|                            | **2b. Có nhiều đối tượng phù hợp.** Tác nhân cho người dùng chọn đúng  |
|                            | ảnh hoặc album trước khi hiển thị đề xuất.                             |
|                            |                                                                        |
|                            | **4a. Người dùng hủy.** Ứng dụng đóng đề xuất và giữ nguyên dữ liệu.   |
|                            |                                                                        |
|                            | **5a. Dữ liệu thay đổi sau khi xác nhận.** Nếu phạm vi xóa đã thay     |
|                            | đổi, ứng dụng hiển thị đề xuất cập nhật để người dùng xác nhận lại.    |
|                            | Nếu đối tượng không còn tồn tại, ứng dụng báo và kết thúc yêu cầu.     |
|                            |                                                                        |
|                            | **5b. Mất kết nối và chưa biết kết quả.** Hệ thống kiểm tra trạng thái |
|                            | thao tác trước khi cho phép thử lại.                                   |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | Chờ đối chiếu với mục 3.2.2.                                           |
+----------------------------+------------------------------------------------------------------------+
:::

## 5. Bản mẫu (Prototype)

*Nhóm sinh viên trình bày hình vẽ prototype, wireframe của phần mềm ở mục này, có thể sử dụng các công cụ Pencil, Axure RP, Balsamiq Mockups, ... để thực hiện.*

[Hình prototype, wireframe]


<!-- Khi bổ sung nhiều hình, nhóm theo chức năng và ghi tên hoặc Use Case liên quan.
     Chưa cần mã màn hình riêng. -->
