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

Mô tả khoảng **1–2 trang** về nghiệp vụ bài toán của phần mềm, bao gồm môi trường hoạt động và các ràng buộc thiết kế, triển khai. Các mục dưới đây gợi ý cách tổ chức nội dung; khi hoàn thiện cần viết thành các đoạn mô tả có liên kết.

### 2.1. Bối cảnh và vấn đề cần giải quyết

[Điền bối cảnh nghiệp vụ, cách công việc đang được thực hiện, vấn đề gặp phải và nhu cầu xây dựng phần mềm.]

### 2.2. Nghiệp vụ và phạm vi hệ thống

[Điền các đối tượng tham gia, dữ liệu được quản lý, quy trình nghiệp vụ chính và quy định liên quan. Nêu phạm vi hệ thống và những nội dung ngoài phạm vi đã được nhóm thống nhất.]

### 2.3. Môi trường hoạt động

[Điền nền tảng hoặc thiết bị sử dụng, hệ điều hành/trình duyệt nếu có, môi trường máy chủ, kết nối mạng và các hệ thống bên ngoài cần tương tác.]

### 2.4. Ràng buộc thiết kế và triển khai

[Điền các ràng buộc đã xác nhận về ngôn ngữ lập trình, cơ sở dữ liệu, công nghệ, tài nguyên triển khai, chuẩn tài liệu hoặc các giới hạn khác. Với nội dung chưa quyết định, ghi rõ trạng thái chờ thống nhất.]

## 3. Tổng quan yêu cầu

### 3.1. Danh sách các stakeholder

Liệt kê và giải thích vai trò của từng stakeholder của phần mềm. Theo biểu mẫu, nhóm có thể dùng Context Diagram để thể hiện các bên liên quan và quan hệ với hệ thống.

| STT | Stakeholder | Mô tả |
|---|---|---|
| 1 | [Điền bên liên quan] | [Điền vai trò, mối quan tâm và tương tác với hệ thống] |
| 2 | [Điền bên liên quan] | [Điền vai trò, mối quan tâm và tương tác với hệ thống] |

**Context Diagram (nếu sử dụng):**

[Điền sơ đồ và phần giải thích các tương tác với hệ thống.]

### 3.2. Danh sách yêu cầu

#### 3.2.1. Đặc tả yêu cầu chức năng

Mô tả yêu cầu bằng ngôn ngữ tự nhiên, **đánh số và phân nhóm**. Có thể bổ sung biểu mẫu, quy định nghiệp vụ để làm rõ yêu cầu.

**Nhóm chức năng 1: [Điền tên nhóm chức năng]**

| Mã yêu cầu | Nội dung yêu cầu chức năng |
|---|---|
| FR-01 | [Điền chủ thể, chức năng cần thực hiện, điều kiện áp dụng và kết quả mong muốn] |
| FR-02 | [Điền yêu cầu tiếp theo của nhóm chức năng này] |

**Nhóm chức năng 2: [Điền tên nhóm chức năng]**

| Mã yêu cầu | Nội dung yêu cầu chức năng |
|---|---|
| FR-03 | [Điền yêu cầu thuộc nhóm chức năng này] |

**Nhóm chức năng 3: Truy vấn hình ảnh**

Khi thư viện có nhiều ảnh, người dùng có thể chỉ nhớ một vài chi tiết như đồ vật, màu sắc hoặc khung cảnh. Chức năng tìm kiếm cho phép người dùng mô tả những chi tiết này để tìm lại ảnh. Nếu nhớ thời gian chụp hoặc địa điểm, người dùng có thể chọn thêm bộ lọc để thu hẹp kết quả.

Thông tin thời gian chụp và địa điểm được lấy từ metadata, tức thông tin đi kèm ảnh khi có. Việc lọc theo các thông tin này được áp dụng riêng với việc tìm theo nội dung hình ảnh.

