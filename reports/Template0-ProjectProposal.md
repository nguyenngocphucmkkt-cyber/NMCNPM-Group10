# Project Proposal

> Group 10 — Bản nháp, nội dung chờ nhóm thống nhất.

## 1. Bảng đánh giá thành viên

## 2. Phát biểu bài toán sơ lược

### Tên đề tài: HỆ THỐNG LƯU TRỮ HÌNH ẢNH TÍCH HỢP TÁC NHÂN THÔNG MINH PHỤC VỤ TRUY VẤN DỮ LIỆU

Ngày nay, điện thoại di động thường được tích hợp các ứng dụng thư viện ảnh để người dùng lưu trữ và quản lý hình ảnh cá nhân. Bên cạnh việc lưu trữ trực tiếp trên thiết bị, các dịch vụ lưu trữ đám mây như Google Photos còn cho phép người dùng đồng bộ và truy cập hình ảnh trên nhiều thiết bị. Tuy nhiên, khi số lượng hình ảnh ngày càng lớn, việc tìm lại một hình ảnh dựa trên những thông tin không đầy đủ mà người dùng còn nhớ, hoặc thực hiện các công việc liên quan đến một tập hợp lớn hình ảnh, có thể mất nhiều thời gian nếu phải thao tác thủ công. Nhóm phát triển ứng dụng đề xuất xây dựng một hệ thống cho phép người dùng lưu trữ hình ảnh trên đám mây, đồng thời sử dụng ngôn ngữ tự nhiên để tìm kiếm và thực hiện các tác vụ quản lý trên kho hình ảnh của mình.

Hệ thống được xây dựng dưới dạng ứng dụng trên thiết bị di động sử dụng hệ điều hành Android. Ứng dụng là giao diện chính để người dùng tải lên, xem, tìm kiếm và quản lý hình ảnh. Dữ liệu hình ảnh được lưu trữ trên hệ thống lưu trữ đám mây, do đó thiết bị cần có kết nối Internet để thực hiện các chức năng liên quan đến tải lên dữ liệu, truy vấn kho hình ảnh và thực hiện các tác vụ thông qua tác nhân thông minh. Hệ thống có thể được mở rộng để hỗ trợ thêm các nền tảng khác trong tương lai.

Để sử dụng hệ thống, người dùng cần đăng ký tài khoản và đăng nhập vào ứng dụng. Mỗi tài khoản được cung cấp một không gian lưu trữ riêng trên đám mây để lưu trữ và quản lý hình ảnh. Các hình ảnh, album, dung lượng lưu trữ và những dữ liệu liên quan của mỗi người dùng được quản lý độc lập; người dùng chỉ được phép truy cập và thực hiện thao tác trên dữ liệu thuộc tài khoản của mình. Người dùng có thể đăng xuất khỏi tài khoản khi không còn sử dụng ứng dụng và đăng nhập lại để tiếp tục truy cập kho hình ảnh của mình.

Do hệ thống lưu trữ hình ảnh cá nhân của người dùng, các thông tin tài khoản và dữ liệu hình ảnh cần được bảo vệ khỏi việc truy cập trái phép. Thông tin trao đổi giữa ứng dụng và hệ thống lưu trữ phải được truyền tải an toàn, đồng thời dữ liệu của người dùng phải được bảo vệ trong quá trình lưu trữ. Trước khi thực hiện các thao tác như xem, tìm kiếm, tải lên hoặc quản lý dữ liệu, hệ thống cần xác định người dùng đã được xác thực và có quyền truy cập vào dữ liệu tương ứng. Các yêu cầu được thực hiện thông qua tác nhân thông minh cũng phải tuân theo cùng phạm vi quyền truy cập của tài khoản hiện tại.

Người dùng có thể tải hình ảnh từ thiết bị Android lên hệ thống để lưu trữ trên đám mây. Sau khi hình ảnh được tải lên, hệ thống sẽ tự động ghi nhận và xử lý các thông tin cần thiết để phục vụ cho việc tìm kiếm và quản lý hình ảnh về sau. Người dùng có thể xem lại các hình ảnh đã lưu trữ, xem thông tin liên quan đến từng hình ảnh và tiếp tục tải thêm hình ảnh mới khi tài khoản còn đủ dung lượng lưu trữ.

Bên cạnh các thao tác trực tiếp trên giao diện, hệ thống cung cấp một tác nhân thông minh cho phép người dùng tương tác với kho dữ liệu bằng ngôn ngữ tự nhiên. Tác nhân có nhiệm vụ tiếp nhận yêu cầu của người dùng, xác định tác vụ cần thực hiện và sử dụng các chức năng tương ứng của hệ thống để hoàn thành yêu cầu. Trong phạm vi hiện tại, tác nhân hỗ trợ hai nhóm tác vụ chính: **truy vấn hình ảnh** và **quản lý hình ảnh và album**. Phạm vi các tác vụ mà tác nhân hỗ trợ có thể được mở rộng khi hệ thống được bổ sung thêm các chức năng mới.

