---
lang: vi
---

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

### 2.1. Bối cảnh và vấn đề cần giải quyết

Điện thoại thông minh được sử dụng hằng ngày để chụp và lưu ảnh học tập, công việc, gia đình, du lịch. Theo thời gian, thư viện cá nhân có thể tích lũy hàng nghìn ảnh. Các ứng dụng như Google Photos hỗ trợ lưu trữ, đồng bộ và truy cập ảnh, nhưng việc tìm lại một ảnh cụ thể hoặc tổ chức ảnh theo nhu cầu vẫn có thể cần nhiều thao tác thủ công.

Người dùng thường chỉ nhớ một vài chi tiết trong ảnh, thay vì tên tệp, ngày chụp hay album chứa ảnh. Chẳng hạn, họ muốn tìm lại ảnh chụp cùng một người bạn mặc áo len đỏ trong buổi nhận bằng khen, nhưng không nhớ thời điểm chụp. Việc duyệt theo thời gian hoặc dựa vào thông tin mô tả có sẵn khiến họ phải xem qua nhiều ảnh để tìm được ảnh mong muốn.

Việc tổ chức ảnh cũng gặp khó khăn tương tự. Để tạo album cho một chuyến du lịch, người dùng phải tìm, chọn từng ảnh rồi thêm vào album; các thao tác này tiếp tục lặp lại khi cần bổ sung hoặc sắp xếp lại.

Nhóm đề xuất xây dựng Hệ thống lưu trữ hình ảnh tích hợp tác nhân thông minh phục vụ truy vấn dữ liệu, cung cấp thư viện ảnh cá nhân trên đám mây qua ứng dụng Android. Người dùng có thể tìm ảnh bằng mô tả ngôn ngữ tự nhiên và giao yêu cầu quản lý ảnh qua hội thoại. Tác nhân sử dụng các chức năng tìm kiếm, quản lý dữ liệu của hệ thống để phối hợp xử lý yêu cầu nhiều bước, giúp giảm thao tác thủ công.

### 2.2. Nghiệp vụ và phạm vi hệ thống

Hệ thống hướng đến cá nhân sử dụng điện thoại thông minh hằng ngày để chụp, lưu giữ và xem lại ảnh. Người dùng đăng ký, đăng nhập để sử dụng thư viện riêng, gồm ảnh, album và thông tin dung lượng. Mỗi tài khoản chỉ được truy cập, tìm kiếm và thay đổi dữ liệu thuộc quyền sở hữu của mình.

Dữ liệu quản lý gồm tài khoản, tệp ảnh, siêu dữ liệu ảnh, album, quan hệ ảnh–album, dung lượng và dữ liệu phục vụ tìm kiếm. Mỗi ảnh được ghi nhận tên, kích thước tệp, thời điểm tải lên, thời gian chụp và địa điểm nếu có. Thời gian chụp được phân biệt với thời điểm tải lên. Trạng thái xử lý cho biết ảnh đã được lưu trữ hay đã sẵn sàng cho tìm kiếm theo nội dung.

Khi tải ảnh từ thiết bị Android, hệ thống kiểm tra tài khoản và dung lượng còn lại, lưu ảnh, ghi nhận thông tin rồi xử lý để phục vụ tìm kiếm. Người dùng có thể duyệt thư viện, xem chi tiết, đổi tên, xóa ảnh; tạo, đổi tên, xóa album và thêm hoặc loại ảnh khỏi album. Việc xóa album hoặc loại ảnh khỏi album chỉ thay đổi cách tổ chức thư viện, không xóa tệp ảnh gốc.

Trong phạm vi môn học, nhóm giới hạn miền bài toán truy vấn ở hai nhu cầu chính, phù hợp với thời gian và nguồn lực thực hiện:

1. **Tìm lại ảnh đời thường dựa trên thông tin ngữ nghĩa của ảnh.** Người dùng nhớ sự vật, hoạt động hoặc chi tiết trong ảnh nhưng không nhớ thời gian chụp hay vị trí lưu trữ. Ảnh sinh hoạt thường được chụp tại những không gian quen thuộc như nhà ở, lớp học, nơi làm việc, nên nhiều ảnh có bối cảnh tương tự nhau. Người dùng có thể mô tả “ảnh bữa cơm gia đình có bánh sinh nhật” hoặc “ảnh bàn học có chiếc cốc màu đỏ” để tìm ảnh, rồi bổ sung chi tiết nhằm thu hẹp kết quả khi cần.
2. **Tìm lại ảnh về các chuyến du lịch, chủ yếu là ảnh cảnh vật.** Người dùng tìm ảnh qua những đặc điểm còn nhớ như biển, núi, hồ nước, đường phố hoặc cảnh hoàng hôn. Ví dụ, họ muốn tìm ảnh bãi biển, ảnh phong cảnh đồi núi hoặc ảnh hoàng hôn trên biển trong chuyến đi Đà Nẵng. Mô tả có thể kết hợp với thời gian, địa điểm hoặc album của chuyến đi khi có thông tin tương ứng.

Kết quả tìm kiếm được giới hạn trong thư viện của tài khoản hiện tại. Hệ thống tìm theo nội dung mô tả và trả về các ảnh phù hợp để người dùng xem xét. Điều kiện về thời gian chụp, địa điểm dựa trên siêu dữ liệu hoặc thông tin đã ghi nhận gắn với ảnh; hệ thống không mặc định suy ra chính xác nơi chụp chỉ từ cảnh vật. Ảnh thiếu thông tin sẽ bị loại khỏi kết quả khi áp dụng bộ lọc tương ứng. Hệ thống cần thông báo giới hạn này; người dùng vẫn có thể tìm theo nội dung khi bỏ bộ lọc đó.

Bên cạnh tìm kiếm trực tiếp, người dùng có thể giao yêu cầu qua hội thoại. Tác nhân phân tích yêu cầu và phối hợp các chức năng mà hệ thống hỗ trợ; người dùng được bổ sung, điều chỉnh qua nhiều lượt. Khi yêu cầu còn mơ hồ hoặc thiếu thông tin, tác nhân phải hỏi lại trước khi tiếp tục.

Ví dụ, với yêu cầu “Tạo album ảnh phong cảnh ở Đà Lạt trong tháng 3 năm 2026”, tác nhân tìm ảnh phù hợp, đề xuất danh sách ảnh và tên album. Người dùng xem xét, bổ sung hoặc loại ảnh rồi xác nhận trước khi hệ thống tạo album. Bước xác nhận áp dụng cho mọi thao tác thay đổi dữ liệu qua tác nhân; yêu cầu chỉ đọc hoặc tìm kiếm có thể trả kết quả trực tiếp. Các thao tác đều chịu kiểm tra quyền truy cập và hạn mức dung lượng như khi thực hiện trực tiếp trên giao diện.

Đồ án tập trung vào bốn nhóm chức năng: tài khoản và quyền truy cập; lưu trữ và quản lý thư viện; truy vấn ảnh; tương tác với tác nhân thông minh. Thao tác chỉnh sửa chỉ gồm đổi tên ảnh, album; phần mềm không chỉnh sửa nội dung ảnh như cắt, ghép hay áp dụng bộ lọc hình ảnh. Các gói dung lượng phục vụ quản lý giới hạn lưu trữ, chưa triển khai thanh toán trực tuyến. Phiên bản này tập trung vào Android, chưa có ứng dụng riêng cho iOS hoặc nền tảng web.

### 2.3. Môi trường hoạt động

Người dùng sử dụng điện thoại hoặc máy tính bảng Android, cấp quyền truy cập những ảnh cần tải lên và kết nối Internet để lưu trữ, tìm kiếm, quản lý ảnh, tương tác với tác nhân. Phiên bản Android tối thiểu và cấu hình thiết bị hỗ trợ sẽ được xác định khi lựa chọn công nghệ và kiểm thử.

Hệ thống dự kiến hoạt động theo mô hình máy khách–máy chủ. Ứng dụng Android gửi yêu cầu đến máy chủ xử lý nghiệp vụ; tệp ảnh nằm trong kho lưu trữ đám mây, còn tài khoản, siêu dữ liệu và album được quản lý trong cơ sở dữ liệu. Thành phần tìm kiếm và tác nhân được tích hợp phía máy chủ, sử dụng mô hình triển khai riêng hoặc dịch vụ bên ngoài tùy phương án được chọn.

Nhóm phát triển, kiểm thử trên máy tính cá nhân, thiết bị Android thực tế hoặc máy giả lập. Môi trường trình diễn phải kết nối được ứng dụng với máy chủ, kho ảnh, cơ sở dữ liệu và các thành phần xử lý để chạy trọn vẹn những luồng nghiệp vụ chính.