| Mã yêu cầu | Nội dung yêu cầu chức năng |
|---|---|
| FR-TN-01 | Sau khi đăng nhập, người dùng có thể nhập mô tả bằng ngôn ngữ tự nhiên để tìm ảnh trong thư viện của mình, chẳng hạn “ảnh bảng có đồ thị parabol” hoặc “ảnh có người mặc áo đỏ”. Nội dung tìm kiếm có thể gồm khung cảnh, đồ vật và các đặc điểm nhìn thấy trong ảnh. |
| FR-TN-02 | Kết quả tìm theo nội dung được sắp xếp theo mức độ phù hợp giảm dần. Danh sách có thể gồm những ảnh gần giống với mô tả. Giao diện cần thể hiện đây là kết quả theo độ phù hợp, không phải mọi ảnh đều khớp đầy đủ mô tả. |
| FR-TN-03 | Người dùng có thể lọc ảnh theo thời gian chụp, thời gian tải lên và địa điểm, sử dụng riêng hoặc kết hợp với mô tả nội dung. Khi lọc theo thời gian, người dùng chọn rõ loại thời gian cần dùng. Nếu áp dụng nhiều bộ lọc, kết quả chỉ gồm những ảnh có dữ liệu tương ứng và đáp ứng tất cả điều kiện đã chọn. |
| FR-TN-04 | Người dùng có thể thêm, sửa hoặc bỏ từng bộ lọc để tìm lại. Ứng dụng hiển thị các điều kiện đang áp dụng và giữ nguyên chúng khi không có kết quả, cho đến khi người dùng thay đổi. |
| FR-TN-05 | Thời gian chụp được lấy từ metadata của ảnh, còn thời gian tải lên do hệ thống ghi nhận. Mỗi bộ lọc sử dụng đúng loại thời gian người dùng chọn. Ảnh thiếu thời gian chụp không được đưa vào kết quả lọc theo ngày chụp, nhưng vẫn có thể tìm theo ngày tải lên, hai loại thời gian không tự thay thế cho nhau. |
| FR-TN-06 | Nếu tìm kiếm hoàn tất nhưng không có ảnh phù hợp, ứng dụng thông báo không tìm thấy kết quả. Người dùng có thể sửa mô tả hoặc bộ lọc rồi tìm lại. |
| FR-TN-07 | Nếu mất kết nối hoặc xảy ra lỗi xử lý, ứng dụng thông báo tìm kiếm chưa hoàn thành và cho phép thử lại. Thông báo này cần phân biệt với trường hợp đã tìm xong nhưng không có ảnh phù hợp. |

**Nhóm chức năng 4: Tương tác với tác nhân thông minh**

Ngoài thao tác trực tiếp trên giao diện, người dùng có thể trao đổi với tác nhân để tìm kiếm và quản lý ảnh, album. Chẳng hạn, với yêu cầu “Tạo album ảnh đi biển năm 2026”, tác nhân tìm ảnh, đưa ra danh sách đề xuất và chờ người dùng kiểm tra trước khi tạo album.

Trong cùng cuộc trò chuyện, người dùng có thể nói tiếp để bổ sung hoặc sửa yêu cầu. Tác nhân hỏi lại khi chưa rõ ý hoặc thiếu thông tin cần thiết. Những yêu cầu chỉ xem hoặc tìm kiếm được trả kết quả trực tiếp, các thao tác thay đổi dữ liệu cần có bước xác nhận.

