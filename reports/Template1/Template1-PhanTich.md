---
lang: vi
---

# PHÂN TÍCH YÊU CẦU

**Tên đề tài:** HỆ THỐNG LƯU TRỮ HÌNH ẢNH TÍCH HỢP TÁC NHÂN THÔNG MINH PHỤC VỤ TRUY VẤN DỮ LIỆU

**Môn học:** Nhập môn Công nghệ phần mềm

**Nhóm:** 10

## 1. Bảng đánh giá thành viên

| MSSV | Họ tên | % đóng góp (tối đa 100%) | Chữ ký |
|---|---|:---:|---|
| 24120505 | Ngô Nguyễn Đông Quân |  |  |
| 24120499 | Nguyễn Phạm Xuân Cương |  |  |
| 24120501 | Nguyễn Lê Thanh Huy |  |  |
| 24120214 | Nguyễn Ngọc Phúc |  |  |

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

::: {#functional-table .functional}

+---------------------+-------------------------+--------------------------------------------------------+
| Nhóm                | Chức năng               | Chi tiết                                               |
+=====================+=========================+========================================================+
| Quản lý tài khoản   | 1\. Đăng ký tài khoản   | **a) Thông tin bắt buộc**                              |
| và quyền truy cập   |                         |                                                        |
|                     |                         | - Họ và tên, email, mật khẩu và nhập lại mật khẩu.     |
|                     |                         |                                                        |
|                     |                         | **b) Kiểm tra thông tin**                              |
|                     |                         |                                                        |
|                     |                         | - Họ và tên không được để trống hoặc chỉ có khoảng     |
|                     |                         |   trắng. Bỏ khoảng trắng ở đầu và cuối trước khi lưu.  |
|                     |                         |                                                        |
|                     |                         | - Email không được để trống, có phần tên trước dấu @   |
|                     |                         |   và tên miền sau dấu @, không chứa khoảng trắng (ví   |
|                     |                         |   dụ: ten@example.com).                                |
|                     |                         |                                                        |
|                     |                         | - Email chưa được dùng để đăng ký tài khoản khác.      |
|                     |                         |                                                        |
|                     |                         | - Mật khẩu có ít nhất 8 ký tự, gồm chữ hoa, chữ thường |
|                     |                         |   và số. Phần nhập lại phải khớp với mật khẩu.         |
|                     |                         |                                                        |
|                     |                         | **c) Xác nhận email**                                  |
|                     |                         |                                                        |
|                     |                         | - Khi thông tin đăng ký hợp lệ, hệ thống gửi mã xác    |
|                     |                         |   thực đến email người dùng đã nhập.                   |
|                     |                         |                                                        |
|                     |                         | - Người dùng nhập mã để xác nhận email. Mã có thời hạn |
|                     |                         |   và dùng một lần.                                     |
|                     |                         |                                                        |
|                     |                         | - Nếu nhập sai mã, hệ thống báo lỗi và yêu cầu nhập    |
|                     |                         |   lại.                                                 |
|                     |                         |                                                        |
|                     |                         | - Nếu chưa nhận được mã, người dùng chọn “Gửi lại mã”  |
|                     |                         |   để nhận mã mới qua email.                            |
|                     |                         |                                                        |
|                     |                         | - Nếu mã hết hạn, người dùng có thể yêu cầu gửi mã     |
|                     |                         |   mới.                                                 |
|                     |                         |                                                        |
|                     |                         | **d) Kết quả đăng ký**                                 |
|                     |                         |                                                        |
|                     |                         | - Nếu xảy ra lỗi, thông báo rõ lỗi (thiếu thông        |
|                     |                         |   tin/email không hợp lệ/email đã tồn tại/mật khẩu     |
|                     |                         |   không hợp lệ/nhập lại không khớp) để người dùng sửa. |
|                     |                         |                                                        |
|                     |                         | - Sau khi xác nhận mã đúng, tạo tài khoản, thư viện và |
|                     |                         |   hạn mức lưu trữ riêng rồi thông báo đăng ký thành    |
|                     |                         |   công.                                                |
|                     +-------------------------+--------------------------------------------------------+
|                     | 2\. Đăng nhập và khôi   | **a) Đăng nhập bằng email và mật khẩu**                |
|                     | phục mật khẩu           |                                                        |
|                     |                         | - Người dùng nhập email và mật khẩu đã đăng ký, không  |
|                     |                         |   được để trống.                                       |
|                     |                         |                                                        |
|                     |                         | - Hệ thống đối chiếu với tài khoản đã đăng ký. Nếu     |
|                     |                         |   đúng, người dùng được truy cập thư viện của mình.    |
|                     |                         |                                                        |
|                     |                         | - Nếu thông tin không đúng, hiển thị “Email hoặc mật   |
|                     |                         |   khẩu không đúng”.                                    |
|                     |                         |                                                        |
|                     |                         | **b) Đăng nhập bằng Google**                           |
|                     |                         |                                                        |
|                     |                         | - Người dùng chọn “Tiếp tục với Google”, chọn tài      |
|                     |                         |   khoản và hoàn tất xác thực với Google.               |
|                     |                         |                                                        |
|                     |                         | - Sau khi xác minh kết quả từ Google, hệ thống mở tài  |
|                     |                         |   khoản đã liên kết. Nếu chưa có tài khoản tương ứng,  |
|                     |                         |   tạo tài khoản, thư viện và hạn mức riêng.            |
|                     |                         |                                                        |
|                     |                         | - Nếu email Google trùng tài khoản chưa liên kết,      |
|                     |                         |   người dùng có thể xác thực tài khoản hiện có để liên |
|                     |                         |   kết, hoặc hủy và đăng nhập bằng email/mật khẩu.      |
|                     |                         |                                                        |
|                     |                         | - Nếu hủy liên kết, tài khoản và thư viện giữ nguyên,  |
|                     |                         |   không tạo thêm tài khoản trùng email.                |
|                     |                         |                                                        |
|                     |                         | **c) Khôi phục mật khẩu**                              |
|                     |                         |                                                        |
|                     |                         | - Người dùng chọn “Quên mật khẩu” và nhập email đã     |
|                     |                         |   đăng ký. Hệ thống gửi mã xác thực đến email đó.      |
|                     |                         |                                                        |
|                     |                         | - Sau khi xác thực mã thành công, người dùng đặt mật   |
|                     |                         |   khẩu mới hợp lệ và nhập lại để xác nhận.             |
|                     |                         |                                                        |
|                     |                         | - Sau khi đổi thành công, đăng nhập lại bằng mật khẩu  |
|                     |                         |   mới.                                                 |
|                     +-------------------------+--------------------------------------------------------+
|                     | 3\. Đăng xuất           | - Người dùng đã đăng nhập có thể chọn “Đăng xuất” để   |
|                     |                         |   kết thúc việc sử dụng tài khoản trên thiết bị hiện   |
|                     |                         |   tại.                                                 |
|                     |                         |                                                        |
|                     |                         | - Ứng dụng trở về màn hình đăng nhập và yêu cầu đăng   |
|                     |                         |   nhập lại trước khi xem dữ liệu cá nhân.              |
|                     |                         |                                                        |
|                     |                         | - Đăng xuất không xóa tài khoản, ảnh hoặc album.       |
|                     +-------------------------+--------------------------------------------------------+
|                     | 4\. Kiểm tra quyền truy | - Người dùng phải đăng nhập trước khi truy cập dữ liệu |
|                     | cập                     |   cá nhân. Nếu chưa đăng nhập hoặc phiên đã hết hạn,   |
|                     |                         |   ứng dụng yêu cầu đăng nhập lại.                      |
|                     |                         |                                                        |
|                     |                         | - Backend kiểm tra tài khoản và quyền sở hữu trước mỗi |
|                     |                         |   thao tác với ảnh, album hoặc dung lượng. Người dùng  |
|                     |                         |   chỉ được xem và quản lý dữ liệu của mình.            |
|                     |                         |                                                        |
|                     |                         | - Yêu cầu truy cập dữ liệu tài khoản khác sẽ bị từ     |
|                     |                         |   chối, kể cả khi người dùng biết mã ảnh hoặc album.   |
|                     |                         |                                                        |
|                     |                         | - Các thao tác qua tác nhân thông minh cũng tuân theo  |
|                     |                         |   quy tắc trên. Tác nhân chỉ gọi chức năng Backend cho |
|                     |                         |   phép, không truy cập trực tiếp kho dữ liệu.          |
|                     +-------------------------+--------------------------------------------------------+
|                     | 5\. Quản lý tài khoản   | **a) Đổi tên hiển thị**                                |
|                     |                         |                                                        |
|                     |                         | - Người dùng nhập tên mới, không được để trống hoặc    |
|                     |                         |   chỉ có khoảng trắng. Bỏ khoảng trắng đầu và cuối     |
|                     |                         |   trước khi lưu.                                       |
|                     |                         |                                                        |
|                     |                         | - Đổi tên trong ứng dụng không thay đổi email đăng     |
|                     |                         |   nhập hoặc hồ sơ Google.                              |
|                     |                         |                                                        |
|                     |                         | **b) Thiết lập và đổi mật khẩu**                       |
|                     |                         |                                                        |
|                     |                         | - Đổi mật khẩu: nhập mật khẩu hiện tại, mật khẩu mới   |
|                     |                         |   và xác nhận mật khẩu mới. Mật khẩu hiện tại phải     |
|                     |                         |   đúng.                                                |
|                     |                         |                                                        |
|                     |                         | - Thiết lập mật khẩu cho tài khoản Google: chọn “Thiết |
|                     |                         |   lập mật khẩu”, nhập mã xác thực gửi đến email của    |
|                     |                         |   tài khoản rồi đặt mật khẩu mới.                      |
|                     |                         |                                                        |
|                     |                         | - Mật khẩu mới hợp lệ, phần xác nhận phải khớp.        |
|                     |                         |                                                        |
|                     |                         | - Sau khi thiết lập, người dùng có thể đăng nhập bằng  |
|                     |                         |   Google hoặc email/mật khẩu vào cùng tài khoản và thư |
|                     |                         |   viện. Mật khẩu này không thay đổi mật khẩu Google.   |
|                     |                         |                                                        |
|                     |                         | **c) Đổi ảnh đại diện**                                |
|                     |                         |                                                        |
|                     |                         | - Người dùng chọn một ảnh PNG, JPG hoặc JPEG. Hệ thống |
|                     |                         |   kiểm tra ảnh có đọc được hay không trước khi lưu.    |
|                     |                         |                                                        |
|                     |                         | - Nếu ảnh không hợp lệ hoặc không lưu được, báo lỗi và |
|                     |                         |   giữ ảnh đại diện hiện tại.                           |
|                     |                         |                                                        |
|                     |                         | **d) Email đăng nhập**                                 |
|                     |                         |                                                        |
|                     |                         | - Không hỗ trợ thay đổi email đã đăng ký.              |
+---------------------+-------------------------+--------------------------------------------------------+
| Lưu trữ và quản lý  | 1\. Tải ảnh lên         | **a) Chọn ảnh tải lên**                                |
| thư viện ảnh        |                         |                                                        |
|                     |                         | - Người dùng chọn một hoặc nhiều ảnh từ thiết bị       |
|                     |                         |   Android. Các định dạng được hỗ trợ gồm PNG, JPG và   |
|                     |                         |   JPEG.                                                |
|                     |                         |                                                        |
|                     |                         | - Hệ thống kiểm tra tệp ảnh không bị hỏng, có thể mở   |
|                     |                         |   để hiển thị và tài khoản còn đủ dung lượng để lưu.   |
|                     |                         |                                                        |
|                     |                         | **b) Kết quả tải lên**                                 |
|                     |                         |                                                        |
|                     |                         | - Hiển thị trạng thái tải và kết quả riêng từng ảnh.   |
|                     |                         |   Chỉ báo thành công khi tệp và thông tin ảnh đã được  |
|                     |                         |   lưu, sau đó cập nhật dung lượng.                     |
|                     |                         |                                                        |
|                     |                         | - Nếu ảnh không hợp lệ, không đủ dung lượng hoặc tải   |
|                     |                         |   thất bại, báo rõ lý do để người dùng chọn lại hoặc   |
|                     |                         |   thử lại.                                             |
|                     |                         |                                                        |
|                     |                         | - Ảnh chưa xử lý xong vẫn xem được trong thư viện      |
|                     |                         |   nhưng chưa xuất hiện trong kết quả tìm kiếm.         |
|                     +-------------------------+--------------------------------------------------------+
|                     | 2\. Xem ảnh và thông    | **a) Xem thư viện và thông tin ảnh**                   |
|                     | tin                     |                                                        |
|                     |                         | - Hiển thị ảnh đã lưu thành công của tài khoản hiện    |
|                     |                         |   tại, gồm ảnh xem trước và tên.                       |
|                     |                         |                                                        |
|                     |                         | - Khi mở ảnh, người dùng xem được nội dung, tên, dung  |
|                     |                         |   lượng, kích thước và ngày tải lên.                   |
|                     |                         |                                                        |
|                     |                         | - Ngày chụp và địa điểm được hiển thị nếu có thông     |
|                     |                         |   tin. Nếu thiếu, ghi “Chưa có thông tin”, không dùng  |
|                     |                         |   ngày tải lên thay ngày chụp.                         |
|                     |                         |                                                        |
|                     |                         | - Nếu ảnh không còn hoặc không tải được, ứng dụng báo  |
|                     |                         |   lỗi.                                                 |
|                     |                         |                                                        |
|                     |                         | **b) Yêu thích**                                       |
|                     |                         |                                                        |
|                     |                         | - Người dùng đánh dấu hoặc bỏ đánh dấu ảnh và xem      |
|                     |                         |   riêng các ảnh đã yêu thích.                          |
|                     |                         |                                                        |
|                     |                         | - Đánh dấu yêu thích không tạo bản sao, không xóa ảnh  |
|                     |                         |   gốc và không thay đổi dung lượng.                    |
|                     |                         |                                                        |
|                     |                         | **c) Kỷ niệm**                                         |
|                     |                         |                                                        |
|                     |                         | - Tập hợp ảnh có ngày chụp cùng ngày, tháng vào 1, 2,  |
|                     |                         |   5 hoặc 10 năm trước, chia theo từng mốc năm.         |
|                     |                         |                                                        |
|                     |                         | - Không đưa ảnh thiếu ngày chụp vào Kỷ niệm. Nếu không |
|                     |                         |   có ảnh phù hợp, hiển thị “Chưa có kỷ niệm”.          |
|                     +-------------------------+--------------------------------------------------------+
|                     | 3\. Quản lý ảnh         | **a) Đổi tên ảnh**                                     |
|                     |                         |                                                        |
|                     |                         | - Người dùng chọn ảnh và nhập tên mới, không được để   |
|                     |                         |   trống hoặc chỉ có khoảng trắng. Bỏ khoảng trắng đầu  |
|                     |                         |   và cuối trước khi lưu.                               |
|                     |                         |                                                        |
|                     |                         | - Tên ảnh mới không được trùng với tên ảnh khác trong  |
|                     |                         |   thư viện của tài khoản.                              |
|                     |                         |                                                        |
|                     |                         | - Nếu tên không hợp lệ hoặc không lưu được, báo lỗi và |
|                     |                         |   giữ tên cũ.                                          |
|                     |                         |                                                        |
|                     |                         | **b) Xóa ảnh**                                         |
|                     |                         |                                                        |
|                     |                         | - Người dùng chọn ảnh. Ứng dụng hiển thị ảnh cần xóa   |
|                     |                         |   và cho biết ảnh cũng sẽ bị loại khỏi các album liên  |
|                     |                         |   quan.                                                |
|                     |                         |                                                        |
|                     |                         | - Nếu người dùng xác nhận, hệ thống kiểm tra quyền rồi |
|                     |                         |   xóa ảnh, thông tin ảnh, các liên kết album và trạng  |
|                     |                         |   thái yêu thích. Nếu hủy, giữ nguyên dữ liệu.         |
|                     |                         |                                                        |
|                     |                         | - Thông báo xóa thành công và cập nhật dung lượng sau  |
|                     |                         |   khi xóa xong. Nếu chưa xóa được, báo lỗi để người    |
|                     |                         |   dùng biết thao tác chưa hoàn tất.                    |
|                     +-------------------------+--------------------------------------------------------+
|                     | 4\. Quản lý album       | **a) Tạo album**                                       |
|                     |                         |                                                        |
|                     |                         | - Người dùng đặt tên cho album. Tên không được để      |
|                     |                         |   trống, chỉ gồm khoảng trắng hoặc trùng với tên album |
|                     |                         |   khác trong tài khoản.                                |
|                     |                         |                                                        |
|                     |                         | - Có thể thêm ảnh từ thư viện của mình ngay khi tạo    |
|                     |                         |   album hoặc tạo album trống rồi thêm ảnh sau.         |
|                     |                         |                                                        |
|                     |                         | **b) Xem và đổi tên album**                            |
|                     |                         |                                                        |
|                     |                         | - Người dùng xem danh sách album của mình và mở album  |
|                     |                         |   để xem các ảnh bên trong. Album chưa có ảnh được     |
|                     |                         |   hiển thị ở trạng thái trống.                         |
|                     |                         |                                                        |
|                     |                         | - Người dùng có thể đổi tên album. Tên mới phải hợp    |
|                     |                         |   lệ. Các ảnh trong album vẫn giữ nguyên.              |
|                     |                         |                                                        |
|                     |                         | - Nếu tên không hợp lệ hoặc không lưu được, báo lỗi và |
|                     |                         |   giữ tên cũ.                                          |
|                     |                         |                                                        |
|                     |                         | **c) Thêm ảnh vào album**                              |
|                     |                         |                                                        |
|                     |                         | - Người dùng có thể chọn một hoặc nhiều ảnh trong thư  |
|                     |                         |   viện để thêm vào album. Nếu ảnh đã có trong album    |
|                     |                         |   thì bỏ qua.                                          |
|                     |                         |                                                        |
|                     |                         | - Một ảnh có thể nằm trong nhiều album mà không tạo    |
|                     |                         |   thêm bản sao.                                        |
|                     |                         |                                                        |
|                     |                         | **d) Gỡ ảnh khỏi album**                               |
|                     |                         |                                                        |
|                     |                         | - Người dùng có thể chọn ảnh trong album để gỡ ra. Ảnh |
|                     |                         |   gốc vẫn được giữ trong thư viện và các album khác.   |
|                     |                         |                                                        |
|                     |                         | **e) Xóa album**                                       |
|                     |                         |                                                        |
|                     |                         | - Người dùng có thể xóa album. Ứng dụng yêu cầu xác    |
|                     |                         |   nhận trước khi thực hiện.                            |
|                     |                         |                                                        |
|                     |                         | - Nếu xác nhận, album được xóa, còn ảnh vẫn ở trong    |
|                     |                         |   thư viện và các album khác. Nếu hủy, album được giữ  |
|                     |                         |   nguyên.                                              |
|                     |                         |                                                        |
|                     |                         | - Sau khi xóa, ứng dụng thông báo kết quả và cập nhật  |
|                     |                         |   danh sách album.                                     |
|                     +-------------------------+--------------------------------------------------------+
|                     | 5\. Quản lý dung lượng  | - Người dùng xem được dung lượng đã dùng, còn lại,     |
|                     | lưu trữ                 |   giới hạn gói và số ảnh đã lưu của tài khoản mình.    |
|                     |                         |                                                        |
|                     |                         | - Cập nhật dung lượng sau khi tải lên hoặc xóa ảnh     |
|                     |                         |   thành công.                                          |
|                     |                         |                                                        |
|                     |                         | - Nếu không đủ dung lượng để lưu ảnh mới, từ chối tải  |
|                     |                         |   ảnh đó và cho biết cần giải phóng thêm bao nhiêu.    |
|                     |                         |                                                        |
|                     |                         | - Đổi tên hoặc sắp xếp album không làm thay đổi dung   |
|                     |                         |   lượng ảnh gốc. Dung lượng chỉ được giải phóng khi    |
|                     |                         |   ảnh đã được xóa khỏi thư viện.                       |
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