### 2.4. Ràng buộc thiết kế và triển khai

Thiết kế cần tách trách nhiệm của ứng dụng Android, xử lý nghiệp vụ, tác nhân và lưu trữ dữ liệu. Máy chủ kiểm tra quyền truy cập và quy tắc nghiệp vụ. Tác nhân chỉ được gọi những chức năng được cấp phép trong phạm vi tài khoản hiện tại, tuân theo quy trình xác nhận tại mục 2.2.

Dữ liệu truyền qua mạng phải được mã hóa; khóa bí mật của dịch vụ được giữ ở phía máy chủ, không nhúng vào ứng dụng hoặc đưa vào kho mã nguồn. Nếu dùng dịch vụ trí tuệ nhân tạo bên ngoài, nhóm cần xác định dữ liệu gửi đi và xem xét chính sách xử lý của nhà cung cấp. Yêu cầu chi tiết về bảo mật, quyền riêng tư và tính nhất quán dữ liệu được đặc tả ở các mục tương ứng.

Việc chọn công nghệ Android, máy chủ, cơ sở dữ liệu, lưu trữ và mô hình trí tuệ nhân tạo phải xét đến khả năng tích hợp, thời gian, kinh phí và thiết bị của nhóm. Giới hạn dung lượng, kích thước ảnh, quy mô thử nghiệm và các ngưỡng hiệu năng sẽ được thống nhất trong quá trình thiết kế, kiểm thử.

## 3. Tổng quan yêu cầu

### 3.1. Danh sách các bên liên quan

Các bên dưới đây tham gia xác định yêu cầu, phát triển, sử dụng hoặc cung cấp điều kiện vận hành hệ thống. Trong phạm vi đồ án, bốn thành viên nhóm 10 đảm nhiệm cả vai trò đề xuất dự án, phát triển và vận hành; các vai trò quản lý, phân tích, thiết kế, lập trình, kiểm thử được kiêm nhiệm theo phân công.