| Mã yêu cầu | Nội dung yêu cầu chức năng |
|---|---|
| FR-AI-01 | Sau khi đăng nhập, người dùng có thể gửi yêu cầu bằng ngôn ngữ tự nhiên qua giao diện hội thoại. Tác nhân chỉ sử dụng các chức năng được hệ thống hỗ trợ và chỉ làm việc với dữ liệu thuộc tài khoản hiện tại. |
| FR-AI-02 | Trong cuộc trò chuyện hiện tại, người dùng có thể bổ sung, thay đổi hoặc bỏ điều kiện tìm kiếm mà không cần nhập lại cả yêu cầu. Ví dụ, sau câu “tìm ảnh đi biển năm 2026”, người dùng có thể nói “đổi sang năm 2025”. Tác nhân cập nhật điều kiện, hiển thị lại để người dùng kiểm tra và tìm lại trong thư viện. |
| FR-AI-03 | Khi người dùng bắt đầu một yêu cầu tìm kiếm mới, kể cả trong cùng cuộc trò chuyện, tác nhân không tự mang các điều kiện của yêu cầu trước sang nếu người dùng không yêu cầu giữ lại. Nếu chưa rõ người dùng muốn tìm mới hay điều chỉnh yêu cầu cũ, tác nhân hỏi lại. Khi bắt đầu cuộc trò chuyện mới, các điều kiện tìm kiếm từ cuộc trò chuyện trước không được tự áp dụng. |
| FR-AI-04 | Với yêu cầu có thời gian nhưng không nói rõ loại thời gian, tác nhân hiểu theo thời gian chụp. Nếu người dùng nói rõ thời gian tải lên thì dùng thời gian tải lên. Ứng dụng hiển thị loại thời gian và khoảng ngày cụ thể đã hiểu để người dùng kiểm tra, sửa lại khi cần. Nếu chưa xác định được khoảng ngày từ yêu cầu và ngữ cảnh hiện tại, tác nhân hỏi lại trước khi tìm kiếm. |
| FR-AI-05 | Địa danh cụ thể thuộc phạm vi hỗ trợ được dùng để lọc theo metadata địa điểm và được hiển thị để người dùng kiểm tra. Những mô tả khung cảnh như biển, hồ bơi hoặc rạp phim được dùng để tìm theo nội dung hình ảnh. Nếu địa danh có nhiều cách hiểu, tác nhân hỏi lại, nếu địa danh nằm ngoài phạm vi hỗ trợ, tác nhân thông báo giới hạn và không tự chuyển sang tìm theo hình ảnh. |
| FR-AI-06 | Nếu truy vấn có bộ lọc địa điểm không trả về kết quả, tác nhân thông báo không tìm thấy ảnh đáp ứng các điều kiện hiện tại. Người dùng có thể chọn tìm gần đúng theo hình ảnh. Trước khi tìm lại, tác nhân hiển thị mô tả thay thế có chứa địa danh được yêu cầu và các điều kiện còn giữ lại. Khi người dùng chọn tiếp tục, hệ thống bỏ bộ lọc metadata địa điểm, tìm theo mô tả thay thế và giữ các điều kiện khác. Kết quả được ghi rõ là chưa xác minh địa điểm bằng metadata. |
| FR-AI-07 | Khi chưa rõ ảnh, album cần thao tác hoặc còn thiếu thông tin bắt buộc, tác nhân hỏi thêm hoặc cho người dùng chọn đối tượng. Ví dụ, yêu cầu đổi tên album nhưng chưa có tên mới thì cần hỏi tên mới. Thời gian và địa điểm tìm kiếm là điều kiện tùy chọn, không bắt buộc người dùng bổ sung, không tìm thấy ảnh cũng không đồng nghĩa với việc yêu cầu thiếu thông tin. |
| FR-AI-08 | Trước khi tạo, đổi tên, xóa hoặc thay đổi cách tổ chức ảnh, tác nhân trình bày rõ sẽ làm gì, với ảnh hoặc album nào và thay đổi ra sao. Người dùng có thể bấm xác nhận trên đề xuất hoặc hủy. Nếu chưa xác nhận hoặc đã hủy, dữ liệu được giữ nguyên. |
| FR-AI-09 | Người dùng có thể sửa đề xuất trước khi xác nhận, nội dung được thực hiện là đề xuất mới nhất đã được xác nhận. Nếu dữ liệu thay đổi khiến đề xuất không còn đúng, ứng dụng cập nhật đề xuất và yêu cầu xác nhận lại trước khi thực hiện. |
| FR-AI-10 | Với yêu cầu tạo album từ ảnh tìm được, tác nhân hiển thị tên album dự kiến và danh sách ảnh đề xuất. Người dùng có thể sửa tên, bỏ ảnh không phù hợp hoặc chọn thêm ảnh trong thư viện của mình trước khi xác nhận. |
| FR-AI-11 | Khi nhận được xác nhận tạo album, hệ thống kiểm tra quyền truy cập, tên album và việc các ảnh đã chọn còn tồn tại, còn thuộc tài khoản hiện tại. Nếu các điều kiện hợp lệ, hệ thống thực hiện tạo album. Khi hoàn thành, ứng dụng thông báo kết quả và cho phép mở album vừa tạo. |
| FR-AI-12 | Nếu không tìm thấy ảnh phù hợp để tạo album, tác nhân thông báo và cho người dùng sửa điều kiện tìm kiếm. Album rỗng chỉ được đưa ra thành đề xuất khi người dùng yêu cầu rõ và vẫn cần xác nhận trước khi tạo. |
| FR-AI-13 | Người dùng có thể yêu cầu tác nhân xem thông tin ảnh, album, đổi tên ảnh, album, thêm hoặc loại ảnh khỏi album, xóa ảnh hoặc album. Các thao tác sử dụng cùng quy tắc nghiệp vụ với chức năng trực tiếp trên ứng dụng. Yêu cầu chỉ xem hoặc tìm kiếm được trả kết quả ngay khi đủ thông tin và có quyền truy cập, thay đổi dữ liệu thực hiện theo FR-AI-08 và FR-AI-09. |
| FR-AI-14 | Đề xuất xóa album hoặc loại ảnh khỏi album cần nói rõ ảnh gốc vẫn được giữ trong thư viện. Với đề xuất xóa ảnh khỏi thư viện, ứng dụng hiển thị các ảnh sẽ xóa và thông báo chúng cũng bị loại khỏi mọi album có chứa. Phiên bản hiện tại chưa hỗ trợ khôi phục ảnh đã xóa qua ứng dụng, nên thông tin này cần được nêu trước khi xác nhận. |
| FR-AI-15 | Nếu người dùng nói “xóa ảnh” nhưng chưa rõ là loại khỏi album hay xóa khỏi thư viện, tác nhân hỏi người dùng chọn cách xử lý trước khi trình bày đề xuất xác nhận. |
| FR-AI-16 | Kết quả thực hiện cần cho biết việc nào đã thành công và việc nào chưa hoàn thành. Nếu tác vụ nhiều bước bị lỗi giữa chừng, hệ thống giữ phần đã thành công. Trước khi thử lại, hệ thống xác định trạng thái thực hiện và kiểm tra lại quyền truy cập, sau đó chỉ thực hiện phần còn thiếu. Nếu đối tượng hoặc nội dung thực hiện khác với đề xuất đã xác nhận, người dùng cần xác nhận lại theo FR-AI-09. |
| FR-AI-17 | Khi người dùng gửi lại cùng một xác nhận hoặc thử lại sau khi mất kết nối, hệ thống kiểm tra trạng thái trước đó để tránh làm lặp phần đã thành công. Nếu chưa biết thao tác đã hoàn tất hay chưa, ứng dụng thông báo đang kiểm tra kết quả và chưa cho thực hiện lại thao tác đó cho đến khi xác định được trạng thái. |
| FR-AI-18 | Với yêu cầu ngoài khả năng hỗ trợ, tác nhân giải thích giới hạn và không tự đổi sang thao tác khác. Nếu có lỗi, chỉ thông báo thành công khi hệ thống đã xác nhận thao tác thực sự hoàn tất. |