Đối với truy vấn hình ảnh, người dùng có thể mô tả bằng ngôn ngữ tự nhiên những thông tin còn nhớ về hình ảnh cần tìm như nội dung xuất hiện trong ảnh, đặc điểm của người hoặc vật thể, thời gian, địa điểm hoặc các thông tin liên quan khác. Ví dụ, người dùng có thể yêu cầu: “Tôi muốn tìm tấm ảnh tôi cầm bằng khen Học sinh giỏi Quốc gia và đứng bên cạnh một người bạn mặc áo đỏ”. Từ yêu cầu này, tác nhân sẽ tìm kiếm trong kho hình ảnh thuộc tài khoản của người dùng, đánh giá mức độ phù hợp của các kết quả và trả về những hình ảnh phù hợp nhất với nội dung truy vấn.

Yêu cầu truy vấn cũng có thể hướng đến một tập hợp hình ảnh thay vì một hình ảnh cụ thể. Chẳng hạn, người dùng có thể yêu cầu: “Tìm các ảnh trong chuyến đi Đà Lạt vào mùa xuân năm 2026”. Khi đó, tác nhân sẽ xác định các điều kiện được đề cập trong yêu cầu, tìm các hình ảnh phù hợp và trả về tập hợp kết quả tương ứng. Người dùng có thể tiếp tục cung cấp thêm thông tin hoặc thay đổi yêu cầu để thu hẹp, mở rộng hoặc điều chỉnh kết quả tìm kiếm.

Đối với quản lý dữ liệu, album là đơn vị tổ chức các hình ảnh trong kho lưu trữ của người dùng. Thông qua ngôn ngữ tự nhiên, người dùng có thể yêu cầu tác nhân đọc thông tin, tạo album, đổi tên hình ảnh hoặc album, tổ chức hình ảnh vào các album phù hợp hoặc xóa hình ảnh và album không còn cần thiết. Thao tác chỉnh sửa trong phạm vi đề tài chỉ bao gồm đổi tên hình ảnh hoặc album, không bao gồm chỉnh sửa nội dung hình ảnh. Tác nhân chỉ được phép thực hiện các thao tác nằm trong phạm vi chức năng mà hệ thống hiện hỗ trợ.

Tác nhân cũng có thể kết hợp khả năng truy vấn và quản lý dữ liệu để thực hiện các yêu cầu gồm nhiều bước. Ví dụ, với yêu cầu “Tạo album ảnh đi chơi Đà Lạt vào mùa xuân năm 2026”, tác nhân trước tiên sẽ tìm kiếm những hình ảnh phù hợp với nội dung yêu cầu và đề xuất danh sách hình ảnh sẽ được đưa vào album. Người dùng có thể xem lại danh sách, bổ sung hoặc loại bỏ các hình ảnh nếu cần. Chỉ sau khi người dùng xác nhận, hệ thống mới tiến hành tạo album tương ứng.

Để hạn chế việc tác nhân thực hiện sai ý định của người dùng, đối với các thao tác làm thay đổi dữ liệu như tạo album, đổi tên hình ảnh hoặc album, tổ chức hình ảnh vào album hay xóa hình ảnh hoặc album, hệ thống cần cho người dùng biết nội dung thay đổi dự kiến và yêu cầu xác nhận trước khi thực hiện. Đối với các yêu cầu chỉ đọc hoặc tìm kiếm dữ liệu, kết quả có thể được trả về trực tiếp mà không cần xác nhận. Nếu yêu cầu chưa cung cấp đủ thông tin hoặc có nhiều cách hiểu, tác nhân sẽ trao đổi với người dùng bằng ngôn ngữ tự nhiên để làm rõ đối tượng, điều kiện tìm kiếm hoặc thao tác mong muốn trước khi tiếp tục. Người dùng có thể bổ sung thông tin qua các lượt hội thoại để tác nhân điều chỉnh cách thực hiện yêu cầu.

Mỗi tài khoản người dùng được áp dụng một gói dung lượng để xác định giới hạn dữ liệu được phép lưu trữ trên hệ thống. Trong phạm vi môn học, các gói chỉ phục vụ việc quản lý và giới hạn dung lượng, không triển khai chức năng thanh toán. Tổng dung lượng dữ liệu mà người dùng lưu trữ không được vượt quá giới hạn của gói hiện tại. Khi không còn đủ dung lượng, hệ thống thông báo để người dùng giải phóng dữ liệu trước khi tiếp tục tải thêm hình ảnh.

Như vậy, hệ thống cung cấp môi trường lưu trữ và quản lý hình ảnh cá nhân trên đám mây thông qua ứng dụng Android, đồng thời tích hợp tác nhân thông minh để người dùng tương tác với kho dữ liệu bằng ngôn ngữ tự nhiên. Trong phạm vi hiện tại, tác nhân tập trung vào hai nhóm chức năng là truy vấn hình ảnh và quản lý hình ảnh và album; các thao tác có khả năng làm thay đổi dữ liệu chỉ được thực hiện sau khi có sự xác nhận của người dùng.

## 3. Giải pháp đề xuất

### 3.1. Phần mềm

#### 3.1.1. Danh sách các chức năng phần mềm

#### 3.1.2. Kiến trúc tổng thể phần mềm

### 3.2. Phần cứng

## 4. Kế hoạch phát triển

### 4.1. Phân tích yêu cầu

### 4.2. Thiết kế phần mềm

### 4.3. Cài đặt phần mềm

### 4.4. Kiểm thử phần mềm

### 4.5. Triển khai, bảo trì

## 5. Kế hoạch nhân sự & chi phí