Sơ đồ Use Case chưa được bổ sung.

### 4.2. Đặc tả Use Case

#### 4.2.1. Đăng ký tài khoản

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U001                                                                   |
+============================+========================================================================+
| Tên Use Case               | Đăng ký tài khoản                                                      |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng đăng ký tài khoản và xác nhận email bằng mã được gửi đến    |
|                            | email đã nhập.                                                         |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng mới.                                                        |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng chưa đăng nhập vào hệ thống.                              |
|                            |                                                                        |
|                            | - Thiết bị có kết nối Internet.                                        |
|                            |                                                                        |
|                            | - Người dùng có thể truy cập chức năng đăng ký tài khoản.              |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Email được xác nhận trước khi hoàn tất đăng ký.                      |
|                            |                                                                        |
|                            | - Tài khoản được tạo, có thư viện và hạn mức lưu trữ riêng.            |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng chọn đăng ký tài khoản.                                  |
|                            |                                                                        |
|                            | 2. Hệ thống yêu cầu họ và tên, email, mật khẩu và nhập lại mật khẩu.   |
|                            |                                                                        |
|                            | 3. Người dùng điền thông tin rồi nhấn “Tạo tài khoản”.                 |
|                            |                                                                        |
|                            | 4. Hệ thống kiểm tra họ tên không trống hoặc toàn khoảng trắng, bỏ     |
|                            |    khoảng trắng đầu/cuối. Email có dạng ten@tenmien.com. Mật khẩu có   |
|                            |    ít nhất 8 ký tự, gồm chữ hoa, chữ thường và số. Phần nhập lại phải  |
|                            |    khớp.                                                               |
|                            |                                                                        |
|                            | 5. Hệ thống kiểm tra email chưa được dùng để đăng ký tài khoản khác.   |
|                            |                                                                        |
|                            | 6. Hệ thống gửi mã xác thực đến email đã nhập và yêu cầu người dùng    |
|                            |    nhập mã.                                                            |
|                            |                                                                        |
|                            | 7. Người dùng nhập mã nhận được rồi nhấn “Xác nhận”.                   |
|                            |                                                                        |
|                            | 8. Hệ thống kiểm tra mã đúng với email đăng ký và còn hiệu lực.        |
|                            |                                                                        |
|                            | 9. Hệ thống tạo tài khoản, thư viện và hạn mức riêng, đánh dấu mã đã   |
|                            |    dùng rồi thông báo đăng ký thành công.                              |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a, 7a. Nếu người dùng hủy trước khi xác nhận xong, đăng ký chưa hoàn  |
|                            |    tất.                                                                |
|                            |                                                                        |
|                            | 4a. Nếu thiếu thông tin, email hoặc mật khẩu không hợp lệ hay nhập lại |
|                            |    không khớp, hệ thống báo lỗi để người dùng sửa tại bước 3.          |
|                            |                                                                        |
|                            | 5a. Nếu email đã được sử dụng, hệ thống hiển thị “Email đã được sử     |
|                            |    dụng”.                                                              |
|                            |                                                                        |
|                            | 6a. Nếu chưa gửi được mã, hệ thống báo lỗi để người dùng thử lại.      |
|                            |                                                                        |
|                            | 8a. Nếu mã sai, hệ thống báo lỗi và yêu cầu nhập lại tại bước 7.       |
|                            |                                                                        |
|                            | 7b. Nếu chưa nhận được mã, người dùng chọn “Gửi lại mã”. Hệ thống gửi  |
|                            |    mã mới và mã cũ hết hiệu lực.                                       |
|                            |                                                                        |
|                            | 8b. Nếu mã hết hạn hoặc đã dùng, hệ thống yêu cầu người dùng nhận mã   |
|                            |    mới.                                                                |
|                            |                                                                        |
|                            | 9a. Nếu không tạo được tài khoản hoặc thư viện, hệ thống báo đăng ký   |
|                            |    chưa thành công.                                                    |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: thông tin đăng ký được gửi qua kết nối an toàn. Mật khẩu    |
|                            |   được lưu dưới dạng mã băm và không xuất hiện trong nhật ký.          |
|                            |                                                                        |
|                            | - Tính nhất quán: mỗi tài khoản có thư viện và hạn mức lưu trữ riêng.  |
|                            |   Mỗi email được dùng để đăng ký một tài khoản.                        |
|                            |                                                                        |
|                            | - Dễ sử dụng: thông báo lỗi rõ ràng, cho biết thông tin nào cần sửa.   |
|                            |                                                                        |
|                            | - Xác nhận email: mã gắn với email và yêu cầu đăng ký, có thời hạn và  |
|                            |   dùng một lần. Gửi mã mới làm mã cũ hết hiệu lực; không ghi mã xác    |
|                            |   thực vào nhật ký.                                                    |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.2. Đăng nhập

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U002                                                                   |
+============================+========================================================================+
| Tên Use Case               | Đăng nhập                                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng có thể đăng nhập bằng email và mật khẩu hoặc bằng Google để |
|                            | sử dụng thư viện ảnh của mình.                                         |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng; Google là bên cung cấp dịch vụ xác thực cho phương thức    |
|                            | đăng nhập Google.                                                      |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Thiết bị có kết nối Internet.                                        |
|                            |                                                                        |
|                            | - Người dùng có tài khoản ứng dụng để đăng nhập bằng mật khẩu hoặc tài |
|                            |   khoản Google để dùng phương thức Google.                             |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Người dùng đăng nhập thành công và được mở thư viện cá nhân.         |
|                            |                                                                        |
|                            | - Các thao tác sau đó được gắn với tài khoản vừa đăng nhập.            |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Đăng nhập bằng email và mật khẩu.                                   |
|                            |                                                                        |
|                            | 1.1. Người dùng chọn đăng nhập bằng email, nhập email và mật khẩu rồi  |
|                            |    nhấn “Đăng nhập”.                                                   |
|                            |                                                                        |
|                            | 1.2. Hệ thống đối chiếu email và mật khẩu với tài khoản đã đăng ký.    |
|                            |                                                                        |
|                            | 1.3. Nếu hợp lệ, hệ thống thiết lập phiên đăng nhập và mở thư viện cá  |
|                            |    nhân.                                                               |
|                            |                                                                        |
|                            | 2. Đăng nhập bằng Google.                                              |
|                            |                                                                        |
|                            | 2.1. Người dùng chọn “Tiếp tục với Google”.                            |
|                            |                                                                        |
|                            | 2.2. Google cho phép người dùng chọn tài khoản và hoàn tất xác thực,   |
|                            |    đồng ý chia sẻ thông tin cơ bản khi được yêu cầu.                   |
|                            |                                                                        |
|                            | 2.3. Hệ thống xác minh kết quả xác thực nhận được từ Google.           |
|                            |                                                                        |
|                            | 2.4. Hệ thống tìm tài khoản ứng dụng đã liên kết với tài khoản Google  |
|                            |    được chọn.                                                          |
|                            |                                                                        |
|                            | 2.5. Nếu đã liên kết, hệ thống dùng tài khoản và thư viện hiện có. Nếu |
|                            |    chưa có tài khoản tương ứng, hệ thống tạo tài khoản, thư viện và    |
|                            |    hạn mức riêng.                                                      |
|                            |                                                                        |
|                            | 2.6. Hệ thống hoàn tất đăng nhập và mở thư viện của người dùng.        |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 1.1a. Nếu chưa có tài khoản và muốn dùng email, người dùng đăng ký     |
|                            |    theo U001.                                                          |
|                            |                                                                        |
|                            | 1.1b. Nếu quên mật khẩu ứng dụng, người dùng chọn “Quên mật khẩu” và   |
|                            |    thực hiện U003.                                                     |
|                            |                                                                        |
|                            | 1.2a. Nếu thiếu thông tin, ứng dụng yêu cầu bổ sung tại bước 1.1.      |
|                            |                                                                        |
|                            | 1.2b. Nếu email hoặc mật khẩu không đúng, hiển thị “Email hoặc mật     |
|                            |    khẩu không đúng” và cho phép nhập lại.                              |
|                            |                                                                        |
|                            | 2.2a. Nếu người dùng hủy hoặc không đồng ý chia sẻ thông tin cần       |
|                            |    thiết, ứng dụng dừng đăng nhập Google, không tạo tài khoản hoặc     |
|                            |    phiên mới.                                                          |
|                            |                                                                        |
|                            | 2.3a. Nếu không xác minh được kết quả từ Google, hệ thống từ chối đăng |
|                            |    nhập và thông báo lỗi.                                              |
|                            |                                                                        |
|                            | 2.5a. Nếu email Google trùng tài khoản chưa liên kết, người dùng có    |
|                            |    thể xác thực tài khoản hiện có để liên kết hoặc hủy và đăng nhập    |
|                            |    bằng email/mật khẩu. Nếu hủy, giữ nguyên tài khoản và thư viện,     |
|                            |    không tạo tài khoản trùng email.                                    |
|                            |                                                                        |
|                            | 1.2c, 2.2b, 2.3b. Nếu kết nối hoặc dịch vụ xác thực gặp lỗi, ứng dụng  |
|                            |    báo chưa thể đăng nhập và cho phép thử lại.                         |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: thông tin đăng nhập phải được mã hóa khi truyền. Mật khẩu   |
|                            |   được che mặc định, không xuất hiện trong log hay thông báo.          |
|                            |                                                                        |
|                            | - Quyền riêng tư: lỗi đăng nhập không được cho biết email có tồn tại   |
|                            |   hay mật khẩu là phần bị sai.                                         |
|                            |                                                                        |
|                            | - Quản lý phiên: thông tin đăng nhập lưu trên thiết bị phải được bảo   |
|                            |   vệ. Mỗi lần người dùng xem hoặc thay đổi dữ liệu, hệ thống kiểm tra  |
|                            |   tài khoản còn đăng nhập và có quyền truy cập dữ liệu đó.             |
|                            |                                                                        |
|                            | - Bảo mật với Google: Backend phải xác minh ID token trước khi tạo     |
|                            |   phiên, không chỉ tin email hoặc mã người dùng do ứng dụng gửi. Không |
|                            |   lưu hay ghi log token dưới dạng có thể lộ thông tin xác thực.        |
|                            |                                                                        |
|                            | - Phạm vi truy cập: chỉ yêu cầu thông tin phục vụ đăng nhập và hồ sơ   |
|                            |   cơ bản. Đăng nhập Google không tự cấp quyền truy cập Google Photos   |
|                            |   hoặc Google Drive.                                                   |
|                            |                                                                        |
|                            | - Tính nhất quán: tài khoản đã liên kết phải dẫn về cùng thư viện dù   |
|                            |   dùng email hay Google. Việc liên kết phải xác minh quyền sở hữu,     |
|                            |   không tạo hai thư viện cho cùng tài khoản đã liên kết.               |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.3. Khôi phục mật khẩu

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U003                                                                   |
+============================+========================================================================+
| Tên Use Case               | Khôi phục mật khẩu                                                     |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng xác nhận bằng mã gửi đến email đã đăng ký để đặt lại mật    |
|                            | khẩu.                                                                  |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng quên mật khẩu.                                              |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng có thể truy cập email đã đăng ký và thiết bị có kết nối   |
|                            |   Internet.                                                            |
|                            |                                                                        |
|                            | - Tài khoản đã có mật khẩu để đăng nhập bằng email.                    |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Mật khẩu mới được lưu sau khi mã và thông tin nhập hợp lệ.           |
|                            |                                                                        |
|                            | - Mã đã dùng hết hiệu lực; nếu đặt lại thất bại, mật khẩu hiện tại giữ |
|                            |   nguyên.                                                              |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng chọn “Quên mật khẩu”.                                    |
|                            |                                                                        |
|                            | 2. Người dùng nhập email đã đăng ký và gửi yêu cầu.                    |
|                            |                                                                        |
|                            | 3. Hệ thống gửi mã xác thực đến email của tài khoản có mật khẩu ứng    |
|                            |    dụng.                                                               |
|                            |                                                                        |
|                            | 4. Người dùng nhập mã nhận được và nhấn “Xác nhận”.                    |
|                            |                                                                        |
|                            | 5. Hệ thống kiểm tra mã đúng với email và yêu cầu khôi phục, còn hiệu  |
|                            |    lực và chưa sử dụng.                                                |
|                            |                                                                        |
|                            | 6. Người dùng nhập mật khẩu mới và xác nhận mật khẩu mới.              |
|                            |                                                                        |
|                            | 7. Hệ thống kiểm tra mật khẩu mới hợp lệ và phần xác nhận khớp.        |
|                            |                                                                        |
|                            | 8. Hệ thống lưu mật khẩu mới và đánh dấu mã đã dùng.                   |
|                            |                                                                        |
|                            | 9. Hệ thống thông báo thành công, hướng dẫn đăng nhập lại theo U002.   |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 2a. Nếu email trống hoặc sai định dạng, hệ thống báo lỗi để sửa tại    |
|                            |    bước 2.                                                             |
|                            |                                                                        |
|                            | 3a. Nếu email chưa được đăng ký, hệ thống thông báo “Email chưa được   |
|                            |    đăng ký” và không gửi mã xác thực.                                  |
|                            |                                                                        |
|                            | 3b. Nếu chưa gửi được mã, hệ thống báo lỗi và cho phép thử lại.        |
|                            |                                                                        |
|                            | 4a. Nếu chưa nhận được mã, người dùng chọn “Gửi lại mã”. Hệ thống gửi  |
|                            |    mã mới, mã cũ hết hiệu lực.                                         |
|                            |                                                                        |
|                            | 5a. Nếu mã sai, yêu cầu nhập lại tại bước 4.                           |
|                            |                                                                        |
|                            | 5b. Nếu mã hết hạn hoặc đã dùng, yêu cầu người dùng nhận mã mới.       |
|                            |                                                                        |
|                            | 7a. Nếu mật khẩu không hợp lệ hoặc phần xác nhận không khớp, yêu cầu   |
|                            |    nhập lại tại bước 6, không đổi mật khẩu hiện tại.                   |
|                            |                                                                        |
|                            | 8a. Nếu chưa lưu được mật khẩu mới, hệ thống báo lỗi thay vì thông báo |
|                            |    thành công.                                                         |
|                            |                                                                        |
|                            | 4b, 6a. Nếu người dùng hủy trước khi lưu mật khẩu mới, mật khẩu hiện   |
|                            |    tại được giữ nguyên.                                                |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: mã xác thực dùng để đặt lại mật khẩu cho tài khoản có email |
|                            |   nhận mã. Mã có thời hạn và dùng một lần.                             |
|                            |                                                                        |
|                            | - Quyền riêng tư: không ghi mật khẩu hoặc mã xác thực vào nhật ký hệ   |
|                            |   thống.                                                               |
|                            |                                                                        |
|                            | - Tính nhất quán: chỉ lưu mật khẩu mới sau khi xác nhận mã hợp lệ. Mã  |
|                            |   đã dùng không được sử dụng lại; gửi mã mới làm mã cũ hết hiệu lực.   |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.4. Đăng xuất

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U004                                                                   |
+============================+========================================================================+
| Tên Use Case               | Đăng xuất                                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng đăng xuất để kết thúc việc truy cập dữ liệu cá nhân trên    |
|                            | thiết bị hiện tại.                                                     |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | Ứng dụng đang lưu trạng thái đăng nhập của người dùng trên thiết bị    |
|                            | hiện tại.                                                              |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Trạng thái đăng nhập và thông tin xác thực đã lưu trên thiết bị được |
|                            |   xóa theo cơ chế quản lý phiên.                                       |
|                            |                                                                        |
|                            | - Ứng dụng trở về Đăng nhập. Tài khoản, ảnh và album đã lưu không thay |
|                            |   đổi.                                                                 |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng truy cập phần quản lý tài khoản.                         |
|                            |                                                                        |
|                            | 2. Người dùng chọn “Đăng xuất”.                                        |
|                            |                                                                        |
|                            | 3. Ứng dụng kết thúc trạng thái đăng nhập trên thiết bị, xóa thông tin |
|                            |    xác thực theo cơ chế quản lý phiên và ngừng hiển thị dữ liệu cá     |
|                            |    nhân.                                                               |
|                            |                                                                        |
|                            | 4. Người dùng phải đăng nhập lại trước khi tiếp tục truy cập thư viện. |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | Không áp dụng.                                                         |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: thông tin xác thực trên thiết bị phải được xóa theo cơ chế  |
|                            |   quản lý phiên. Mở lại ứng dụng hoặc quay về màn hình trước không     |
|                            |   được làm lộ dữ liệu cá nhân.                                         |
|                            |                                                                        |
|                            | - Độ tin cậy: người dùng vẫn có thể đăng xuất trên thiết bị khi mất    |
|                            |   kết nối mạng.                                                        |
|                            |                                                                        |
|                            | - Bảo toàn dữ liệu: đăng xuất không làm mất hay thay đổi tài khoản,    |
|                            |   ảnh và album đã lưu.                                                 |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.5. Cập nhật thông tin tài khoản

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U005                                                                   |
+============================+========================================================================+
| Tên Use Case               | Cập nhật thông tin tài khoản                                           |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng thay đổi tên hiển thị, ảnh đại diện, thiết lập hoặc đổi mật |
|                            | khẩu của tài khoản đang đăng nhập.                                     |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có kết nối Internet.                      |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Thông tin mới được lưu và hiển thị trên giao diện khi cập nhật thành |
|                            |   công.                                                                |
|                            |                                                                        |
|                            | - Đổi tên hiển thị không thay đổi email đăng nhập. Không hỗ trợ chức   |
|                            |   năng đổi email.                                                      |
|                            |                                                                        |
|                            | - Tên hiển thị và ảnh đại diện được chỉnh trong hồ sơ ứng dụng, không  |
|                            |   thay đổi hồ sơ Google.                                               |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Đổi tên hiển thị.                                                   |
|                            |                                                                        |
|                            | 1.1. Người dùng chọn thay đổi tên hiển thị.                            |
|                            |                                                                        |
|                            | 1.2. Người dùng nhập tên mới và xác nhận lưu.                          |
|                            |                                                                        |
|                            | 1.3. Hệ thống kiểm tra tên mới không trống hoặc toàn khoảng trắng, bỏ  |
|                            |    khoảng trắng đầu/cuối rồi lưu và thông báo kết quả.                 |
|                            |                                                                        |
|                            | 2. Thiết lập hoặc đổi mật khẩu ứng dụng.                               |
|                            |                                                                        |
|                            | 2.1. Đổi mật khẩu: người dùng nhập mật khẩu hiện tại, mật khẩu mới và  |
|                            |    phần xác nhận. Thiết lập mật khẩu cho tài khoản Google: người dùng  |
|                            |    chọn “Thiết lập mật khẩu”, nhập mã xác thực gửi đến email của tài   |
|                            |    khoản rồi nhập mật khẩu mới và phần xác nhận.                       |
|                            |                                                                        |
|                            | 2.2. Hệ thống kiểm tra mật khẩu hiện tại khi đổi mật khẩu hoặc mã xác  |
|                            |    thực còn hiệu lực, chưa sử dụng khi thiết lập lần đầu. Mật khẩu mới |
|                            |    phải hợp lệ, phần xác nhận phải khớp.                               |
|                            |                                                                        |
|                            | 2.3. Hệ thống lưu mật khẩu và thông báo thành công.                    |
|                            |                                                                        |
|                            | 3. Đổi ảnh đại diện.                                                   |
|                            |                                                                        |
|                            | 3.1. Người dùng chọn ảnh mới và xác nhận cập nhật.                     |
|                            |                                                                        |
|                            | 3.2. Hệ thống kiểm tra ảnh thuộc định dạng PNG, JPG hoặc JPEG, mở được |
|                            |    để hiển thị.                                                        |
|                            |                                                                        |
|                            | 3.3. Hệ thống lưu ảnh cùng thông tin hồ sơ và thông báo kết quả khi    |
|                            |    lưu xong.                                                           |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 1.3a. Nếu tên không hợp lệ, ứng dụng thông báo để sửa, giữ tên đã lưu  |
|                            |    và quay lại bước 1.2.                                               |
|                            |                                                                        |
|                            | 2.2a. Nếu mật khẩu hiện tại sai, hệ thống từ chối. Người dùng nhập lại |
|                            |    hoặc dùng U003 nếu quên mật khẩu.                                   |
|                            |                                                                        |
|                            | 2.2b. Nếu mật khẩu mới không hợp lệ hoặc xác nhận không khớp, ứng dụng |
|                            |    yêu cầu sửa tại bước 2.1. Giữ mật khẩu cũ.                          |
|                            |                                                                        |
|                            | 3.1a. Nếu người dùng hủy chọn ảnh, hệ thống giữ ảnh đại diện hiện tại. |
|                            |                                                                        |
|                            | 3.2a. Nếu tệp ảnh bị hỏng hoặc sai định dạng, hệ thống báo lỗi để chọn |
|                            |    lại ảnh.                                                            |
|                            |                                                                        |
|                            | 1.3c, 2.3a, 3.3a. Nếu cập nhật không thành công, hệ thống báo lỗi và   |
|                            |    giữ thông tin trước đó, không báo đã lưu thay đổi.                  |
|                            |                                                                        |
|                            | 1.2a, 2.1a. Nếu người dùng hủy trước khi lưu, hệ thống giữ nguyên      |
|                            |    thông tin hiện tại.                                                 |
|                            |                                                                        |
|                            | 2.1b. Nếu chưa xác nhận đúng mã gửi qua email, hệ thống chưa cho phép  |
|                            |    thiết lập mật khẩu.                                                 |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: người dùng phải được xác thực trước khi cập nhật hồ sơ và   |
|                            |   xác thực lại khi đổi mật khẩu. Mật khẩu được truyền an toàn, che mặc |
|                            |   định và không ghi vào log.                                           |
|                            |                                                                        |
|                            | - Tính nhất quán: giao diện chỉ hiển thị thay đổi đã lưu. Nếu lưu ảnh  |
|                            |   đại diện hoặc hồ sơ bị lỗi, thông báo lỗi.                           |
|                            |                                                                        |
|                            | - Dễ sử dụng: lỗi phải gắn với thông tin hoặc thao tác cần sửa. Hủy    |
|                            |   trước khi lưu không làm thay đổi thông tin hiện tại.                 |
|                            |                                                                        |
|                            | - Liên kết tài khoản: đăng nhập bằng Google hoặc email và mật khẩu đều |
|                            |   truy cập cùng tài khoản và thư viện. Mật khẩu Google vẫn giữ nguyên. |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.6. Tải ảnh lên

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U006                                                                   |
+============================+========================================================================+
| Tên Use Case               | Tải ảnh lên                                                            |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng tải ảnh PNG, JPG hoặc JPEG từ thiết bị Android lên thư viện |
|                            | và theo dõi kết quả từng ảnh.                                          |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập, phiên còn hiệu lực.                         |
|                            |                                                                        |
|                            | - Thiết bị có kết nối Internet.                                        |
|                            |                                                                        |
|                            | - Người dùng có quyền truy cập thư viện ảnh trên thiết bị.             |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Tệp và thông tin ảnh được lưu đầy đủ, dung lượng đã dùng được cập    |
|                            |   nhật.                                                                |
|                            |                                                                        |
|                            | - Người dùng nhận được kết quả tải lên của từng ảnh. Ảnh đã lưu có thể |
|                            |   xem trong thư viện; chỉ ảnh đã xử lý xong mới xuất hiện trong kết    |
|                            |   quả tìm kiếm.                                                        |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng chọn tải ảnh lên thư viện.                               |
|                            |                                                                        |
|                            | 2. Người dùng chọn một hoặc nhiều ảnh từ thiết bị. Hệ thống xác định   |
|                            |    số ảnh, tổng kích thước và dung lượng còn lại.                      |
|                            |                                                                        |
|                            | 3. Hệ thống kiểm tra ảnh thuộc định dạng PNG, JPG hoặc JPEG, tệp không |
|                            |    bị hỏng, mở được để hiển thị và tài khoản còn đủ dung lượng. Hệ     |
|                            |    thống kiểm tra tên ảnh với các ảnh trong thư viện và cùng lượt tải. |
|                            |                                                                        |
|                            | 4. Người dùng xác nhận tải lên. Hệ thống tải từng ảnh và hiển thị      |
|                            |    trạng thái.                                                         |
|                            |                                                                        |
|                            | 5. Hệ thống lưu tệp cùng thông tin ảnh, cập nhật dung lượng khi lưu    |
|                            |    xong rồi xử lý ảnh để phục vụ tìm kiếm.                             |
|                            |                                                                        |
|                            | 6. Hệ thống thông báo kết quả tải lên riêng từng ảnh, gồm ảnh đã lưu   |
|                            |    và ảnh thất bại.                                                    |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 2a. Nếu người dùng bỏ chọn ảnh hoặc hủy tải trước khi gửi yêu cầu, hệ  |
|                            |    thống không tải ảnh đó.                                             |
|                            |                                                                        |
|                            | 3a. Nếu tệp ảnh bị hỏng, không mở được hoặc không thuộc định dạng hỗ   |
|                            |    trợ, hệ thống từ chối ảnh đó và báo lý do.                          |
|                            |                                                                        |
|                            | 3b. Nếu không đủ dung lượng, hệ thống từ chối lưu ảnh và cho biết phần |
|                            |    dung lượng cần giải phóng. Người dùng có thể xóa ảnh không cần      |
|                            |    thiết rồi thử lại.                                                  |
|                            |                                                                        |
|                            | 3c. Nếu tên ảnh bị trùng, hệ thống tự thêm hậu tố (1), (2), (3),…      |
|                            |    trước phần mở rộng đến khi tên không còn trùng, ví dụ: anh.jpg →    |
|                            |    anh (1).jpg. Sau đó tiếp tục tải lên, không ghi đè ảnh đã có.       |
|                            |                                                                        |
|                            | 4a. Nếu không chọn ảnh, ứng dụng không gửi yêu cầu tải lên.            |
|                            |                                                                        |
|                            | 5a. Nếu chưa lưu được tệp hoặc thông tin ảnh, hệ thống báo tải thất    |
|                            |    bại, không tính ảnh đó là đã lưu thành công.                        |
|                            |                                                                        |
|                            | 6a. Nếu chỉ một phần ảnh được lưu, hệ thống báo rõ ảnh thành công và   |
|                            |    ảnh lỗi. Người dùng có thể thử lại riêng các ảnh lỗi, không tải lại |
|                            |    những ảnh đã lưu.                                                   |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: ảnh phải được mã hóa khi truyền và chỉ cho phép truy cập    |
|                            |   trong phạm vi tài khoản sở hữu. Backend kiểm tra cả nội dung tệp,    |
|                            |   không chỉ dựa vào đuôi tệp.                                          |
|                            |                                                                        |
|                            | - Tính nhất quán: tệp, thông tin ảnh và dung lượng phải khớp nhau. Các |
|                            |   lượt tải đồng thời không được làm vượt hạn mức. Ảnh lưu lỗi không    |
|                            |   được báo là đã tải thành công.                                       |
|                            |                                                                        |
|                            | - Dễ sử dụng: người dùng theo dõi được trạng thái tải và kết quả từng  |
|                            |   ảnh. Một ảnh tải lỗi không làm mất các ảnh đã lưu thành công.        |
|                            |                                                                        |
|                            | - Quyền truy cập thiết bị: ứng dụng cần được người dùng cho phép truy  |
|                            |   cập ảnh đã chọn trước khi tải lên.                                   |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.7. Xem thư viện, ảnh và kỷ niệm

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U007                                                                   |
+============================+========================================================================+
| Tên Use Case               | Xem thư viện, ảnh và kỷ niệm                                           |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng truy cập thư viện, xem ảnh và thông tin đi kèm, hoặc mở     |
|                            | danh mục Yêu thích và Kỷ niệm.                                         |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có kết nối Internet.                      |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Người dùng xem được ảnh và thông tin thuộc tài khoản của mình.       |
|                            |                                                                        |
|                            | - Việc xem không làm thay đổi ảnh, album hay dung lượng.               |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Truy cập thư viện và xem ảnh.                                       |
|                            |                                                                        |
|                            | 1.1. Người dùng mở thư viện. Hệ thống lấy các ảnh đã lưu của tài       |
|                            |    khoản.                                                              |
|                            |                                                                        |
|                            | 1.2. Hệ thống hiển thị danh sách ảnh và cho phép xem theo các danh     |
|                            |    mục.                                                                |
|                            |                                                                        |
|                            | 1.3. Người dùng chọn ảnh. Hệ thống hiển thị ảnh, tên, dung lượng, kích |
|                            |    thước, ngày tải lên, ngày chụp và địa điểm nếu có thông tin.        |
|                            |                                                                        |
|                            | 1.4. Người dùng có thể đánh dấu yêu thích theo U008, đổi tên theo U009 |
|                            |    hoặc xóa ảnh theo U010.                                             |
|                            |                                                                        |
|                            | 2. Xem ảnh yêu thích.                                                  |
|                            |                                                                        |
|                            | 2.1. Người dùng chọn danh mục Yêu thích. Hệ thống lấy các ảnh đã đánh  |
|                            |    dấu thuộc tài khoản hiện tại.                                       |
|                            |                                                                        |
|                            | 2.2. Người dùng chọn ảnh để xem theo bước 1.3.                         |
|                            |                                                                        |
|                            | 3. Xem kỷ niệm.                                                        |
|                            |                                                                        |
|                            | 3.1. Người dùng chọn danh mục Kỷ niệm. Hệ thống tìm ảnh chụp cùng      |
|                            |    ngày, tháng vào 1, 2, 5 hoặc 10 năm trước.                          |
|                            |                                                                        |
|                            | 3.2. Hệ thống chia kết quả theo từng mốc năm. Người dùng chọn ảnh để   |
|                            |    xem theo bước 1.3.                                                  |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 1.1a, 2.1a. Nếu thư viện hoặc danh mục Yêu thích chưa có ảnh, hệ thống |
|                            |    hiển thị danh sách trống.                                           |
|                            |                                                                        |
|                            | 1.3a. Nếu thiếu ngày chụp hoặc địa điểm, ứng dụng hiển thị “Chưa có    |
|                            |    thông tin”, không dùng ngày tải lên thay ngày chụp.                 |
|                            |                                                                        |
|                            | 3.1a. Nếu ảnh thiếu ngày chụp, không đưa vào Kỷ niệm.                  |
|                            |                                                                        |
|                            | 3.1b. Nếu không có ảnh phù hợp, hệ thống hiển thị “Chưa có kỷ niệm”.   |
|                            |                                                                        |
|                            | 1.1c, 1.3d, 2.1c, 3.1d. Nếu lỗi kết nối hoặc truy xuất, ứng dụng thông |
|                            |    báo và cho phép thử lại, không xem lỗi như danh sách rỗng.          |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Quyền riêng tư: ảnh gốc, ảnh xem trước và metadata chỉ được hiển thị |
|                            |   cho tài khoản có quyền. Khi đổi tài khoản, dữ liệu đệm của người     |
|                            |   trước không được hiển thị cho người sau.                             |
|                            |                                                                        |
|                            | - Sử dụng tài nguyên: danh sách được tải từng phần, chỉ tải nội dung   |
|                            |   ảnh khi cần thay vì lấy toàn bộ ảnh gốc cùng lúc. Ứng dụng hiển thị  |
|                            |   trạng thái đang tải.                                                 |
|                            |                                                                        |
|                            | - Độ chính xác: phân biệt ngày chụp với ngày tải lên. Kỷ niệm phải     |
|                            |   được tính theo cùng quy ước ngày và múi giờ của hệ thống, không đoán |
|                            |   thông tin còn thiếu.                                                 |
|                            |                                                                        |
|                            | - Dễ sử dụng: phân biệt danh sách trống, chưa có kỷ niệm và lỗi tải.   |
|                            |   Một ảnh tải lỗi không ngăn người dùng xem các ảnh khác.              |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.8. Đánh dấu hoặc bỏ yêu thích ảnh

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U008                                                                   |
+============================+========================================================================+
| Tên Use Case               | Đánh dấu hoặc bỏ yêu thích ảnh                                         |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng đánh dấu hoặc bỏ đánh dấu yêu thích cho một ảnh. Các ảnh đã |
|                            | đánh dấu được xem trong danh mục Yêu thích ở U007.                     |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có kết nối Internet.                      |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Ảnh được thêm vào hoặc bỏ khỏi danh mục Yêu thích theo trạng thái đã |
|                            |   lưu.                                                                 |
|                            |                                                                        |
|                            | - Ảnh gốc và dung lượng không thay đổi.                                |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng chọn một ảnh đã lưu trong thư viện.                      |
|                            |                                                                        |
|                            | 2. Người dùng nhấn biểu tượng yêu thích để đánh dấu hoặc bỏ đánh dấu   |
|                            |    hiện tại.                                                           |
|                            |                                                                        |
|                            | 3. Hệ thống lưu trạng thái mới. Danh mục Yêu thích theo U007 được cập  |
|                            |    nhật theo kết quả đã lưu.                                           |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a. Nếu lưu dữ liệu hoặc kết nối bị lỗi, ứng dụng thông báo và giữ     |
|                            |    trạng thái đã lưu trước đó. Không báo thay đổi "Đã lưu thành công". |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: Backend kiểm tra quyền sở hữu ảnh trước mỗi lần đánh dấu    |
|                            |   hoặc bỏ đánh dấu.                                                    |
|                            |                                                                        |
|                            | - Bảo toàn dữ liệu: thao tác yêu thích không sao chép, sửa hay xóa tệp |
|                            |   ảnh và không làm sai dung lượng.                                     |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.9. Đổi tên ảnh

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U009                                                                   |
+============================+========================================================================+
| Tên Use Case               | Đổi tên ảnh                                                            |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng đổi tên ảnh đã lưu để dễ nhận biết khi xem lại thư viện.    |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập, phiên còn hiệu lực.                         |
|                            |                                                                        |
|                            | - Ảnh cần đổi tên tồn tại trong thư viện của người dùng.               |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Ảnh hiển thị tên mới đã lưu.                                         |
|                            |                                                                        |
|                            | - Nội dung ảnh và các liên kết với album không thay đổi.               |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng chọn ảnh và thao tác đổi tên.                            |
|                            |                                                                        |
|                            | 2. Hệ thống cung cấp tên hiện tại để người dùng chỉnh sửa.             |
|                            |                                                                        |
|                            | 3. Người dùng nhập tên mới rồi nhấn “Lưu tên mới”.                     |
|                            |                                                                        |
|                            | 4. Hệ thống bỏ khoảng trắng đầu/cuối và kiểm tra tên mới không để      |
|                            |    trống, không toàn dấu cách và không trùng với tên ảnh khác trong    |
|                            |    thư viện.                                                           |
|                            |                                                                        |
|                            | 5. Hệ thống lưu tên mới và thông báo kết quả.                          |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a. Nếu người dùng nhấn “Hủy” trước khi lưu, tên ảnh được giữ nguyên.  |
|                            |                                                                        |
|                            | 4a. Nếu tên không hợp lệ, hệ thống báo lỗi để người dùng sửa tại bước  |
|                            |    3 và giữ nguyên tên cũ.                                             |
|                            |                                                                        |
|                            | 5a. Nếu lưu dữ liệu hoặc kết nối bị lỗi, ứng dụng báo thao tác chưa    |
|                            |    xong và giữ nguyên tên cũ.                                          |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: máy chủ kiểm tra quyền sở hữu ảnh. Tên mới chỉ được dùng    |
|                            |   làm dữ liệu, không được hiểu thành đường dẫn tệp hoặc lệnh thực thi. |
|                            |                                                                        |
|                            | - Bảo toàn dữ liệu: đổi tên không thay đổi nội dung, vị trí lưu ảnh,   |
|                            |   các liên kết album hay dung lượng. Nếu lưu lỗi, dữ liệu phải được    |
|                            |   giữ nhất quán.                                                       |
|                            |                                                                        |
|                            | - Dễ sử dụng: thông báo cần giải thích vì sao tên chưa hợp lệ. Tên     |
|                            |   hiển thị sau thao tác phải là tên đã lưu.                            |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.10. Xóa ảnh

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U010                                                                   |
+============================+========================================================================+
| Tên Use Case               | Xóa ảnh                                                                |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng xác nhận xóa ảnh khỏi thư viện. Ảnh được loại khỏi các      |
|                            | album liên quan và dung lượng được cập nhật sau khi xóa xong.          |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập, phiên còn hiệu lực.                         |
|                            |                                                                        |
|                            | - Ảnh cần xóa tồn tại trong thư viện của người dùng.                   |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Ảnh được xóa khỏi thư viện, kho lưu trữ và các album đang chứa ảnh.  |
|                            |                                                                        |
|                            | - Dung lượng đã dùng được cập nhật sau khi xóa thành công.             |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng chọn ảnh cần xóa khỏi thư viện.                          |
|                            |                                                                        |
|                            | 2. Hệ thống hiển thị ảnh cần xóa và cho biết ảnh cũng sẽ bị loại khỏi  |
|                            |    các album liên quan.                                                |
|                            |                                                                        |
|                            | 3. Người dùng nhấn “Xóa ảnh” để xác nhận.                              |
|                            |                                                                        |
|                            | 4. Hệ thống xóa ảnh, thông tin ảnh, các liên kết album và trạng thái   |
|                            |    yêu thích.                                                          |
|                            |                                                                        |
|                            | 5. Khi xóa hoàn tất, hệ thống cập nhật dung lượng, thông báo kết quả   |
|                            |    và loại ảnh khỏi thư viện cùng các danh mục liên quan.              |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a. Nếu người dùng hủy hoặc không xác nhận xóa, hệ thống giữ nguyên    |
|                            |    ảnh và dữ liệu liên quan.                                           |
|                            |                                                                        |
|                            | 4b. Nếu chưa xóa xong, hệ thống báo lỗi và cho biết thao tác chưa hoàn |
|                            |    tất.                                                                |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - An toàn dữ liệu: màn hình xác nhận phải cho biết rõ ảnh nào sẽ bị    |
|                            |   xóa. Hủy không được làm thay đổi dữ liệu. Máy chủ kiểm tra lại quyền |
|                            |   và ảnh cần xóa trước khi thực hiện.                                  |
|                            |                                                                        |
|                            | - Tính nhất quán: phải xử lý lỗi giữa các bước xóa tệp, thông tin ảnh, |
|                            |   liên kết album, trạng thái yêu thích và cập nhật dung lượng. Không   |
|                            |   báo hoàn tất nếu còn bước thất bại.                                  |
|                            |                                                                        |
|                            | - Độ tin cậy: gửi lại yêu cầu xóa không được trừ dung lượng nhiều lần. |
|                            |   Sau khi xóa xong, ảnh không còn xuất hiện khi tải lại thư viện,      |
|                            |   album hoặc các danh mục.                                             |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.11. Tạo album

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U011                                                                   |
+============================+========================================================================+
| Tên Use Case               | Tạo album                                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng tạo album để sắp xếp ảnh. Có thể chọn ảnh từ thư viện ngay  |
|                            | khi tạo hoặc để album trống.                                           |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có kết nối Internet.                      |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Album mới thuộc tài khoản hiện tại, chứa các ảnh đã chọn hoặc chưa   |
|                            |   có ảnh.                                                              |
|                            |                                                                        |
|                            | - Các tệp ảnh không bị sao chép và dung lượng ảnh gốc không thay đổi.  |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng chọn tạo album.                                          |
|                            |                                                                        |
|                            | 2. Hệ thống yêu cầu tên album và cho phép chọn ảnh từ thư viện.        |
|                            |                                                                        |
|                            | 3. Người dùng nhập tên, chọn ảnh nếu muốn hoặc để album trống.         |
|                            |                                                                        |
|                            | 4. Người dùng nhấn “Tạo album”. Hệ thống kiểm tra tên không trống,     |
|                            |    không toàn khoảng trắng và không trùng album khác trong tài khoản.  |
|                            |                                                                        |
|                            | 5. Hệ thống tạo album thuộc tài khoản hiện tại và liên kết với các ảnh |
|                            |    hợp lệ, không sao chép tệp ảnh.                                     |
|                            |                                                                        |
|                            | 6. Hệ thống thông báo kết quả. Người dùng có thể xem hoặc đổi tên      |
|                            |    album theo U012.                                                    |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a. Người dùng có thể bỏ chọn ảnh trước khi tạo album. Ảnh bỏ chọn vẫn |
|                            |    được giữ trong thư viện.                                            |
|                            |                                                                        |
|                            | 4a. Nếu tên không hợp lệ, hệ thống yêu cầu sửa tên tại bước 3 hoặc hủy |
|                            |    tạo album.                                                          |
|                            |                                                                        |
|                            | 2a. Nếu người dùng nhấn “Hủy” trước khi lưu, hệ thống không tạo album. |
|                            |                                                                        |
|                            | 5a. Nếu không tạo được album, hệ thống báo lỗi thay vì thông báo thành |
|                            |    công.                                                               |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: chỉ tạo album cho tài khoản đã xác thực và kiểm tra quyền   |
|                            |   sở hữu từng ảnh được chọn.                                           |
|                            |                                                                        |
|                            | - Tính nhất quán: tên, chủ sở hữu và liên kết với ảnh phải được lưu    |
|                            |   khớp nhau. Lỗi hoặc gửi lại yêu cầu không được tạo album dở dang hay |
|                            |   album trùng.                                                         |
|                            |                                                                        |
|                            | - Dễ sử dụng: ứng dụng phải báo rõ tạo thành công hay thất bại, chỉ    |
|                            |   hiển thị album theo dữ liệu đã lưu.                                  |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.12. Xem và đổi tên album

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U012                                                                   |
+============================+========================================================================+
| Tên Use Case               | Xem và đổi tên album                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng truy cập danh sách album, xem ảnh bên trong và đổi tên      |
|                            | album đang mở.                                                         |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập, phiên còn hiệu lực.                         |
|                            |                                                                        |
|                            | - Người dùng có quyền truy cập danh sách album cá nhân.                |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Người dùng xem được danh sách album và ảnh trong album đã chọn.      |
|                            |                                                                        |
|                            | - Nếu đổi tên, album hiển thị tên mới. Ảnh, các liên kết và dung lượng |
|                            |   được giữ nguyên.                                                     |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Xem album.                                                          |
|                            |                                                                        |
|                            | 1.1. Người dùng mở danh sách album.                                    |
|                            |                                                                        |
|                            | 1.2. Hệ thống hiển thị các album của người dùng, kèm tên và số ảnh.    |
|                            |                                                                        |
|                            | 1.3. Người dùng chọn album. Hệ thống lấy các ảnh bên trong.            |
|                            |                                                                        |
|                            | 1.4. Hệ thống hiển thị thông tin album và các ảnh đang có.             |
|                            |                                                                        |
|                            | 1.5. Người dùng có thể xem ảnh theo U007, đổi tên theo luồng 2,        |
|                            |    thêm/gỡ ảnh theo U013 hoặc xóa album theo U014.                     |
|                            |                                                                        |
|                            | 2. Đổi tên album đang xem.                                             |
|                            |                                                                        |
|                            | 2.1. Người dùng chọn đổi tên album.                                    |
|                            |                                                                        |
|                            | 2.2. Hệ thống cung cấp tên hiện tại để chỉnh sửa.                      |
|                            |                                                                        |
|                            | 2.3. Người dùng nhập tên mới rồi nhấn “Lưu tên mới”.                   |
|                            |                                                                        |
|                            | 2.4. Hệ thống kiểm tra tên mới hợp lệ rồi lưu lại.                     |
|                            |                                                                        |
|                            | 2.5. Hệ thống thông báo kết quả, hiển thị tên mới và giữ nguyên các    |
|                            |    ảnh trong album.                                                    |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 1.2a. Nếu chưa có album, hệ thống hiển thị danh sách trống. Người dùng |
|                            |    có thể tạo album theo U011.                                         |
|                            |                                                                        |
|                            | 1.4a. Nếu album chưa có ảnh, hệ thống thông báo album trống và cho     |
|                            |    phép thêm ảnh theo U013.                                            |
|                            |                                                                        |
|                            | 2.4b. Nếu tên mới không hợp lệ, hệ thống yêu cầu sửa tại bước 2.3 hoặc |
|                            |    hủy đổi tên.                                                        |
|                            |                                                                        |
|                            | 2.3a. Nếu người dùng nhấn “Hủy” trước khi lưu, tên album được giữ      |
|                            |    nguyên.                                                             |
|                            |                                                                        |
|                            | 1.2c, 1.3c. Nếu lỗi lấy danh sách, ứng dụng báo lỗi, cho phép thử lại. |
|                            |    Không hiển thị như album trống.                                     |
|                            |                                                                        |
|                            | 2.4e. Nếu không lưu được tên mới, hệ thống báo lỗi và giữ tên cũ.      |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Quyền riêng tư: album, ảnh và thông tin ảnh trong album chỉ được xem |
|                            |   bởi tài khoản sở hữu.                                                |
|                            |                                                                        |
|                            | - Sử dụng tài nguyên: tải danh sách album và ảnh từng phần, không tải  |
|                            |   toàn bộ ảnh gốc.                                                     |
|                            |                                                                        |
|                            | - Dễ sử dụng: phân biệt chưa có album, album trống và lỗi tải. Khi tải |
|                            |   lại, nội dung hiển thị phải khớp những thay đổi đã lưu.              |
|                            |                                                                        |
|                            | - Bảo toàn dữ liệu: đổi tên chỉ thay đổi tên album. Ảnh, các album     |
|                            |   khác và dung lượng được giữ nguyên. Giao diện phải hiển thị tên đã   |
|                            |   lưu.                                                                 |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.13. Thêm hoặc gỡ ảnh khỏi album

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U013                                                                   |
+============================+========================================================================+
| Tên Use Case               | Thêm hoặc gỡ ảnh khỏi album                                            |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng thêm ảnh từ thư viện vào album hoặc gỡ ảnh khỏi album mà    |
|                            | vẫn giữ ảnh gốc.                                                       |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập và có kết nối Internet.                      |
|                            |                                                                        |
|                            | - Người dùng truy cập chức năng quản lý album.                         |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Các ảnh đã chọn được thêm vào hoặc gỡ khỏi album theo kết quả đã     |
|                            |   lưu.                                                                 |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Thêm ảnh vào album.                                                 |
|                            |                                                                        |
|                            | 1.1. Người dùng chọn album và thao tác thêm ảnh.                       |
|                            |                                                                        |
|                            | 1.2. Hệ thống cung cấp danh sách ảnh đã lưu trong thư viện của tài     |
|                            |    khoản.                                                              |
|                            |                                                                        |
|                            | 1.3. Người dùng chọn một hoặc nhiều ảnh để thêm.                       |
|                            |                                                                        |
|                            | 1.4. Người dùng xác nhận thêm những ảnh đã chọn vào album.             |
|                            |                                                                        |
|                            | 1.5. Hệ thống thêm ảnh chưa có trong album, thông báo kết quả và cập   |
|                            |    nhật danh sách. Một ảnh có thể thuộc nhiều album.                   |
|                            |                                                                        |
|                            | 2. Gỡ ảnh khỏi album.                                                  |
|                            |                                                                        |
|                            | 2.1. Người dùng chọn thao tác gỡ ảnh khỏi album.                       |
|                            |                                                                        |
|                            | 2.2. Hệ thống hiển thị danh sách ảnh trong album.                      |
|                            |                                                                        |
|                            | 2.3. Người dùng chọn những ảnh cần gỡ.                                 |
|                            |                                                                        |
|                            | 2.4. Người dùng xác nhận gỡ những ảnh đã chọn khỏi album.              |
|                            |                                                                        |
|                            | 2.5. Hệ thống gỡ các ảnh đã chọn khỏi album và cập nhật danh sách.     |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 1.3a, 2.3a. Nếu người dùng hủy trước khi gửi yêu cầu, ảnh và album     |
|                            |    không thay đổi.                                                     |
|                            |                                                                        |
|                            | 1.4a, 2.4a. Nếu không có ảnh được chọn, ứng dụng không gửi yêu cầu cập |
|                            |    nhật.                                                               |
|                            |                                                                        |
|                            | 1.5b, 2.5a. Nếu cập nhật thất bại, hệ thống báo kết quả những ảnh đã   |
|                            |    thêm hoặc gỡ và những ảnh chưa thực hiện được, không báo thành công |
|                            |    cho phần chưa lưu.                                                  |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Bảo mật: người dùng chỉ được thêm hoặc gỡ ảnh trong album thuộc tài  |
|                            |   khoản của mình.                                                      |
|                            |                                                                        |
|                            | - Tính nhất quán: không tạo liên kết ảnh–album trùng lặp. Gửi lại cùng |
|                            |   thao tác không được tạo bản sao hay làm sai kết quả đã lưu.          |
|                            |                                                                        |
|                            | - Bảo toàn dữ liệu: thêm hoặc gỡ ảnh chỉ thay đổi liên kết trong album |
|                            |   đã chọn. Ảnh gốc, album khác và dung lượng không bị ảnh hưởng.       |
|                            |                                                                        |
|                            | - Dễ sử dụng: kết quả cần chỉ rõ ảnh đã thêm, ảnh bị bỏ qua và ảnh     |
|                            |   lỗi. Không hiển thị thay đổi chưa lưu như đã thành công.             |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.14. Xóa album

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U014                                                                   |
+============================+========================================================================+
| Tên Use Case               | Xóa album                                                              |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng xóa album không còn cần dùng.                               |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập, phiên còn hiệu lực.                         |
|                            |                                                                        |
|                            | - Album cần xóa tồn tại và thuộc tài khoản hiện tại.                   |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Album được xóa khỏi danh sách của người dùng.                        |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng chọn album cần xóa.                                      |
|                            |                                                                        |
|                            | 2. Hệ thống hiển thị album cần xóa và yêu cầu xác nhận, cho biết ảnh   |
|                            |    vẫn được giữ trong thư viện và các album khác.                      |
|                            |                                                                        |
|                            | 3. Người dùng nhấn “Xóa album” để xác nhận.                            |
|                            |                                                                        |
|                            | 4. Hệ thống xóa album cùng các liên kết với ảnh.                       |
|                            |                                                                        |
|                            | 5. Hệ thống thông báo kết quả và cập nhật danh sách album.             |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | 3a. Nếu người dùng hủy hoặc không xác nhận xóa, hệ thống giữ nguyên    |
|                            |    album và các ảnh liên quan.                                         |
|                            |                                                                        |
|                            | 4a. Nếu không xóa được album, hệ thống báo lỗi và không thông báo      |
|                            |    thành công.                                                         |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - An toàn dữ liệu: màn hình xác nhận phải chỉ rõ album cần xóa.        |
|                            |   Backend kiểm tra lại quyền trước khi thực hiện. Nếu người dùng hủy,  |
|                            |   dữ liệu giữ nguyên.                                                  |
|                            |                                                                        |
|                            | - Tính nhất quán: album và các liên kết với ảnh phải được xóa nhất     |
|                            |   quán. Gửi lại yêu cầu không được làm sai dữ liệu hoặc báo thành công |
|                            |   khi việc xóa còn chưa xong.                                          |
|                            |                                                                        |
|                            | - Bảo toàn dữ liệu: xóa album không ảnh hưởng đến ảnh gốc, trạng thái  |
|                            |   yêu thích, album khác hoặc dung lượng.                               |
+----------------------------+------------------------------------------------------------------------+