**Biểu mẫu và quy định nghiệp vụ liên quan:**

Các quy định dưới đây làm rõ cách tìm kiếm và thực hiện yêu cầu qua tác nhân, dựa trên các quy định đã nêu trong Template 0. Một số cách xử lý được bổ sung để phù hợp với luồng sử dụng và cần được cả nhóm thống nhất.

| Quy định | Nội dung áp dụng | Yêu cầu liên quan |
|---|---|---|
| Phạm vi dữ liệu | Người dùng chỉ được tìm kiếm và thao tác với ảnh, album thuộc tài khoản của mình. Quyền truy cập cần được kiểm tra cả khi tiếp nhận yêu cầu và khi thực hiện thay đổi đã xác nhận. | FR-TN-01, FR-AI-01, FR-AI-11, FR-AI-13 |
| Điều kiện tìm kiếm | Người dùng không cần cung cấp đủ mô tả, thời gian và địa điểm. Khi dùng nhiều bộ lọc, ảnh cần có dữ liệu tương ứng và đáp ứng tất cả điều kiện đã chọn. Thời gian chụp và thời gian tải lên được lọc riêng, không tự thay thế cho nhau. Hệ thống không tự bỏ bộ lọc để trả thêm ảnh. | FR-TN-03–05, FR-AI-04, FR-AI-07 |
| Thay đổi cách tìm theo địa điểm | Khi truy vấn có bộ lọc địa điểm không có kết quả, người dùng có thể chọn tìm gần đúng theo hình ảnh. Tác nhân hiển thị mô tả thay thế có chứa địa danh và các điều kiện còn giữ lại để người dùng xem trước khi tiếp tục. Kết quả gần đúng được ghi rõ là chưa xác minh địa điểm bằng metadata. | FR-AI-05–06 |
| Xác nhận thay đổi | Yêu cầu chỉ đọc hoặc tìm kiếm không cần xác nhận. Với thay đổi dữ liệu, người dùng được xem thao tác, ảnh hoặc album liên quan và nội dung dự kiến trước khi xác nhận. Nếu đề xuất thay đổi, cần xác nhận lại nội dung mới. | FR-AI-08–09, FR-AI-13 |
| Album và ảnh gốc | Xóa album hoặc loại ảnh khỏi album không xóa ảnh gốc trong thư viện. Xóa ảnh khỏi thư viện sẽ loại ảnh khỏi các album có chứa ảnh đó. | FR-AI-14–15 |
| Kết quả thực hiện | Không tìm thấy ảnh cần được phân biệt với lỗi tìm kiếm. Tác vụ nhiều bước phải báo rõ phần đã thành công và phần chưa hoàn thành, thử lại không được làm lặp phần đã thành công. | FR-TN-06–07, FR-AI-16–18 |