::: {#stakeholder-table .stakeholders}

+------+---------------------------------------------------+----------------------------------------------------------------------------------------+
| STT  | Các bên liên quan                                 | Mô tả                                                                                  |
+======+===================================================+========================================================================================+
| 1    | Chủ dự án                                         | Trong phạm vi đồ án, nhóm sinh viên đề xuất và tổ chức thực hiện đề tài. Vai trò này   |
|      |                                                   | xác định mục tiêu của sản phẩm: giúp người dùng lưu giữ ảnh cá nhân, tìm ảnh đời       |
|      |                                                   | thường và ảnh du lịch, đồng thời giảm thao tác quản lý qua tác nhân thông minh.        |
|      |                                                   |                                                                                        |
|      |                                                   | Thống nhất phạm vi chức năng, mức sử dụng tài nguyên và chi phí dịch vụ; cân đối các   |
|      |                                                   | yêu cầu với thời gian học phần. Xem xét kết quả tích hợp, dữ liệu trình diễn và tài    |
|      |                                                   | liệu bàn giao để quyết định những nội dung cần hoàn thiện trước khi nộp.               |
+------+---------------------------------------------------+----------------------------------------------------------------------------------------+
| 2    | Giảng viên hướng dẫn và đánh giá                  | Góp ý cách phát biểu bài toán, giới hạn truy vấn và mức độ phù hợp của đề tài với học  |
|      |                                                   | phần. Hướng dẫn phương pháp phân tích, thiết kế và kiểm thử; nhận xét tính nhất quán   |
|      |                                                   | giữa tài liệu, yêu cầu đã xác định và sản phẩm.                                        |
|      |                                                   |                                                                                        |
|      |                                                   | Đánh giá qua báo cáo, bằng chứng làm việc và trình diễn các luồng chính: tải ảnh, tìm  |
|      |                                                   | bằng mô tả, yêu cầu tác nhân tổ chức ảnh và xác nhận thay đổi. Quan tâm đến cách nhóm  |
|      |                                                   | giải thích giới hạn, kiểm chứng kết quả và thể hiện đóng góp thực tế của từng thành    |
|      |                                                   | viên.                                                                                  |
+------+----------------------+----------------------------+----------------------------------------------------------------------------------------+
| 3    | Nhóm phát triển phần | Quản lý dự án              | Chia công việc và theo dõi tiến độ trên Jira, phối hợp cập nhật tài liệu và tích hợp   |
|      | mềm                  |                            | qua Git. Sắp xếp các phần phụ thuộc nhau: lưu ảnh và ghi nhận thông tin trước, kết nối |
|      |                      |                            | tìm kiếm và tác nhân sau.                                                              |
|      |                      |                            |                                                                                        |
|      |                      |                            | Theo dõi các điểm bàn giao giữa tài khoản, thư viện ảnh, tìm kiếm và tác nhân; tổ chức |
|      |                      |                            | xử lý lỗi khi tích hợp, thay đổi phạm vi hoặc thiếu tài nguyên. Bảo đảm các thành viên |
|      |                      |                            | có dữ liệu thử nghiệm, môi trường dùng chung và thời gian kiểm tra luồng hoàn chỉnh    |
|      |                      |                            | trước khi trình diễn.                                                                  |
+------+                      +----------------------------+----------------------------------------------------------------------------------------+
| 4    |                      | Phân tích nghiệp vụ        | Làm rõ người dùng nhớ những chi tiết nào khi tìm ảnh đời thường, cách họ tìm cảnh vật  |
|      |                      |                            | trong chuyến đi và cách thu hẹp một tập kết quả có nhiều ảnh tương tự. Chuyển các nhu  |
|      |                      |                            | cầu đó thành yêu cầu chức năng, phi chức năng và đặc tả ca sử dụng có thể kiểm tra.    |
|      |                      |                            |                                                                                        |
|      |                      |                            | Xác định các quy tắc dễ gây hiểu khác nhau: thời gian chụp và tải lên, ảnh đã lưu và   |
|      |                      |                            | ảnh sẵn sàng tìm kiếm, ảnh thiếu địa điểm, xóa album và xóa ảnh gốc. Làm rõ khi nào    |
|      |                      |                            | tác nhân phải hỏi lại, nội dung cần trình bày và phạm vi thao tác mà người dùng xác    |
|      |                      |                            | nhận.                                                                                  |
+------+                      +----------------------------+----------------------------------------------------------------------------------------+
| 5    |                      | Thiết kế                   | Thiết kế luồng trên Android từ tải ảnh, duyệt thư viện đến nhập mô tả, xem kết quả và  |
|      |                      |                            | chuyển sang hội thoại. Làm rõ cách hiển thị ảnh đang xử lý, kết quả không phù hợp hoặc |
|      |                      |                            | thiếu thông tin để lọc, giúp người dùng biết có thể điều chỉnh yêu cầu ra sao.         |
|      |                      |                            |                                                                                        |
|      |                      |                            | Thiết kế bước xem trước ảnh và album dự kiến thay đổi để người dùng kiểm tra trước khi |
|      |                      |                            | xác nhận. Phối hợp thiết kế các thành phần và dữ liệu trao đổi giữa ứng dụng, máy chủ, |
|      |                      |                            | kho ảnh và tác nhân, bảo đảm luồng giao diện phù hợp với quy tắc nghiệp vụ.            |
+------+                      +----------------------------+----------------------------------------------------------------------------------------+
| 6    |                      | Lập trình                  | Xây dựng ứng dụng Android, chức năng máy chủ và tích hợp kho ảnh, cơ sở dữ liệu, xử lý |
|      |                      |                            | ảnh phục vụ tìm kiếm, hội thoại với tác nhân. Thực hiện đầy đủ luồng lưu ảnh, cập nhật |
|      |                      |                            | trạng thái, nhận truy vấn và trả kết quả trong thư viện của đúng tài khoản.            |
|      |                      |                            |                                                                                        |
|      |                      |                            | Kiểm tra quyền và dung lượng tại máy chủ; thực thi thao tác do tác nhân đề xuất sau    |
|      |                      |                            | xác nhận hợp lệ. Xử lý lỗi tải ảnh, mất kết nối và lỗi dịch vụ; giữ nhất quán dữ liệu  |
|      |                      |                            | ảnh, album và dung lượng khi thêm, xóa hoặc gửi lại yêu cầu.                           |
+------+                      +----------------------------+----------------------------------------------------------------------------------------+
| 7    |                      | Kiểm thử                   | Chuẩn bị bộ ảnh và câu truy vấn có kết quả tham chiếu cho cả ảnh sinh hoạt có bối cảnh |
|      |                      |                            | lặp lại và ảnh cảnh vật du lịch. Kiểm tra khả năng tìm đúng nội dung, kết hợp bộ lọc   |
|      |                      |                            | và xử lý trường hợp thiếu siêu dữ liệu hoặc không có ảnh phù hợp.                      |
|      |                      |                            |                                                                                        |
|      |                      |                            | Kiểm tra tách biệt dữ liệu giữa các tài khoản, hạn mức lưu trữ, ảnh chưa xử lý xong và |
|      |                      |                            | lỗi kết nối. Với tác nhân, kiểm tra hỏi lại, điều chỉnh đề xuất, xác nhận hoặc hủy     |
|      |                      |                            | thao tác và việc gửi lại yêu cầu. Ghi nhận sai lệch, kiểm tra lại sau sửa và cung cấp  |
|      |                      |                            | bằng chứng cho kết quả đánh giá.                                                       |
+------+----------------------+----------------------------+----------------------------------------------------------------------------------------+
| 8    | Nhóm vận hành và bảo trì                          | Do các thành viên trong nhóm đảm nhiệm, phụ trách cấu hình và duy trì máy chủ, cơ sở   |
|      |                                                   | dữ liệu, kho ảnh, dịch vụ xử lý trên môi trường tích hợp và trình diễn. Quản lý khóa   |
|      |                                                   | dịch vụ, theo dõi dung lượng, lỗi xử lý ảnh, lỗi truy vấn và tình trạng kết nối đến    |
|      |                                                   | nhà cung cấp.                                                                          |
|      |                                                   |                                                                                        |
|      |                                                   | Thực hiện sao lưu, khôi phục và cập nhật khi cần; kiểm tra sự tương ứng giữa tệp ảnh,  |
|      |                                                   | thông tin trong cơ sở dữ liệu và dữ liệu phục vụ tìm kiếm sau thay đổi. Quan tâm đến   |
|      |                                                   | khả năng tái lập môi trường, phát hiện sự cố và duy trì chi phí trong giới hạn của     |
|      |                                                   | nhóm.                                                                                  |
+------+---------------------------------------------------+----------------------------------------------------------------------------------------+
| 9    | Người sử dụng                                     | Là cá nhân sử dụng điện thoại thông minh hằng ngày, sở hữu ảnh và cung cấp yêu cầu tìm |
|      |                                                   | kiếm. Cùng một người có thể tìm ảnh sinh hoạt qua chi tiết còn nhớ trong nhiều ảnh có  |
|      |                                                   | bối cảnh giống nhau, hoặc tìm ảnh cảnh vật trong một chuyến du lịch và kết hợp thời    |
|      |                                                   | gian, địa điểm, album khi có thông tin.                                                |
|      |                                                   |                                                                                        |
|      |                                                   | Họ tải lên, xem, đổi tên, xóa ảnh và tổ chức album; có thể thao tác trực tiếp hoặc     |
|      |                                                   | trao đổi với tác nhân. Khi kết quả chưa đúng, họ cần xem ảnh để đối chiếu và bổ sung   |
|      |                                                   | mô tả. Với thao tác thay đổi dữ liệu qua tác nhân, họ kiểm tra danh sách ảnh, nội dung |
|      |                                                   | dự kiến thay đổi rồi xác nhận hoặc hủy.                                                |
|      |                                                   |                                                                                        |
|      |                                                   | Mối quan tâm chính là tìm lại được ảnh mong muốn, hiểu trạng thái xử lý và giới hạn    |
|      |                                                   | kết quả, thao tác thuận tiện trên điện thoại, quản lý được dung lượng và bảo vệ thư    |
|      |                                                   | viện riêng. Phản hồi khi dùng thử giúp nhóm điều chỉnh cách diễn đạt yêu cầu, hiển thị |
|      |                                                   | kết quả và các bước hội thoại.                                                         |
+------+---------------------------------------------------+----------------------------------------------------------------------------------------+
| 10   | Nhà cung cấp hạ tầng và lưu trữ                   | Cung cấp tài nguyên chạy máy chủ, lưu tệp ảnh và cơ sở dữ liệu theo phương án triển    |
|      |                                                   | khai của nhóm. Hạn mức lưu trữ, băng thông, khả năng truy cập, sao lưu và chi phí của  |
|      |                                                   | dịch vụ ảnh hưởng đến quy mô ảnh thử nghiệm, tốc độ tải ảnh và tính liên tục khi trình |
|      |                                                   | diễn.                                                                                  |
|      |                                                   |                                                                                        |
|      |                                                   | Điều kiện sử dụng và chính sách dữ liệu là căn cứ để nhóm lựa chọn, cấu hình dịch vụ   |
|      |                                                   | và lập phương án khôi phục. Việc phân quyền theo tài khoản trong ứng dụng vẫn do nhóm  |
|      |                                                   | thiết kế và kiểm tra tại máy chủ.                                                      |
+------+---------------------------------------------------+----------------------------------------------------------------------------------------+
| 11   | Nhà cung cấp dịch vụ trí tuệ nhân tạo (nếu sử     | Tham gia khi nhóm dùng dịch vụ bên ngoài để xử lý nội dung ảnh hoặc diễn giải yêu cầu  |
|      | dụng)                                             | hội thoại. Chất lượng xử lý, độ trễ, hạn mức yêu cầu và chi phí ảnh hưởng đến việc     |
|      |                                                   | chuẩn bị dữ liệu tìm kiếm, kết quả truy vấn và phản hồi của tác nhân.                  |
|      |                                                   |                                                                                        |
|      |                                                   | Chính sách đối với ảnh, mô tả và nội dung hội thoại gửi đi ảnh hưởng đến lựa chọn tích |
|      |                                                   | hợp và bảo vệ dữ liệu cá nhân. Nhóm cần xác định dữ liệu thực sự cần cung cấp, kiểm    |
|      |                                                   | soát đầu ra và xử lý khi dịch vụ lỗi; quyền tìm kiếm và thay đổi thư viện vẫn được     |
|      |                                                   | kiểm tra bởi máy chủ của hệ thống.                                                     |
+------+---------------------------------------------------+----------------------------------------------------------------------------------------+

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

#### 3.2.2. Đặc tả yêu cầu phi chức năng

Các yêu cầu áp dụng cho cả thao tác trực tiếp và thao tác qua tác nhân.

::: {.nfr-group}

**Bảo mật và quyền riêng tư**

- Ứng dụng và máy chủ giao tiếp qua HTTPS. Kết nối tới kho ảnh và dịch vụ AI phải được mã hóa. Máy chủ kiểm tra phiên và quyền sở hữu trước khi trả về hoặc thay đổi ảnh, album, kết quả tìm kiếm và hội thoại. Không cho phép truy cập dữ liệu tài khoản khác bằng cách thay mã định danh hoặc dùng đường dẫn ảnh công khai.
- Mật khẩu được lưu bằng hàm băm dành cho mật khẩu. Phiên hết hạn hoặc bị vô hiệu hóa phải bị từ chối. Khi đổi tài khoản, ứng dụng phải xóa dữ liệu riêng của tài khoản trước khỏi phần hiển thị và bộ nhớ đệm có thể truy cập.
- Khóa dịch vụ chỉ được giữ ở máy chủ. Dữ liệu gửi cho AI phải giới hạn ở nội dung cần cho tác vụ. Không gửi mật khẩu, thông tin phiên hay khóa dịch vụ. Nhật ký kỹ thuật không lưu các thông tin xác thực này hoặc toàn bộ ảnh, hội thoại cá nhân.

:::

::: {.nfr-group}

**Toàn vẹn và nhất quán dữ liệu**

- Một ảnh chỉ được báo lưu thành công khi có tệp hoàn chỉnh và bản ghi truy xuất tương ứng. Lỗi giữa hai bước phải được ghi nhận để xử lý, không tạo ảnh hỏng trong thư viện. Dung lượng tính theo tệp đã lưu, không tính lặp khi ảnh thuộc nhiều album và không vượt hạn mức khi nhiều lượt tải chạy đồng thời.
- Sau khi báo xóa ảnh thành công, ảnh không còn được trả về trong thư viện, album hoặc tìm kiếm. Xóa album và gỡ ảnh khỏi album chỉ xóa quan hệ tổ chức, giữ tệp gốc và dung lượng của ảnh đó.
- Trạng thái lưu ảnh phải độc lập với trạng thái xử lý tìm kiếm. Lỗi xử lý nội dung không làm mất ảnh đã lưu và không ngăn xem, đổi tên hoặc xóa ảnh khi dịch vụ thư viện vẫn hoạt động.

:::

::: {.nfr-group}

**Chất lượng tìm kiếm**

- Mọi ảnh trả về phải thỏa tất cả bộ lọc đang áp dụng. Ngày chụp và ngày tải lên là khác nhau, ảnh thiếu metadata tương ứng bị loại khỏi bộ lọc đó. Địa điểm suy từ cảnh vật không được dùng như vị trí chụp đã xác minh.

:::

::: {.nfr-group}

**Độ tin cậy và an toàn thao tác**

- Mỗi xác nhận qua tác nhân chỉ cho phép thực hiện đúng thao tác, đối tượng và nội dung đã hiển thị. Máy chủ phải kiểm tra lại quyền và dữ liệu trước khi ghi. Nếu nội dung thực hiện thay đổi, phải lấy xác nhận mới. Đầu ra của mô hình không được bỏ qua các bước kiểm tra này.
- Gửi lại cùng một xác nhận sau mất mạng không được tạo thêm album hoặc lặp thay đổi đã thành công. Hệ thống phải lưu được trạng thái tác vụ để kiểm tra kết quả và chỉ tiếp tục phần còn thiếu. Tác nhân chỉ báo hoàn tất theo trạng thái thực tế đó.

:::

::: {.nfr-group}

**Hiệu năng và khả năng đáp ứng**

Các mốc phản hồi giao diện được vận dụng từ [hướng dẫn của Nielsen Norman Group](https://www.nngroup.com/articles/response-times-3-important-limits/). Chúng áp dụng cho phản hồi và thông báo trạng thái, không phải thời gian hoàn tất xử lý mạng hay AI.

| Tình huống | Yêu cầu phản hồi |
|---|---|
| Chọn ảnh hoặc thay đổi điều kiện trên giao diện | Thể hiện lựa chọn trong tối đa 0,1 giây. |
| Gửi yêu cầu tải ảnh, tìm kiếm hoặc hội thoại | Hiển thị trạng thái đang gửi hoặc đang xử lý trong tối đa 1 giây, không chờ máy chủ trả kết quả. |
| Tác vụ kéo dài hơn 10 giây | Tiếp tục báo trạng thái hoặc bước đang thực hiện. Cho phép rời màn hình và xem lại kết quả mà không gửi lặp tác vụ. |

- Danh sách dùng ảnh thu nhỏ và tải theo từng phần. Tải ảnh và xử lý AI không khóa giao diện. Lời gọi dịch vụ phải có giới hạn chờ theo cấu hình của phương án tích hợp. Khi hết thời gian chờ, ứng dụng phải báo lỗi hoặc trạng thái chưa rõ kết quả. Với thao tác ghi, phải kiểm tra trạng thái trước khi cho thực hiện lại.

:::

::: {.nfr-group}

**Tính dễ sử dụng và tương thích**

- Ứng dụng phải phân biệt ảnh đang tải, đã lưu nhưng chưa sẵn sàng tìm kiếm và đã xử lý xong. Phân biệt kết quả rỗng với lỗi truy vấn. Khi thử lại, giữ mô tả, bộ lọc và tin nhắn đã nhập. Kết quả đến muộn của lượt tìm trước không ghi đè lượt mới.
- Giao diện tiếng Việt phải thích ứng với kích thước cửa sổ trên điện thoại và máy tính bảng. Tên ảnh, điều kiện tìm và nội dung xác nhận phải đọc được ở cỡ chữ lớn nhất hệ thống hỗ trợ, gồm mức 200% trên Android 14 trở lên theo [hướng dẫn Android](https://developer.android.com/about/versions/14/summary). Nút xác nhận, hủy không bị che hoặc nằm ngoài vùng có thể cuộn tới.

:::

::: {.nfr-group}

**Bảo trì và vận hành**

- Hạn mức, định dạng và kích thước ảnh, thời gian chờ và thông tin kết nối được quản lý bằng cấu hình. Nhật ký lỗi phải xác định được thời điểm, mã tác vụ và bước thất bại để đối chiếu tệp ảnh, bản ghi và dung lượng. Tuân thủ yêu cầu bảo mật ở trên.

:::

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

## 5. Bản mẫu (Prototype)

*Nhóm sinh viên trình bày hình vẽ prototype, wireframe của phần mềm ở mục này, có thể sử dụng các công cụ Pencil, Axure RP, Balsamiq Mockups, ... để thực hiện.*

[Hình prototype, wireframe]


<!-- Khi bổ sung nhiều hình, nhóm theo chức năng và ghi tên hoặc Use Case liên quan.
     Chưa cần mã màn hình riêng. -->