:::

#### 4.2.15. Xem dung lượng lưu trữ

::: {.usecase}

+----------------------------+------------------------------------------------------------------------+
| Use case ID                | U015                                                                   |
+============================+========================================================================+
| Tên Use Case               | Xem dung lượng lưu trữ                                                 |
+----------------------------+------------------------------------------------------------------------+
| Tóm tắt                    | Người dùng xem dung lượng đã dùng, còn lại và giới hạn lưu trữ để biết |
|                            | khi nào cần dọn ảnh.                                                   |
+----------------------------+------------------------------------------------------------------------+
| Tác nhân                   | Người dùng đã đăng nhập.                                               |
+----------------------------+------------------------------------------------------------------------+
| Điều kiện tiên quyết       | - Người dùng đã đăng nhập, phiên còn hiệu lực.                         |
|                            |                                                                        |
|                            | - Tài khoản đã được thiết lập thông tin giới hạn lưu trữ.              |
+----------------------------+------------------------------------------------------------------------+
| Kết quả                    | - Người dùng xem được dung lượng đã dùng, còn lại và giới hạn gói của  |
|                            |   tài khoản.                                                           |
|                            |                                                                        |
|                            | - Số liệu giúp người dùng cân nhắc tải thêm hay xóa ảnh để giải phóng  |
|                            |   chỗ lưu trữ.                                                         |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản chính             | 1. Người dùng chọn xem dung lượng tài khoản.                           |
|                            |                                                                        |
|                            | 2. Hệ thống lấy số liệu dung lượng của tài khoản hiện tại.             |
|                            |                                                                        |
|                            | 3. Hệ thống hiển thị dung lượng đã dùng, còn lại, giới hạn gói và số   |
|                            |    ảnh đã lưu.                                                         |
|                            |                                                                        |
|                            | 4. Người dùng có thể dọn thư viện bằng cách chọn và xóa ảnh theo U010. |
|                            |                                                                        |
|                            | 5. Sau khi tải lên hoặc xóa ảnh thành công, hệ thống cập nhật số liệu  |
|                            |    dung lượng.                                                         |
+----------------------------+------------------------------------------------------------------------+
| Kịch bản phụ               | Không áp dụng.                                                         |
+----------------------------+------------------------------------------------------------------------+
| Ràng buộc phi chức năng    | - Quyền riêng tư: thông tin dung lượng lưu trữ chỉ được xem bởi tài    |
|                            |   khoản sở hữu.                                                        |
|                            |                                                                        |
|                            | - Độ chính xác: thống nhất đơn vị và cách tính dung lượng đã dùng, còn |
|                            |   lại và giới hạn. Chỉ cập nhật theo các lượt tải hoặc xóa đã hoàn     |
|                            |   tất.                                                                 |
|                            |                                                                        |
|                            | - Tính nhất quán: tải và xóa ảnh đồng thời không được làm cộng hoặc    |
|                            |   trừ dung lượng nhiều lần. Số liệu phải đúng với dung lượng các ảnh   |
|                            |   đã lưu.                                                              |
+----------------------------+------------------------------------------------------------------------+

:::

## 5. Bản mẫu (Prototype)

Prototype và wireframe chưa được bổ sung.