**Một số nội dung cần thống nhất thêm:**

- Xác định phạm vi địa danh có thể đối chiếu với metadata và thử nghiệm khả năng tìm gần đúng theo hình ảnh.
- Thống nhất hỗ trợ tìm theo cả thời gian chụp và thời gian tải lên. Trong hội thoại, mặc định dùng thời gian chụp, chỉ dùng thời gian tải lên khi người dùng yêu cầu rõ. Cần làm rõ múi giờ, cách tính khoảng ngày và các cách nói như “hôm qua” hoặc “mùa xuân”.
- Thử nghiệm bằng bộ ảnh và câu truy vấn mẫu để xác định cách chọn ảnh vào kết quả và khi nào trả danh sách rỗng. Chưa đặt ngưỡng tương đồng hoặc tỷ lệ chính xác khi chưa có kết quả thử nghiệm.
- Giới hạn ngữ cảnh tìm kiếm trong cuộc trò chuyện hiện tại và xác nhận thay đổi bằng nút trên đề xuất.
- Không tự tạo album rỗng khi tìm không thấy ảnh, chỉ đề xuất tạo khi người dùng yêu cầu rõ.
- Chưa hỗ trợ thùng rác và khôi phục trong phiên bản đầu, cần thống nhất nội dung này với phần quản lý thư viện.
- Giữ phần tác vụ đã thành công khi có lỗi và cho phép thử lại phần còn thiếu nếu đề xuất, quyền truy cập và xác nhận vẫn hợp lệ.
- Đề xuất tên ảnh và tên album không trùng trong cùng tài khoản, xét riêng từng loại. Với ảnh tải lên trùng tên, tự thêm hậu tố thay vì ghi đè. Quy tắc này cần thống nhất với thành viên phụ trách thư viện trước khi bổ sung vào yêu cầu chung.

#### 3.2.2. Đặc tả yêu cầu phi chức năng

Mô tả bằng ngôn ngữ tự nhiên. Nêu điều kiện áp dụng và tiêu chí có thể kiểm tra khi phù hợp; chỉ ghi các ngưỡng, giới hạn đã được nhóm thống nhất.

| Mã yêu cầu | Nhóm yêu cầu | Nội dung yêu cầu phi chức năng |
|---|---|---|
| NFR-01 | [Điền nhóm yêu cầu] | [Điền yêu cầu, điều kiện áp dụng và tiêu chí kiểm tra] |
| NFR-02 | [Điền nhóm yêu cầu] | [Điền yêu cầu, điều kiện áp dụng và tiêu chí kiểm tra] |

## 4. Đặc tả yêu cầu

### 4.1. Sơ đồ Use Case

Trình bày sơ đồ Use Case của hệ thống, thể hiện các tác nhân, ranh giới hệ thống và các quan hệ phù hợp. Có thể vẽ bằng StarUML, Visio, Rational Rose hoặc công cụ nhóm lựa chọn.

[Điền hình sơ đồ Use Case của hệ thống và chú thích.]

[Điền phần giải thích tác nhân và các quan hệ cần làm rõ trên sơ đồ.]

### 4.2. Đặc tả Use Case

Sao chép mục 4.2.1 để đặc tả các Use Case tiếp theo; thay mã, tên và nội dung tương ứng. Mã và tên phải thống nhất với sơ đồ ở mục 4.1.

#### 4.2.1. Đặc tả Use Case U001 — [Điền tên Use Case]

| Thuộc tính | Nội dung |
|---|---|
| Use case ID | U001 |
| Tên Use Case | [Điền tên Use Case] |
| Tóm tắt | [Điền mục tiêu và mô tả ngắn gọn] |
| Tác nhân | [Điền tác nhân chính và tác nhân phụ nếu có] |
| Điều kiện tiên quyết | [Điền trạng thái hoặc điều kiện cần thỏa mãn trước khi bắt đầu] |
| Kết quả | [Điền trạng thái sau khi hoàn thành và sau khi không thành công nếu có] |
| Kịch bản chính | 1. [Điền hành động khởi đầu của tác nhân]<br>2. [Điền phản hồi hoặc xử lý của hệ thống]<br>3. [Điền các bước tiếp theo đến khi đạt mục tiêu] |
| Kịch bản phụ | A1 — Tại bước [Điền số bước]: [Điền điều kiện phát sinh].<br>1. [Điền hành động của tác nhân hoặc hệ thống]<br>2. [Điền bước quay lại hoặc trạng thái kết thúc].<br>[Điền thêm nhánh thay thế, ngoại lệ nếu có; nếu không có, ghi Không áp dụng.] |
| Ràng buộc phi chức năng | [Điền mã NFR liên quan ở mục 3.2.2 và ràng buộc cụ thể áp dụng; nếu không có, ghi Không áp dụng] |

## 5. Bản mẫu (Prototype)

Trình bày các hình prototype, wireframe hoặc mockup giao diện của phần mềm. Có thể dùng Pencil, Axure RP, Balsamiq Mockups hoặc công cụ nhóm lựa chọn.

Sao chép mục 5.1 cho các màn hình hoặc luồng tương tác tiếp theo. Chèn hình trực tiếp vào tài liệu; nếu có prototype tương tác, bổ sung liên kết để người đọc trải nghiệm.

### 5.1. [Điền tên màn hình hoặc luồng tương tác]

**Mục đích:** [Điền công việc người dùng thực hiện tại màn hình hoặc trong luồng này]

**Use Case liên quan:** [Điền mã Use Case ở mục 4.2]

**Hình giao diện:**

[Điền hình prototype, wireframe hoặc mockup và chú thích.]

**Mô tả tương tác:**

1. [Điền thao tác của người dùng và phản hồi tương ứng của hệ thống]
2. [Điền bước tiếp theo hoặc cách chuyển sang màn hình khác]

**Liên kết prototype tương tác (nếu có):** [Điền liên kết thực tế; nếu không có, ghi Không áp dụng]
