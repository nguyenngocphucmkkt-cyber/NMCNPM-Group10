# Project Proposal

**Tên đề tài:** HỆ THỐNG LƯU TRỮ HÌNH ẢNH TÍCH HỢP TÁC NHÂN THÔNG MINH PHỤC VỤ TRUY VẤN DỮ LIỆU

**Môn học:** Nhập môn Công nghệ phần mềm

**Nhóm:** 10

## 1. Bảng đánh giá thành viên

| MSSV | Họ tên | % đóng góp | Chữ ký |
|---|---|:---:|---|
| 24120505 | Ngô Nguyễn Đông Quân | 25% | Quan |
| 24120499 | Nguyễn Phạm Xuân Cương | 25% |Cuong |
| 24120501 | Nguyễn Lê Thanh Huy | 25% | Huy |
| 24120214 | Nguyễn Ngọc Phúc | 25% | Phuc |

## 2. Phát biểu bài toán sơ lược

### Tên đề tài:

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

Từ các nhu cầu được trình bày ở mục 2, nhóm đề xuất bốn nhóm chức năng: quản lý tài khoản và quyền truy cập; lưu trữ và quản lý thư viện ảnh; truy vấn hình ảnh; và tương tác với tác nhân thông minh. Các bảng dưới đây liên hệ nhu cầu của người dùng với những chức năng dự kiến thực hiện.

Trong đó, nhóm truy vấn xác định các ảnh phù hợp với điều kiện tìm kiếm; tác nhân thông minh tiếp nhận hội thoại và phối hợp truy vấn với các thao tác quản lý dữ liệu. Các yêu cầu về quyền truy cập và dung lượng được áp dụng xuyên suốt các chức năng có liên quan.

**a) Quản lý tài khoản và quyền truy cập**

Nhóm chức năng này quản lý việc người dùng truy cập thư viện ảnh cá nhân trên hệ thống. Người dùng mới đăng ký tài khoản để có không gian lưu trữ riêng; người dùng đã có tài khoản đăng nhập để tiếp tục xem và quản lý những dữ liệu đã lưu. Khi ngừng sử dụng ứng dụng, người dùng có thể đăng xuất để kết thúc phiên truy cập và phải đăng nhập lại trước khi tiếp tục sử dụng dữ liệu cá nhân.

Sau khi xác thực, hệ thống xác định tài khoản đang thực hiện yêu cầu và kiểm tra quyền đối với dữ liệu được truy cập. Ảnh, album và thông tin dung lượng của mỗi tài khoản được quản lý độc lập, nhằm ngăn việc xem hoặc thay đổi dữ liệu của người dùng khác. Việc kiểm tra này áp dụng cho cả thao tác trực tiếp trên ứng dụng và các tác vụ được thực hiện thông qua tác nhân thông minh.

| Mã | Nhu cầu | Chức năng đáp ứng |
|---|---|---|
| TK-01 | Là người dùng mới, tôi muốn đăng ký tài khoản để có không gian lưu trữ ảnh riêng. | Đăng ký tài khoản và thiết lập không gian lưu trữ thuộc tài khoản đó. |
| TK-02 | Là người dùng đã đăng ký, tôi muốn đăng nhập để truy cập lại thư viện ảnh của mình. | Xác thực thông tin đăng nhập và cho phép truy cập dữ liệu của tài khoản tương ứng. |
| TK-03 | Là người dùng, tôi muốn đăng xuất khi ngừng sử dụng ứng dụng để người khác không tiếp tục truy cập thư viện bằng tài khoản của tôi. | Đăng xuất và yêu cầu xác thực lại trước khi tiếp tục truy cập dữ liệu cá nhân. |
| TK-04 | Là người dùng, tôi muốn ảnh và album của mình chỉ được truy cập bằng tài khoản của tôi để bảo vệ dữ liệu cá nhân. | Kiểm tra quyền đối với ảnh, album và thông tin dung lượng; từ chối truy cập hoặc thao tác trên dữ liệu của tài khoản khác. |

**b) Lưu trữ và quản lý thư viện ảnh**

Nhóm chức năng này cho phép người dùng tải ảnh từ thiết bị Android lên đám mây, xem lại những ảnh đã lưu và tổ chức thư viện cá nhân theo nhu cầu sử dụng. Người dùng có thể xem thông tin từng ảnh, đổi tên để dễ nhận biết hoặc xóa những ảnh không còn cần thiết. Với các bộ ảnh có cùng chủ đề, sự kiện hoặc mục đích sử dụng, người dùng có thể tạo album, đổi tên album, thêm hoặc loại ảnh khỏi album và xóa album không còn sử dụng.

Trong quá trình tải ảnh, hệ thống kiểm tra dung lượng còn lại của tài khoản và thông báo kết quả lưu trữ. Những ảnh đã lưu nhưng còn đang được xử lý để phục vụ tìm kiếm cần có trạng thái riêng để người dùng biết ảnh đã sẵn sàng cho truy vấn hay chưa. Hệ thống cũng hiển thị dung lượng đã sử dụng và giới hạn của gói hiện tại; nếu không đủ dung lượng để tải thêm, người dùng được thông báo để giải phóng dữ liệu trước khi tiếp tục.

| Mã | Nhu cầu | Chức năng đáp ứng |
|---|---|---|
| TV-01 | Là người đi du lịch, tôi muốn tải ảnh chuyến đi từ điện thoại lên đám mây và biết ảnh nào đã được lưu để kiểm tra việc lưu trữ bộ ảnh của mình. | Chọn và tải ảnh lên; thông báo kết quả lưu trữ và trạng thái xử lý phục vụ tìm kiếm. |
| TV-02 | Là người chụp ảnh theo sở thích, tôi muốn duyệt ảnh và xem thông tin từng ảnh để phân biệt các buổi chụp và kiểm tra những ảnh đã lưu. | Hiển thị danh sách ảnh, xem ảnh cùng tên, dung lượng và thời điểm tải lên; hiển thị thời gian chụp, địa điểm khi có thông tin tương ứng. |
| TV-03 | Là nhân viên văn phòng, tôi muốn đổi tên ảnh chụp ghi chú sau cuộc họp để dễ nhận biết nội dung khi xem lại. | Đổi tên ảnh đã lưu trữ. |
| TV-04 | Là người thường lưu ảnh chụp màn hình, tôi muốn xóa những ảnh không còn cần dùng để dọn thư viện và dành dung lượng cho ảnh mới. | Xóa ảnh khỏi thư viện và cập nhật dữ liệu liên quan sau khi thao tác thành công. |
| TV-05 | Là người đi du lịch, tôi muốn tạo và xem album riêng cho từng chuyến đi để tìm lại ảnh của chuyến đó thuận tiện hơn. | Tạo album và xem các ảnh thuộc album. |
| TV-06 | Là học sinh/sinh viên, tôi muốn đổi tên album học tập theo môn học hoặc học kỳ để dễ phân biệt các nhóm ảnh đang lưu. | Đổi tên album đã có. |
| TV-07 | Là người dùng, tôi muốn xóa album không còn sử dụng để danh sách album dễ quản lý hơn. | Xóa album theo quy định phân biệt album và ảnh gốc tại QD-04. |
| TV-08 | Là người lưu giữ ảnh gia đình, tôi muốn thêm ảnh còn thiếu hoặc loại ảnh không liên quan khỏi album sinh nhật để tập hợp đúng những ảnh của dịp đó. | Thêm các ảnh đã có trong thư viện vào album hoặc loại ảnh khỏi album. |
| TV-09 | Là người dùng, tôi muốn biết dung lượng đã dùng và giới hạn lưu trữ để chủ động dọn dữ liệu trước khi tải thêm ảnh. | Hiển thị dung lượng sử dụng và giới hạn của gói hiện tại; kiểm tra dung lượng khi tải lên và thông báo khi không đủ chỗ lưu trữ. |

**c) Truy vấn hình ảnh**

Nhóm chức năng này hỗ trợ tìm lại ảnh trong thư viện cá nhân khi người dùng chỉ nhớ một phần nội dung hoặc thông tin liên quan. Người dùng có thể tìm bằng mô tả những gì xuất hiện trong ảnh, như nội dung bài học, đối tượng, màu sắc hoặc bối cảnh, đồng thời kết hợp điều kiện lọc về thời gian chụp và địa điểm khi cần. Thông tin thời gian chụp và địa điểm được ghi nhận từ metadata của ảnh nếu có; thời gian tải lên được quản lý riêng và không tự động thay thế cho thời gian chụp. Hệ thống tìm các ảnh phù hợp với mô tả, áp dụng những điều kiện lọc đã chọn và sắp xếp kết quả theo mức độ phù hợp để người dùng xem lại.

Từ kết quả ban đầu, người dùng có thể thêm, thay đổi hoặc bỏ điều kiện lọc để thu hẹp hay mở rộng phạm vi tìm kiếm. Truy vấn không bắt buộc phải có đủ mô tả nội dung, thời gian và địa điểm. Khi lọc theo thời gian chụp hoặc địa điểm, kết quả chỉ bao gồm những ảnh có thông tin tương ứng và thỏa mãn điều kiện đã chọn. Ảnh thiếu thông tin để đối chiếu không được đưa vào kết quả lọc tương ứng, nhưng vẫn có thể được tìm theo nội dung khi người dùng bỏ điều kiện đó. Trường hợp không tìm thấy ảnh phù hợp cần được phân biệt với lỗi khiến truy vấn không thể thực hiện. Các chức năng truy vấn này được sử dụng khi người dùng tìm kiếm trực tiếp hoặc khi tác nhân thông minh cần tìm ảnh để thực hiện một yêu cầu.

| Mã | Nhu cầu | Chức năng đáp ứng |
|---|---|---|
| TN-01 | Là học sinh/sinh viên, tôi muốn tìm lại ảnh chụp bài học bằng mô tả như “ảnh bảng có đồ thị parabol” để giảm thời gian tìm tài liệu khi ôn tập. | Tìm và sắp xếp ảnh theo mức độ phù hợp với mô tả nội dung hoặc đặc điểm người, vật thể; hiển thị kết quả và thông báo khi không tìm thấy ảnh phù hợp. |
| TN-02 | Là người đi du lịch, tôi muốn kết hợp địa điểm Đà Lạt với thời gian chụp trong năm 2026 để tìm lại ảnh chuyến đi của mình. | Kết hợp tìm kiếm theo mô tả với các điều kiện lọc tùy chọn về thời gian chụp và địa điểm. Chỉ đưa vào kết quả lọc những ảnh có dữ liệu tương ứng và thỏa mãn điều kiện. |
| TN-03 | Là người tham dự hội thảo, sau khi tìm ảnh chụp các buổi thuyết trình, tôi muốn lọc kết quả theo tháng 10 năm 2026 để xem đúng những ảnh thuộc đợt tham dự cần tìm. | Cho phép thêm, thay đổi hoặc bỏ điều kiện lọc và cập nhật kết quả tìm kiếm tương ứng. |

**d) Tương tác với tác nhân thông minh**

Nhóm chức năng này cho phép người dùng giao mục tiêu và trao đổi với tác nhân thông minh bằng ngôn ngữ tự nhiên, chẳng hạn tìm một bộ ảnh rồi tạo album từ các kết quả phù hợp. Tác nhân dựa vào yêu cầu hiện tại và ngữ cảnh hội thoại để xác định công việc, đối tượng và các điều kiện liên quan. Người dùng có thể bổ sung thông tin hoặc điều chỉnh yêu cầu qua những lượt trao đổi tiếp theo; tác nhân hỏi lại khi yêu cầu còn mơ hồ hoặc chưa đủ thông tin cần thiết để thực hiện.

Sau khi xác định được yêu cầu, tác nhân phối hợp các chức năng truy vấn và quản lý thư viện mà hệ thống hỗ trợ để thực hiện từng bước, đồng thời thông báo kết quả cho người dùng. Với yêu cầu chỉ đọc hoặc tìm kiếm, tác nhân có thể trả kết quả trực tiếp. Với thao tác làm thay đổi dữ liệu, tác nhân phải trình bày đối tượng và nội dung thay đổi dự kiến để người dùng kiểm tra, điều chỉnh hoặc hủy; chỉ thực hiện sau khi được xác nhận. Nếu tác vụ nhiều bước chỉ hoàn thành một phần, tác nhân cần cho biết phần đã thực hiện và phần chưa hoàn thành để người dùng nắm được trạng thái xử lý.

| Mã | Nhu cầu | Chức năng đáp ứng |
|---|---|---|
| AI-01 | Là người dùng, tôi muốn mô tả, bổ sung yêu cầu qua hội thoại và được hỏi lại khi cần để tác nhân hiểu đúng công việc tôi muốn thực hiện. | Tiếp nhận yêu cầu và thông tin bổ sung; sử dụng ngữ cảnh hội thoại để xác định tác vụ, đối tượng và điều kiện truy vấn; hỏi thêm khi chưa đủ thông tin cần thiết. |
| AI-02 | Là người đi du lịch, tôi muốn yêu cầu tác nhân tìm ảnh chuyến đi và tạo album từ những ảnh đó để giảm việc tìm rồi chọn từng ảnh thủ công. | Phối hợp truy vấn với các thao tác quản lý ảnh, album mà hệ thống hỗ trợ; trả kết quả và trạng thái thực hiện cho người dùng. |
| AI-03 | Là người lưu giữ ảnh gia đình, tôi muốn kiểm tra và điều chỉnh các ảnh tác nhân đề xuất trước khi tạo album để album chứa đúng những ảnh của dịp tôi muốn lưu lại. | Hiển thị đối tượng và nội dung thay đổi dự kiến; cho phép điều chỉnh danh sách ảnh đề xuất, xác nhận hoặc hủy; chỉ thực hiện thay đổi sau khi được xác nhận. |

Ví dụ, với yêu cầu “Tạo album ảnh đi chơi Đà Lạt vào mùa xuân năm 2026”, tác nhân sử dụng chức năng truy vấn để tìm ảnh, trình bày danh sách đề xuất và tiếp nhận các điều chỉnh. Sau khi người dùng xác nhận danh sách và tên album, hệ thống mới tạo album với những ảnh đã được chọn.

Đối với việc hỏi lại để làm rõ yêu cầu (fallback), nhóm cân nhắc hai hướng thực hiện:

1. Dựa trên luật (rule-based): xây dựng các điều kiện kiểm tra theo từng tác vụ để phát hiện thông tin còn thiếu hoặc đối tượng chưa xác định rõ, rồi đưa ra câu hỏi tương ứng. Ví dụ, yêu cầu đổi tên album nhưng chưa có tên mới thì hỏi tên mới; nếu có nhiều album cùng tên và ngữ cảnh chưa xác định được album cần thao tác thì yêu cầu người dùng chọn. Các điều kiện tùy chọn như thời gian và địa điểm tìm kiếm không được xem là thông tin bắt buộc phải bổ sung.
2. Sử dụng mô hình ngôn ngữ lớn (LLM): cung cấp cho mô hình yêu cầu hiện tại, lịch sử hội thoại, mô tả các chức năng được hỗ trợ và ngữ cảnh liên quan để xác định có cần hỏi thêm hay không, đồng thời sinh câu hỏi phù hợp. Mô hình có thể được tự triển khai hoặc sử dụng thông qua API của nhà cung cấp.

Hướng thực hiện cụ thể sẽ được lựa chọn sau khi thử nghiệm, dựa trên khả năng hỏi đúng thông tin cần thiết, hạn chế hỏi lại không cần thiết, thời gian phản hồi và chi phí triển khai. Việc không tìm thấy ảnh phù hợp không tự động được xem là yêu cầu thiếu thông tin để kích hoạt hỏi lại.

**Các quy định liên quan**

| Mã | Quy định |
|---|---|
| QD-01 | Các thao tác truy cập ảnh, album và thông tin dung lượng yêu cầu người dùng đã đăng nhập và chỉ được thực hiện trên dữ liệu thuộc tài khoản hiện tại. Kiểm tra quyền áp dụng cho cả thao tác trực tiếp và yêu cầu thông qua tác nhân, bao gồm lúc thực hiện thay đổi đã được xác nhận. |
| QD-02 | Dung lượng lưu trữ của tài khoản không được vượt giới hạn gói hiện tại. Hệ thống kiểm tra hạn mức khi tiếp nhận ảnh và cập nhật dung lượng sau khi tải lên hoặc xóa ảnh thành công. Nếu không đủ dung lượng, hệ thống từ chối lưu thêm và thông báo cho người dùng. Giới hạn từng gói và các loại dữ liệu được tính vào hạn mức cần được xác định trong tài liệu phân tích yêu cầu. |
| QD-03 | Ảnh chỉ được báo tải lên thành công khi đã được lưu hoàn chỉnh; thao tác thất bại không được ghi nhận như đã hoàn tất. Nếu ảnh còn đang được xử lý để phục vụ tìm kiếm sau khi lưu, hệ thống phải thể hiện trạng thái này thay vì thông báo ảnh đã sẵn sàng cho mọi loại truy vấn. |
| QD-04 | Loại ảnh khỏi album hoặc xóa album chỉ thay đổi việc tổ chức ảnh, không xóa ảnh gốc trong thư viện. Xóa ảnh khỏi thư viện sẽ loại bỏ ảnh khỏi các album có chứa ảnh đó và cập nhật dung lượng sau khi xóa thành công. |
| QD-05 | Tác nhân được trả trực tiếp kết quả chỉ đọc hoặc tìm kiếm. Trước khi thay đổi dữ liệu, tác nhân phải trình bày đối tượng và nội dung thay đổi, rồi chờ người dùng xác nhận hoặc hủy. Khi chưa xác nhận hoặc đã hủy, thay đổi không được thực hiện. Nếu đề xuất được chỉnh sửa hoặc đối tượng thay đổi làm cho phương án không còn đúng với nội dung đã xác nhận, hệ thống phải trình bày lại đề xuất và yêu cầu xác nhận mới. |
| QD-06 | Truy vấn không bắt buộc có cả mô tả nội dung, thời gian và địa điểm. Khi áp dụng bộ lọc thời gian chụp hoặc địa điểm, chỉ những ảnh có dữ liệu tương ứng và thỏa mãn điều kiện mới được đưa vào kết quả. Hệ thống không tự bỏ điều kiện người dùng đã chọn. Tác nhân chỉ hỏi thêm khi yêu cầu mơ hồ hoặc thiếu ngữ cảnh cần thiết để xác định đối tượng, điều kiện hay thao tác mong muốn; không coi việc ảnh thiếu metadata là do người dùng cung cấp thiếu điều kiện. |
| QD-07 | Tác nhân chỉ thực hiện các chức năng được hỗ trợ. Yêu cầu ngoài phạm vi hoặc lỗi xử lý phải được thông báo rõ. Trường hợp không tìm thấy ảnh phù hợp cần được phân biệt với trường hợp hệ thống không thể thực hiện truy vấn do lỗi. |
| QD-08 | Khi yêu cầu nhiều bước chỉ hoàn thành một phần, hệ thống phải cho biết phần đã thực hiện và phần chưa hoàn thành. Việc gửi lại cùng một xác nhận không được làm lặp thao tác thay đổi dữ liệu đã thành công. Cơ chế xử lý lỗi và tiếp tục tác vụ sẽ được đặc tả ở giai đoạn phân tích, thiết kế. |

#### 3.1.2. Kiến trúc tổng thể phần mềm

Hệ thống được đề xuất xây dựng theo kiến trúc phân lớp kết hợp mô hình Client–Server. Trong kiến trúc này, ứng dụng Android đóng vai trò là phía khách hàng (Client), cung cấp giao diện tương tác với người dùng; phía máy chủ (Server) chịu trách nhiệm tiếp nhận và xử lý các yêu cầu nghiệp vụ, kiểm soát quyền truy cập, phối hợp với tác nhân thông minh và quản lý dữ liệu; trong khi đó, hệ thống lưu trữ đám mây đảm nhiệm việc lưu trữ hình ảnh và các dữ liệu liên quan. Cách tổ chức này giúp tách biệt giao diện người dùng, xử lý nghiệp vụ và lưu trữ dữ liệu, qua đó tạo thuận lợi cho việc phát triển, kiểm thử, bảo trì và mở rộng hệ thống.

Kiến trúc tổng thể được chia thành bốn thành phần chính: (1) lớp ứng dụng Android; (2) lớp dịch vụ và xử lý nghiệp vụ phía máy chủ; (3) lớp tác nhân thông minh; và (4) lớp lưu trữ dữ liệu. Các thành phần giao tiếp với nhau thông qua những giao diện được xác định rõ ràng. Trong đó, ứng dụng Android gửi yêu cầu đến máy chủ thông qua giao tiếp mạng an toàn; máy chủ xử lý các yêu cầu và truy xuất dữ liệu từ những dịch vụ lưu trữ tương ứng. Tác nhân thông minh được tích hợp như một thành phần xử lý yêu cầu bằng ngôn ngữ tự nhiên, nhưng không được phép vượt qua các quy tắc nghiệp vụ và cơ chế phân quyền của hệ thống.

a) Lớp ứng dụng Android (Client Layer)

Lớp ứng dụng Android là thành phần người dùng trực tiếp tương tác. Lớp này cung cấp giao diện để đăng ký, đăng nhập, xem kho hình ảnh, tải hình ảnh lên hệ thống, xem thông tin hình ảnh, tổ chức hình ảnh theo album và nhập yêu cầu bằng ngôn ngữ tự nhiên để tương tác với tác nhân thông minh.

Bên cạnh việc hiển thị dữ liệu, ứng dụng chịu trách nhiệm tiếp nhận thao tác của người dùng, kiểm tra tính hợp lệ cơ bản của dữ liệu đầu vào và gửi yêu cầu đến máy chủ. Khi nhận được phản hồi, ứng dụng hiển thị kết quả tìm kiếm, trạng thái thực hiện thao tác, thông báo lỗi hoặc yêu cầu xác nhận khi cần thiết. Đối với những thao tác làm thay đổi dữ liệu, giao diện cần thể hiện rõ đối tượng và nội dung thay đổi dự kiến để người dùng kiểm tra trước khi xác nhận.

Ứng dụng không trực tiếp quyết định quyền truy cập vào dữ liệu và không chứa thông tin bí mật dùng để kết nối trực tiếp đến hệ thống lưu trữ hoặc dịch vụ trí tuệ nhân tạo. Những kiểm tra trên thiết bị chỉ nhằm cải thiện trải nghiệm sử dụng; việc xác thực và phân quyền có tính quyết định vẫn phải được thực hiện ở phía máy chủ. Cách tổ chức này hạn chế nguy cơ người dùng can thiệp vào ứng dụng để thực hiện những thao tác vượt quá quyền được cấp.

b) Lớp dịch vụ và xử lý nghiệp vụ phía máy chủ (Backend Layer)

Lớp Backend là trung tâm xử lý các yêu cầu từ ứng dụng Android. Thành phần này cung cấp các giao diện lập trình ứng dụng (API) để ứng dụng gửi yêu cầu và nhận kết quả. Các API được tổ chức theo nhóm chức năng, bao gồm xác thực tài khoản, tải lên và truy xuất hình ảnh, quản lý album, tìm kiếm hình ảnh, quản lý dung lượng lưu trữ và tương tác với tác nhân thông minh.

Khi tiếp nhận một yêu cầu, Backend cần kiểm tra thông tin xác thực, xác định tài khoản gửi yêu cầu và kiểm tra quyền thực hiện thao tác tương ứng. Sau đó, hệ thống kiểm tra tính hợp lệ của dữ liệu đầu vào, thực hiện các quy tắc nghiệp vụ và truy xuất hoặc cập nhật dữ liệu khi được phép. Kết quả xử lý được trả về ứng dụng theo một cấu trúc thống nhất để thuận tiện cho việc hiển thị và xử lý lỗi.

Backend cũng chịu trách nhiệm bảo đảm sự độc lập giữa các không gian lưu trữ của người dùng. Mọi truy vấn hình ảnh, album hoặc thông tin dung lượng phải được giới hạn trong phạm vi tài khoản đã được xác thực. Không được sử dụng trực tiếp mã tài khoản do ứng dụng gửi lên như bằng chứng về quyền truy cập; thay vào đó, máy chủ phải xác định danh tính từ thông tin xác thực hợp lệ và kiểm tra quyền đối với từng đối tượng dữ liệu.

Đối với chức năng tải hình ảnh lên, Backend phối hợp với hệ thống lưu trữ để tiếp nhận hoặc cấp quyền tải lên theo cơ chế được thiết kế, đồng thời kiểm tra giới hạn dung lượng của tài khoản. Thông tin mô tả hình ảnh, vị trí lưu trữ, thời điểm tải lên và các dữ liệu cần thiết khác được ghi nhận để phục vụ việc hiển thị, truy vấn và quản lý về sau. Việc cập nhật thông tin và dung lượng cần được tổ chức nhất quán nhằm hạn chế tình trạng dữ liệu bị ghi nhận sai khi quá trình tải lên thất bại hoặc bị gián đoạn.

c) Lớp tác nhân thông minh (Intelligent Agent Layer)

Lớp tác nhân thông minh cho phép người dùng tương tác với kho hình ảnh bằng ngôn ngữ tự nhiên thay vì phải cung cấp đầy đủ các điều kiện tìm kiếm theo biểu mẫu hoặc thao tác thủ công qua nhiều màn hình. Thành phần này có thể sử dụng một mô hình ngôn ngữ lớn (Large Language Model – LLM) thông qua dịch vụ bên ngoài hoặc một mô hình được triển khai riêng, tùy theo công nghệ và điều kiện tài nguyên mà nhóm lựa chọn.

Khi nhận được yêu cầu từ người dùng, tác nhân phân tích nội dung để xác định ý định, đối tượng cần thao tác và các điều kiện liên quan. Đối với yêu cầu tìm kiếm, tác nhân chuyển đổi mô tả tự nhiên thành các điều kiện truy vấn phù hợp, chẳng hạn như nội dung hình ảnh, thời gian, địa điểm hoặc những đặc điểm được người dùng đề cập. Hệ thống sử dụng thông tin đã được ghi nhận trong kho dữ liệu để tìm kiếm và xếp hạng các kết quả phù hợp, sau đó trả về danh sách hình ảnh để người dùng xem xét.

Để hỗ trợ việc tìm kiếm theo nội dung hình ảnh, hệ thống cần có cơ chế xử lý và lập chỉ mục thông tin hình ảnh sau khi tải lên. Tùy theo phương án triển khai, thông tin này có thể bao gồm siêu dữ liệu như thời gian và kích thước ảnh, mô tả nội dung ảnh do mô hình thị giác tạo ra, nhãn đối tượng hoặc biểu diễn đặc trưng phục vụ tìm kiếm ngữ nghĩa. Những dữ liệu cần thiết sẽ được lưu trữ hoặc lập chỉ mục để giảm việc phải xử lý lại toàn bộ hình ảnh trong mỗi lần truy vấn. Việc sử dụng mô hình thị giác hoặc phương pháp tìm kiếm ngữ nghĩa cụ thể cần được nhóm lựa chọn trong giai đoạn thiết kế.

Đối với yêu cầu quản lý dữ liệu, tác nhân xác định thao tác mong muốn, chẳng hạn như tạo album, đổi tên hình ảnh hoặc album, thêm hình ảnh vào album hay xóa dữ liệu. Thay vì tự ý sửa đổi dữ liệu, tác nhân cần chuyển yêu cầu thành một thao tác có cấu trúc để Backend kiểm tra và xử lý. Khi yêu cầu chưa rõ ràng hoặc có nhiều cách hiểu, hệ thống yêu cầu người dùng cung cấp thêm thông tin trước khi tiếp tục.

Đặc biệt, đối với các thao tác làm thay đổi dữ liệu, quy trình xử lý cần bao gồm bước trình bày nội dung thay đổi dự kiến và yêu cầu người dùng xác nhận. Chỉ khi nhận được xác nhận hợp lệ, hệ thống mới thực hiện thao tác thông qua các dịch vụ nghiệp vụ được cấp quyền. Tác nhân không được trực tiếp truy cập cơ sở dữ liệu bằng quyền không giới hạn, tự tạo câu lệnh tùy ý để thay đổi dữ liệu hoặc bỏ qua cơ chế xác thực và phân quyền. Cách tổ chức này giúp kiểm soát rủi ro do việc hiểu sai yêu cầu, đồng thời duy trì tính nhất quán và an toàn của dữ liệu.

d) Lớp lưu trữ dữ liệu (Data Storage Layer)

Lớp lưu trữ dữ liệu được đề xuất tổ chức thành hai nhóm chính: lưu trữ tệp hình ảnh và lưu trữ dữ liệu có cấu trúc.

Nhóm thứ nhất là dịch vụ lưu trữ đối tượng trên đám mây (Object Storage), dùng để lưu nội dung hình ảnh gốc và, nếu cần, các phiên bản ảnh thu nhỏ hoặc ảnh đã xử lý. Việc tách nội dung tệp khỏi dữ liệu nghiệp vụ giúp hệ thống quản lý số lượng hình ảnh lớn mà không cần lưu toàn bộ dữ liệu nhị phân trực tiếp trong cơ sở dữ liệu. Mỗi hình ảnh có thể được liên kết với một định danh và thông tin tham chiếu đến vị trí lưu trữ tương ứng.

Nhóm thứ hai là cơ sở dữ liệu dùng để quản lý tài khoản, thông tin hình ảnh, album, quan hệ giữa hình ảnh và album, thông tin dung lượng sử dụng, siêu dữ liệu phục vụ tìm kiếm và các trạng thái cần thiết cho quá trình xử lý. Cơ sở dữ liệu cần hỗ trợ việc truy vấn theo tài khoản, quản lý quan hệ dữ liệu và cập nhật các thông tin liên quan một cách nhất quán.

Nếu triển khai tìm kiếm ngữ nghĩa, hệ thống có thể bổ sung một thành phần lập chỉ mục hoặc cơ sở dữ liệu vector để lưu trữ biểu diễn đặc trưng của hình ảnh và thực hiện tìm kiếm theo mức độ tương đồng. Đây là thành phần mở rộng theo nhu cầu thực tế, không bắt buộc phải triển khai như một dịch vụ độc lập ngay từ phiên bản đầu tiên. Nhóm có thể lựa chọn phương án phù hợp với quy mô dữ liệu, độ phức tạp của chức năng tìm kiếm và tài nguyên được cấp.

Dữ liệu của mỗi tài khoản phải được quản lý độc lập. Đặc biệt, tác nhân thông minh không được phép truy cập trực tiếp vào cơ sở dữ liệu, kho lưu trữ hình ảnh hoặc tự ý đọc dữ liệu thuộc tài khoản người dùng. Khi cần tìm kiếm hình ảnh hoặc thực hiện các yêu cầu quản lý dữ liệu, tác nhân chỉ được gọi các chức năng Backend đã được cho phép. Backend có trách nhiệm xác thực người dùng, kiểm tra quyền truy cập và giới hạn dữ liệu trả về trong phạm vi tài khoản tương ứng trước khi thực hiện yêu cầu. Tác nhân chỉ được sử dụng dữ liệu được Backend cung cấp để xử lý yêu cầu, không được vượt qua cơ chế phân quyền hoặc truy xuất dữ liệu của tài khoản khác. Các thông tin nhạy cảm và thông tin xác thực cần được bảo vệ phù hợp, trong khi dữ liệu truyền qua mạng cần sử dụng kết nối được mã hóa.

e) Luồng xử lý tổng quát của hệ thống

Quy trình hoạt động tổng quát được đề xuất như sau:

1. Người dùng đăng nhập vào ứng dụng Android và gửi yêu cầu thông qua giao diện tương ứng.

2. Ứng dụng gửi yêu cầu đến Backend thông qua API sử dụng kết nối an toàn. Backend xác thực tài khoản, kiểm tra quyền truy cập và xác định loại yêu cầu cần xử lý.

3. Nếu là yêu cầu tải hình ảnh, hệ thống kiểm tra dung lượng lưu trữ còn lại của tài khoản. Nếu đáp ứng yêu cầu, hệ thống tiếp nhận hình ảnh, lưu tệp vào kho lưu trữ và ghi nhận các thông tin cần thiết vào cơ sở dữ liệu. Sau đó, hệ thống thực hiện các công việc xử lý hình ảnh cần thiết, bao gồm trích xuất siêu dữ liệu, tạo mô tả nội dung và lập chỉ mục phục vụ tìm kiếm.

4. Nếu là yêu cầu tìm kiếm, hệ thống cung cấp chức năng truy vấn hình ảnh trong hai trường hợp: khi người dùng trực tiếp tìm kiếm hình ảnh và khi tác nhân thông minh cần truy xuất hình ảnh để thực hiện một yêu cầu của người dùng. Đối với tìm kiếm trực tiếp, hệ thống tiếp nhận từ khóa hoặc câu truy vấn, sau đó tìm kiếm và trả về các hình ảnh phù hợp. Đối với yêu cầu thông qua tác nhân thông minh, tác nhân phân tích ý định của người dùng, xác định thông tin cần tìm kiếm và sử dụng chức năng truy vấn để lấy danh sách hình ảnh phù hợp làm cơ sở thực hiện các bước tiếp theo. Kết quả truy vấn phải tuân thủ quyền truy cập và phạm vi dữ liệu của tài khoản người dùng.

5. Nếu là yêu cầu quản lý dữ liệu, hệ thống hỗ trợ hai hình thức tiếp nhận và xử lý yêu cầu quản lý dữ liệu. Đối với thao tác trực tiếp trên giao diện, khi người dùng thực hiện các chức năng như tạo album, đổi tên hình ảnh hoặc album, sắp xếp hình ảnh vào album hay xóa hình ảnh và album, Backend tiếp nhận yêu cầu từ ứng dụng Android, sau đó thực hiện thao tác tương ứng. Đối với yêu cầu thông qua hội thoại, tác nhân thông minh phân tích ý định của người dùng, xác định tác vụ cần thực hiện và gọi các chức năng Backend phù hợp. Với những thao tác làm thay đổi dữ liệu được thực hiện thông qua tác nhân thông minh, hệ thống phải hiển thị thông tin dự kiến thay đổi để người dùng kiểm tra và xác nhận trước khi thực thi. Nếu yêu cầu chưa rõ ràng, tác nhân cần hỏi lại để làm rõ trước khi tiếp tục. Trong cả hai hình thức, mọi thao tác đều phải tuân thủ quyền truy cập và phạm vi dữ liệu của tài khoản người dùng.

6. Backend trả kết quả về ứng dụng Android để hiển thị cho người dùng. Nếu xảy ra lỗi, hệ thống thông báo trạng thái phù hợp và không được xem một thao tác thất bại là đã hoàn thành.

Với những yêu cầu nhiều bước, chẳng hạn như tạo album từ các hình ảnh tìm được bằng mô tả tự nhiên, hệ thống có thể chia quá trình thành các bước tìm kiếm, trình bày danh sách dự kiến, tiếp nhận điều chỉnh và xác nhận, sau đó mới thực hiện tạo album. Trạng thái xử lý cần được quản lý rõ ràng để tránh thực hiện trùng thao tác khi người dùng gửi lại yêu cầu hoặc khi kết nối mạng bị gián đoạn.

f) Định hướng bảo mật, độ tin cậy và khả năng mở rộng

Về bảo mật, hệ thống sử dụng cơ chế xác thực tài khoản, kiểm tra quyền truy cập tại Backend, mã hóa dữ liệu truyền qua mạng và chỉ cho phép truy cập vào kho lưu trữ của tài khoản tương ứng. Đặc biệt, tác nhân thông minh không được phép truy cập trực tiếp vào cơ sở dữ liệu, kho lưu trữ hình ảnh hoặc tự ý truy xuất dữ liệu tài khoản của người dùng. Khi cần thực hiện các chức năng tìm kiếm và quản lý hình ảnh, tác nhân chỉ được phép sử dụng các chức năng Backend được cấp quyền. Backend chịu trách nhiệm xác thực yêu cầu, kiểm tra quyền truy cập và bảo đảm dữ liệu được cung cấp hoặc thay đổi chỉ thuộc phạm vi tài khoản tương ứng. Tác nhân không được phép vượt qua cơ chế phân quyền hoặc truy cập dữ liệu của tài khoản khác. Các khóa bí mật và thông tin xác thực dịch vụ không được nhúng trực tiếp trong ứng dụng Android hoặc đưa lên kho mã nguồn. Đối với việc tích hợp mô hình trí tuệ nhân tạo của bên thứ ba, nhóm cần đánh giá loại dữ liệu được gửi đến dịch vụ, chính sách xử lý dữ liệu và các yêu cầu bảo vệ quyền riêng tư trước khi lựa chọn phương án triển khai.

Về độ tin cậy, các thao tác ghi và xóa dữ liệu cần có cơ chế kiểm soát lỗi, ghi nhận trạng thái và xử lý trường hợp một phần quy trình thất bại. Ví dụ, khi tải hình ảnh lên không thành công, hệ thống không được ghi nhận hình ảnh như một tệp đã lưu trữ hoàn chỉnh. Tương tự, việc xóa hình ảnh cần xem xét sự nhất quán giữa tệp trong kho lưu trữ và bản ghi tương ứng trong cơ sở dữ liệu. Các hoạt động quan trọng có thể được ghi nhật ký để hỗ trợ phát hiện lỗi và kiểm tra quá trình xử lý.

Về khả năng mở rộng, kiến trúc phân lớp cho phép nhóm thay đổi hoặc nâng cấp từng thành phần tương đối độc lập. Ứng dụng Android có thể được bổ sung giao diện mới mà không phải thay đổi toàn bộ cơ chế lưu trữ. Backend có thể mở rộng các API theo nhu cầu nghiệp vụ; thành phần xử lý hình ảnh có thể chuyển sang xử lý nền khi số lượng dữ liệu tăng; và mô hình trí tuệ nhân tạo có thể được thay thế hoặc nâng cấp thông qua một giao diện tích hợp thống nhất. Trong giai đoạn đầu, hệ thống có thể triển khai trên quy mô nhỏ để giảm độ phức tạp, sau đó mở rộng khi kết quả kiểm thử và nhu cầu sử dụng cho thấy cần thiết.

Như vậy, kiến trúc được đề xuất phân định rõ vai trò của ứng dụng Android, Backend, tác nhân thông minh và hệ thống lưu trữ dữ liệu. Trong đó, Backend giữ vai trò kiểm soát nghiệp vụ và quyền truy cập; tác nhân thông minh hỗ trợ diễn giải yêu cầu bằng ngôn ngữ tự nhiên; còn các dịch vụ lưu trữ bảo đảm việc quản lý hình ảnh và thông tin liên quan. Cấu trúc này phù hợp với mục tiêu xây dựng hệ thống lưu trữ hình ảnh cá nhân có khả năng truy vấn và quản lý dữ liệu thông qua ngôn ngữ tự nhiên, đồng thời tạo cơ sở cho việc kiểm thử và mở rộng trong các giai đoạn tiếp theo.

### 3.2. Phần cứng

Hệ thống được đề xuất triển khai theo mô hình ứng dụng di động kết hợp dịch vụ đám mây. Do hình ảnh được lưu trữ và xử lý trên hạ tầng phía máy chủ, thiết bị của người dùng không cần phải có cấu hình phần cứng quá cao. Tuy nhiên, hệ thống vẫn cần các thiết bị phù hợp để chạy ứng dụng Android, thực hiện giao tiếp qua mạng, lưu trữ dữ liệu hình ảnh trên đám mây và cung cấp tài nguyên tính toán cho các chức năng xử lý dữ liệu cũng như tác nhân thông minh.

Trong phạm vi đồ án môn Nhập môn Công nghệ phần mềm, phần cứng được xem xét theo ba nhóm chính: (1) thiết bị đầu cuối của người dùng; (2) hạ tầng máy chủ và lưu trữ đám mây; và (3) thiết bị phục vụ phát triển, kiểm thử và vận hành hệ thống. Phương án ưu tiên sử dụng các thiết bị sẵn có và dịch vụ đám mây phù hợp nhằm hạn chế chi phí đầu tư ban đầu, đồng thời bảo đảm khả năng triển khai và kiểm thử các chức năng chính của đề tài.

a) Thiết bị đầu cuối của người dùng

Thiết bị đầu cuối là điện thoại thông minh hoặc máy tính bảng chạy hệ điều hành Android, được sử dụng để cài đặt và vận hành ứng dụng. Thiết bị cần có khả năng kết nối Internet, truy cập thư viện ảnh cục bộ, hiển thị hình ảnh và thực hiện các thao tác tương tác với tác nhân thông minh.

Cấu hình phần cứng tối thiểu đề xuất cho thiết bị đầu cuối được trình bày trong bảng sau:

| Thành phần | Yêu cầu đề xuất | Mục đích sử dụng |
|---|---|---|
| Thiết bị | Điện thoại thông minh hoặc máy tính bảng hỗ trợ Android | Chạy ứng dụng và tương tác với hệ thống |
| Bộ xử lý (CPU) | Bộ xử lý di động đáp ứng yêu cầu của Android | Xử lý giao diện và giao tiếp mạng |
| Bộ nhớ RAM | Dự kiến tối thiểu 3 GB; khuyến nghị 4 GB trở lên | Hỗ trợ ứng dụng hoạt động và hiển thị hình ảnh |
| Bộ nhớ trong | Đủ dung lượng cài đặt ứng dụng và lưu bộ nhớ đệm | Phục vụ cài đặt và xử lý tạm thời |
| Màn hình | Màn hình cảm ứng | Hiển thị hình ảnh và kết quả tìm kiếm |
| Kết nối mạng | Wi-Fi hoặc dữ liệu di động | Tải ảnh lên và truy vấn dữ liệu |
| Camera và thư viện ảnh | Có thể truy cập thư viện ảnh; camera không bắt buộc nếu chỉ tải ảnh có sẵn | Cung cấp nguồn hình ảnh đầu vào |

Các thông số trên là mức cấu hình mục tiêu ban đầu để nhóm tham khảo khi xây dựng và kiểm thử ứng dụng, không phải kết quả đo đạc về khả năng tương thích trên mọi thiết bị Android. Phiên bản Android tối thiểu và yêu cầu bộ nhớ chính thức cần được xác định dựa trên công nghệ phát triển được lựa chọn, các thư viện sử dụng và kết quả kiểm thử thực tế.

Về nguyên tắc, thiết bị đầu cuối chỉ thực hiện những tác vụ cần thiết cho giao diện và giao tiếp với hệ thống. Những công việc có yêu cầu tài nguyên tính toán lớn, chẳng hạn như phân tích nội dung hình ảnh bằng mô hình trí tuệ nhân tạo hoặc lập chỉ mục phục vụ tìm kiếm, được ưu tiên thực hiện ở phía máy chủ hoặc thông qua dịch vụ chuyên dụng. Cách tổ chức này giúp ứng dụng có thể hoạt động trên nhiều thiết bị Android khác nhau mà không yêu cầu người dùng sở hữu điện thoại có cấu hình cao.

Ngoài ra, thiết bị cần có đủ dung lượng trống để lựa chọn và xử lý tạm thời các hình ảnh trước khi tải lên. Tuy nhiên, dung lượng lưu trữ ảnh lâu dài của tài khoản được quản lý trên đám mây, không phụ thuộc trực tiếp vào dung lượng bộ nhớ trong của điện thoại. Việc hiển thị ảnh có thể sử dụng bộ nhớ đệm nhằm cải thiện tốc độ truy cập, nhưng bộ nhớ đệm không được xem là bản lưu trữ chính thức của dữ liệu.

b) Hạ tầng máy chủ và dịch vụ lưu trữ đám mây

Hạ tầng phía máy chủ là thành phần quan trọng của hệ thống, chịu trách nhiệm tiếp nhận yêu cầu từ ứng dụng, xử lý nghiệp vụ, quản lý quyền truy cập và kết nối với các dịch vụ lưu trữ dữ liệu. Do đề tài hướng đến việc lưu trữ hình ảnh trên đám mây, nhóm đề xuất ưu tiên sử dụng máy chủ ảo hoặc nền tảng triển khai ứng dụng trên đám mây thay vì tự đầu tư máy chủ vật lý trong giai đoạn đầu.

Hạ tầng này bao gồm các thành phần sau:

1. Máy chủ Backend: Thực thi API, xử lý các quy tắc nghiệp vụ, xác thực và phân quyền người dùng, điều phối các yêu cầu tìm kiếm và quản lý dữ liệu. Máy chủ có thể được triển khai trên máy chủ ảo hoặc nền tảng ứng dụng đám mây có khả năng chạy công nghệ Backend được nhóm lựa chọn.

2. Hệ thống cơ sở dữ liệu: Lưu trữ thông tin tài khoản, thông tin và siêu dữ liệu hình ảnh, album, quan hệ giữa hình ảnh và album, dung lượng sử dụng cùng những dữ liệu phục vụ tìm kiếm. Cơ sở dữ liệu cần có cơ chế sao lưu và khả năng khôi phục phù hợp với phạm vi triển khai.

3. Dịch vụ lưu trữ đối tượng: Lưu nội dung tệp hình ảnh và các phiên bản ảnh bổ sung nếu hệ thống có nhu cầu. Dịch vụ cần hỗ trợ quản lý dữ liệu theo định danh, kiểm soát quyền truy cập và mở rộng dung lượng khi số lượng hình ảnh tăng lên.

4. Tài nguyên xử lý hình ảnh: Cung cấp năng lực tính toán để đọc siêu dữ liệu, tạo ảnh thu nhỏ, trích xuất đặc trưng hoặc tạo mô tả nội dung hình ảnh phục vụ truy vấn. Trong phiên bản đầu tiên, các tác vụ này có thể được thực hiện trên CPU hoặc thông qua dịch vụ xử lý ảnh và trí tuệ nhân tạo bên ngoài. Việc sử dụng GPU chỉ cần xem xét nếu nhóm triển khai mô hình có yêu cầu tính toán lớn trên hạ tầng riêng.

5. Dịch vụ hỗ trợ vận hành: Bao gồm các thành phần cần thiết để theo dõi trạng thái ứng dụng, ghi nhật ký lỗi, quản lý cấu hình, lưu trữ bản sao dự phòng và kiểm tra tình trạng hoạt động của hệ thống.

Đối với máy chủ Backend, nhóm có thể sử dụng cấu hình tài nguyên ban đầu ở mức thấp để phục vụ phát triển và trình diễn. Chẳng hạn, một máy chủ có 2 vCPU và 4 GB RAM có thể được xem là cấu hình khởi điểm để thử nghiệm một Backend gọn nhẹ. Đây chỉ là mức tham khảo, không phải yêu cầu đã được xác nhận hoặc bảo đảm đáp ứng mọi tải xử lý. Cấu hình thực tế cần được điều chỉnh dựa trên công nghệ triển khai, số lượng người dùng đồng thời, kích thước hình ảnh và khối lượng công việc xử lý.

Trong trường hợp sử dụng cơ sở dữ liệu và dịch vụ lưu trữ do nhà cung cấp đám mây quản lý, nhóm không nhất thiết phải dành riêng một máy chủ vật lý cho từng thành phần. Các dịch vụ có thể được cung cấp độc lập hoặc cùng nằm trên một nền tảng tùy theo phương án triển khai. Đối với môi trường thử nghiệm, Backend và cơ sở dữ liệu có thể dùng chung một máy chủ nếu bảo đảm đủ tài nguyên và có cơ chế bảo vệ dữ liệu phù hợp. Khi hệ thống mở rộng, nhóm có thể tách các thành phần để dễ quản lý và nâng cấp.

Dung lượng lưu trữ cần được xác định theo số lượng người dùng dự kiến, số lượng hình ảnh trung bình của mỗi người dùng và kích thước trung bình của một hình ảnh. Có thể ước lượng dung lượng dữ liệu hình ảnh theo công thức:

$S_{ảnh} = N × M × S_{trung bình}$

Trong đó:

($S_{ảnh}$) là tổng dung lượng lưu trữ hình ảnh ước tính của hệ thống.

(N) là số lượng tài khoản người dùng dự kiến.

(M) là số lượng hình ảnh trung bình của mỗi tài khoản.

($S_{trung bình}$) là kích thước trung bình của một hình ảnh.

Dung lượng thực tế cần được cộng thêm phần dành cho siêu dữ liệu, ảnh thu nhỏ, chỉ mục tìm kiếm, bản sao dự phòng và các dữ liệu phát sinh khác nếu có. Chẳng hạn, nếu thử nghiệm với 100 tài khoản, mỗi tài khoản lưu trung bình 1.000 hình ảnh và mỗi ảnh có kích thước trung bình 3 MB, tổng dung lượng ảnh gốc ước tính là:

100 × 1.000 × 3 = 300.000 MB ≈ 300 GB

Tương đương khoảng 300 GB theo đơn vị thập phân, chưa tính phần dung lượng bổ sung. Đây là ví dụ minh họa cách ước lượng, không phải quy mô người dùng hoặc dung lượng đã được nhóm thống nhất. Trong phạm vi đồ án, nhóm có thể sử dụng một tập dữ liệu thử nghiệm nhỏ hơn và tăng quy mô khi cần kiểm tra khả năng đáp ứng của hệ thống.

Bên cạnh dung lượng, hạ tầng cần đáp ứng yêu cầu về bảo mật và độ tin cậy. Việc truy cập dữ liệu phải được giới hạn theo tài khoản; các giao tiếp qua mạng cần sử dụng HTTPS; quyền truy cập của dịch vụ vào kho lưu trữ phải được giới hạn theo chức năng; và dữ liệu quan trọng cần có phương án sao lưu, khôi phục. Nhóm cũng cần xem xét giới hạn dung lượng, giới hạn băng thông, chi phí lưu trữ và chi phí truy xuất dữ liệu của nhà cung cấp trước khi quyết định sử dụng dịch vụ cụ thể.

c) Hạ tầng phục vụ tác nhân thông minh

Tác nhân thông minh là thành phần giúp người dùng truy vấn và quản lý hình ảnh bằng ngôn ngữ tự nhiên. Yêu cầu phần cứng của thành phần này phụ thuộc đáng kể vào phương án triển khai mô hình trí tuệ nhân tạo.

Trong phương án ưu tiên cho đồ án, nhóm có thể tích hợp mô hình ngôn ngữ thông qua API của một nhà cung cấp dịch vụ. Khi đó, việc suy luận của mô hình được thực hiện trên hạ tầng của nhà cung cấp, còn hệ thống của nhóm chủ yếu cần tài nguyên để tiếp nhận yêu cầu, điều phối các công cụ truy vấn, kiểm tra kết quả và quản lý trạng thái hội thoại. Phương án này giúp giảm nhu cầu đầu tư GPU và đơn giản hóa việc triển khai ban đầu. Tuy nhiên, nhóm cần xem xét chi phí sử dụng, giới hạn số lượng yêu cầu, độ trễ mạng, khả năng cung cấp dịch vụ và chính sách xử lý dữ liệu của nhà cung cấp.

Đối với chức năng tìm kiếm theo nội dung hình ảnh, nhóm cần xác định riêng phương án xử lý ảnh. Nếu sử dụng dịch vụ thị giác máy tính bên ngoài, hệ thống không cần trực tiếp trang bị GPU cho tác vụ đó, nhưng có thể phát sinh chi phí theo số lượng ảnh hoặc yêu cầu xử lý. Nếu tự triển khai mô hình trên máy chủ, nhóm cần đánh giá dung lượng RAM, năng lực CPU, bộ nhớ lưu mô hình và khả năng sử dụng GPU theo mô hình được chọn. Trong giai đoạn thử nghiệm, có thể bắt đầu bằng CPU hoặc một dịch vụ xử lý có sẵn để kiểm chứng quy trình trước khi cân nhắc đầu tư thêm tài nguyên tính toán.

Ngoài mô hình ngôn ngữ và mô hình xử lý ảnh, hệ thống có thể cần một thành phần lập chỉ mục để hỗ trợ truy vấn trên tập hợp hình ảnh lớn. Thành phần này có thể được triển khai bằng cơ sở dữ liệu hiện có hoặc một dịch vụ chuyên dụng tùy theo phương pháp tìm kiếm. Do đó, việc sử dụng GPU, máy chủ chuyên dụng cho AI hoặc cơ sở dữ liệu vector độc lập chưa phải là yêu cầu bắt buộc ngay từ đầu; các quyết định này cần dựa trên kết quả thử nghiệm và kiến trúc phần mềm cuối cùng.

d) Phương án trang bị và triển khai đề xuất

Để phù hợp với thời gian và nguồn lực của một đồ án học phần, nhóm đề xuất tận dụng thiết bị cá nhân và sử dụng dịch vụ đám mây theo nhu cầu. Phương án triển khai được chia thành ba giai đoạn:

1. Giai đoạn phát triển: Sử dụng máy tính cá nhân để xây dựng ứng dụng, Backend và các thành phần xử lý dữ liệu. Các dịch vụ có thể được chạy cục bộ hoặc sử dụng môi trường thử nghiệm trên đám mây. Dữ liệu kiểm thử cần được lựa chọn phù hợp, tránh sử dụng hình ảnh cá nhân nhạy cảm khi chưa có biện pháp bảo vệ cần thiết.

2. Giai đoạn tích hợp và kiểm thử: Triển khai các thành phần cần thiết trên môi trường thống nhất, kiểm tra giao tiếp giữa ứng dụng Android, Backend, cơ sở dữ liệu, kho lưu trữ và tác nhân thông minh. Nhóm cần đánh giá thời gian phản hồi, độ chính xác của kết quả tìm kiếm, khả năng xử lý các thao tác quản lý dữ liệu, hành vi khi mất kết nối và việc kiểm soát quyền truy cập giữa các tài khoản.

3. Giai đoạn trình diễn và đánh giá: Sử dụng thiết bị Android thực tế để trình diễn các chức năng chính. Backend và dữ liệu được triển khai trên môi trường có thể truy cập ổn định trong buổi đánh giá. Quy mô tài nguyên được lựa chọn theo số lượng người dùng và khối lượng dữ liệu dự kiến trong buổi trình diễn, không nhất thiết phải xây dựng hạ tầng có khả năng phục vụ số lượng người dùng lớn ngay từ đầu.

Về chi phí, nhóm cần ưu tiên các gói dịch vụ miễn phí hoặc mức sử dụng thấp trong thời gian phát triển nếu điều kiện sử dụng đáp ứng yêu cầu kỹ thuật. Tuy nhiên, không nên mặc định mọi dịch vụ đều miễn phí hoặc có đủ dung lượng cho toàn bộ dự án. Trước khi triển khai, nhóm cần kiểm tra chính sách hiện hành của nhà cung cấp đối với lưu trữ, băng thông, cơ sở dữ liệu, API trí tuệ nhân tạo và thời hạn sử dụng tài nguyên. Nếu cần trả phí, nhóm phải thống nhất giới hạn chi tiêu và phân công người quản lý tài nguyên để tránh phát sinh chi phí ngoài dự kiến.

Tóm lại, phương án phần cứng được đề xuất hướng đến việc tận dụng thiết bị Android và máy tính cá nhân sẵn có, kết hợp hạ tầng máy chủ và lưu trữ đám mây để đáp ứng yêu cầu của hệ thống. Các tác vụ tính toán chuyên sâu được ưu tiên chuyển sang dịch vụ phù hợp thay vì yêu cầu mỗi thiết bị người dùng phải có cấu hình cao. Phương án này giúp giảm chi phí đầu tư ban đầu, thuận lợi cho quá trình phát triển theo nhóm và vẫn tạo điều kiện để mở rộng tài nguyên khi hệ thống cần xử lý nhiều hình ảnh hoặc phục vụ nhiều người dùng hơn.

## 4. Kế hoạch phát triển

Nhóm lên kế hoạch thực hiện đồ án theo các giai đoạn dưới đây. Trong quá trình làm, thời gian và công việc có thể được điều chỉnh cho phù hợp với tiến độ thực tế.

### 4.1. Phân tích yêu cầu

Trước khi bắt đầu thiết kế, nhóm cần làm rõ người dùng sẽ sử dụng ứng dụng trong những tình huống nào và hệ thống cần đáp ứng những gì. Nhóm dự định tham khảo cách Google Photos tổ chức, tìm kiếm và quản lý ảnh, sau đó thảo luận để chọn ra những chức năng phù hợp với quy mô đồ án.

Từ đó, nhóm sẽ xác định yêu cầu chức năng, phi chức năng. Ngoài những thao tác như đăng ký, đăng nhập, tải ảnh lên và quản lý album, phần phân tích sẽ tập trung làm rõ cách người dùng tìm ảnh bằng ngôn ngữ tự nhiên và yêu cầu tác nhân thông minh hỗ trợ quản lý kho ảnh. Các vấn đề về bảo mật, quyền truy cập và giới hạn dung lượng cũng cần được xác định ngay từ đầu để tránh thiếu sót khi triển khai.

Sau khi thống nhất phạm vi, nhóm sẽ viết User Stories, xây dựng sơ đồ và đặc tả Use Case, đồng thời phác thảo giao diện cho những luồng sử dụng chính. Các thành viên sẽ cùng xem lại tài liệu để điều chỉnh những yêu cầu còn mơ hồ hoặc chưa hợp lý.

Những nội dung trên sẽ được tổng hợp trong tài liệu Phân tích yêu cầu, gồm các bên liên quan, yêu cầu chức năng và phi chức năng, sơ đồ và đặc tả Use Case cùng bản phác thảo giao diện.

| STT | Công việc | Bắt đầu dự kiến | Kết thúc dự kiến | Thành phẩm dự kiến |
|---|---|---|---|---|
| 1 | Thống nhất phạm vi và các chức năng chính | 26/10/2026 | 27/10/2026 | Phạm vi và danh sách chức năng |
| 2 | Mô tả bài toán, xác định các bên liên quan và yêu cầu chức năng, phi chức năng | 27/10/2026 | 29/10/2026 | Mô tả bài toán, danh sách các bên liên quan và yêu cầu |
| 3 | Vẽ sơ đồ và viết đặc tả các Use Case chính | 31/10/2026 | 1/11/2026 | Sơ đồ và đặc tả Use Case |
| 4 | Phác thảo giao diện các màn hình chính | 2/11/2026 | 4/11/2026 | Bản phác thảo giao diện |
| 5 | Rà soát, chỉnh sửa và tổng hợp tài liệu | 5/11/2026 | 6/11/2026 | Tài liệu phân tích yêu cầu |

### 4.2. Thiết kế phần mềm

Từ các yêu cầu đã xác định, nhóm sẽ xây dựng phương án thiết kế cho hệ thống. Trước hết là làm rõ các thành phần chính và cách ứng dụng Android trao đổi dữ liệu với hệ thống lưu trữ đám mây cũng như tác nhân thông minh.

Nhóm cũng sẽ thiết kế cấu trúc dữ liệu để quản lý tài khoản, hình ảnh, album và dung lượng lưu trữ. Với những chức năng quan trọng, nhóm cần mô tả rõ các bước xử lý thay vì chỉ liệt kê tên chức năng. Chẳng hạn, khi người dùng tải một ảnh lên, hệ thống cần lưu ảnh và ghi nhận thông tin phục vụ tìm kiếm. Khi người dùng yêu cầu tác nhân tạo hoặc thay đổi album, hệ thống phải cho họ xem nội dung dự kiến thay đổi trước khi xác nhận thực hiện. Việc kiểm tra quyền truy cập cũng phải được tính đến trong những luồng xử lý này.

Dựa trên các bản phác thảo giao diện đã xây dựng ở giai đoạn phân tích yêu cầu, nhóm sẽ tiếp tục thiết kế chi tiết những màn hình chính như thư viện ảnh, tìm kiếm và hội thoại với tác nhân thông minh. Ngoài việc bố trí các thành phần trên từng màn hình, nhóm cũng cần xác định cách người dùng chuyển giữa các màn hình, xem kết quả tìm kiếm và xác nhận những thao tác do tác nhân đề xuất. Những nội dung này sẽ giúp nhóm thống nhất cách người dùng tương tác với ứng dụng trước khi bắt đầu lập trình.

Các thiết kế sẽ được tổng hợp trong tài liệu Thiết kế phần mềm, bao gồm kiến trúc hệ thống, thiết kế dữ liệu, các luồng xử lý chính và giao diện ứng dụng.

| STT | Công việc | Bắt đầu dự kiến | Kết thúc dự kiến | Thành phẩm dự kiến |
|---|---|---|---|---|
| 1 | Xác định các thực thể chính và quan hệ giữa chúng | 06/11/2026 | 07/11/2026 | Mô hình quan niệm |
| 2 | Thiết kế các thành phần của hệ thống và cách kết nối | 05/11/2026 | 09/11/2026 | Sơ đồ phân rã hệ thống và mô tả kiến trúc |
| 3 | Thiết kế cấu trúc lưu trữ tài khoản, ảnh, album và dữ liệu liên quan | 05/11/2026 | 09/11/2026 | Sơ đồ và đặc tả dữ liệu |
| 4 | Thiết kế giao diện và các luồng xử lý chính | 08/11/2026 | 12/11/2026 | Bản thiết kế giao diện và mô tả luồng xử lý |
| 5 | Rà soát và tổng hợp tài liệu thiết kế | 13/11/2026 | 15/11/2026 | Tài liệu thiết kế phần mềm |

### 4.3. Cài đặt phần mềm

Ở giai đoạn cài đặt, nhóm dự kiến chia công việc theo từng nhóm chức năng để có thể lập trình và chạy thử từng phần trước khi tích hợp. Những chức năng nền tảng của ứng dụng Android như đăng ký, đăng nhập, tải ảnh lên đám mây, xem ảnh và quản lý album sẽ được triển khai trước. Khi xây dựng chức năng tải ảnh, nhóm sẽ kết hợp kiểm tra giới hạn dung lượng của tài khoản. Các thao tác trên dữ liệu hình ảnh và album cũng cần được kiểm soát quyền truy cập phù hợp.

Khi các thao tác lưu trữ và quản lý ảnh đã có thể hoạt động, nhóm sẽ phát triển chức năng tìm kiếm bằng ngôn ngữ tự nhiên và kết nối tác nhân thông minh với những chức năng mà hệ thống hỗ trợ. Nhóm đặc biệt chú ý đến trường hợp yêu cầu của người dùng chưa rõ ràng hoặc có nhiều bước. Với các lệnh có thể làm thay đổi dữ liệu, tác nhân cần đưa ra nội dung thay đổi dự kiến và chờ người dùng xác nhận, thay vì tự thực hiện ngay.

Mã nguồn được quản lý trên GitHub để các thành viên có thể theo dõi phần việc của nhau và phối hợp khi tích hợp. Trong quá trình lập trình, mỗi chức năng sẽ được chạy thử và sửa những vấn đề phát hiện được, tránh để đến cuối mới kiểm tra toàn bộ hệ thống.

Sản phẩm của giai đoạn này là mã nguồn và một phiên bản ứng dụng Android chạy thử được, với các chức năng nằm trong phạm vi mà nhóm đã thống nhất.

| STT | Công việc | Bắt đầu dự kiến | Kết thúc dự kiến | Thành phẩm dự kiến |
|---|---|---|---|---|
| 1 | Thiết lập môi trường và cấu trúc mã nguồn | 09/11/2026 | 11/11/2026 | Môi trường phát triển và khung ứng dụng |
| 2 | Cài đặt đăng ký, đăng nhập, đăng xuất và kiểm tra quyền truy cập | 11/11/2026 | 16/11/2026 | Chức năng tài khoản và phân quyền |
| 3 | Cài đặt tải ảnh, xem ảnh, quản lý album và kiểm tra dung lượng | 16/11/2026 | 23/11/2026 | Chức năng lưu trữ và quản lý thư viện ảnh |
| 4 | Xử lý ảnh phục vụ tìm kiếm và cài đặt truy vấn hình ảnh | 20/11/2026 | 27/11/2026 | Chức năng tìm kiếm ảnh |
| 5 | Tích hợp tác nhân, hội thoại và xác nhận trước khi thay đổi dữ liệu | 23/11/2026 | 02/12/2026 | Chức năng tương tác với tác nhân thông minh |
| 6 | Tích hợp các phần, chạy thử và sửa lỗi | 28/11/2026 | 06/12/2026 | Bản ứng dụng có các chức năng chính hoạt động cùng nhau |

### 4.4. Kiểm thử phần mềm

Nhóm sẽ dựa vào tài liệu yêu cầu để xây dựng các trường hợp kiểm thử, xác định kết quả mong đợi rồi đối chiếu với kết quả thực tế. Việc kiểm thử không chỉ nhằm xem từng chức năng có hoạt động hay không mà còn kiểm tra những tình huống người dùng có thể gặp trong quá trình sử dụng.

Với các chức năng cơ bản, nhóm sẽ thử đăng ký, đăng nhập, tải và xem ảnh, quản lý album, cũng như các trường hợp dung lượng lưu trữ không còn đủ. Nhóm cũng sẽ kiểm tra các yêu cầu về bảo mật và phân quyền, đặc biệt là việc ngăn người dùng truy cập, đổi tên hoặc xóa hình ảnh và album thuộc tài khoản khác.

Riêng phần tìm kiếm bằng ngôn ngữ tự nhiên, nhóm dự kiến xây dựng một bộ dữ liệu kiểm thử gồm tập hợp hình ảnh, các câu truy vấn bằng văn bản và danh sách ảnh phù hợp được xác định trước cho từng truy vấn. Nhóm sẽ so sánh những hình ảnh hệ thống trả về với danh sách tham chiếu, đồng thời kiểm tra cả trường hợp truy vấn không có hình ảnh phù hợp để đánh giá khả năng tìm kiếm.

Đối với tác nhân thông minh, nhóm sẽ tập trung kiểm tra những yêu cầu gồm nhiều bước, yêu cầu thiếu thông tin và các thao tác có thể làm thay đổi dữ liệu. Nhóm sẽ kiểm tra xem tác nhân có hỏi lại khi cần và có chờ xác nhận của người dùng trước khi thực hiện thao tác hay không.

Sau khi kiểm tra từng phần, nhóm sẽ thử các luồng sử dụng hoàn chỉnh để tìm lỗi xảy ra khi những chức năng kết hợp với nhau. Các lỗi được ghi lại, sửa và kiểm tra lại. Kết quả kiểm thử sẽ được tổng hợp thành tài liệu gồm các trường hợp đã thử, kết quả thực hiện và những vấn đề đã xử lý, đồng thời làm cơ sở để hoàn thiện ứng dụng trước khi trình diễn.

| STT | Công việc | Bắt đầu dự kiến | Kết thúc dự kiến | Thành phẩm dự kiến |
|---|---|---|---|---|
| 1 | Lập kế hoạch kiểm thử, chuẩn bị ảnh mẫu và các câu truy vấn | 16/11/2026 | 19/11/2026 | Kế hoạch và dữ liệu kiểm thử |
| 2 | Viết test case cho các chức năng chính | 18/11/2026 | 24/11/2026 | Danh sách và đặc tả test case |
| 3 | Kiểm thử các chức năng đã hoàn thành, ghi nhận lỗi | 20/11/2026 | 28/11/2026 | Kết quả kiểm thử và danh sách lỗi |
| 4 | Rà soát và tổng hợp tài liệu kiểm thử | 27/11/2026 | 29/11/2026 | Tài liệu kiểm thử (Template3) |
| 5 | Kiểm thử các luồng hoàn chỉnh, bổ sung kiểm thử tìm kiếm và tác nhân | 30/11/2026 | 06/12/2026 | Kết quả kiểm thử tích hợp được cập nhật |
| 6 | Sửa lỗi và kiểm tra lại trước khi bàn giao | 07/12/2026 | 10/12/2026 | Bản ứng dụng đã xử lý các lỗi được phát hiện |

### 4.5. Triển khai, bảo trì

Mục tiêu của giai đoạn này là chuẩn bị một phiên bản ứng dụng đủ ổn định để cài đặt và trình diễn các chức năng đã xây dựng. Nhóm sẽ chạy ứng dụng trên thiết bị Android hoặc máy giả lập, kiểm tra kết nối tới hệ thống lưu trữ và các thành phần cần thiết trước khi trình bày sản phẩm.

Để buổi trình diễn dễ theo dõi, nhóm sẽ chuẩn bị sẵn dữ liệu ảnh mẫu và một số tình huống sử dụng tiêu biểu. Ví dụ, người dùng tải ảnh lên, tìm ảnh bằng một câu mô tả, sau đó yêu cầu tác nhân chọn ảnh và tạo album. Qua những tình huống này, nhóm có thể giới thiệu cả chức năng lưu trữ thông thường lẫn phần tương tác bằng ngôn ngữ tự nhiên.

Sau khi triển khai ứng dụng vào môi trường chạy thử, nhóm sẽ tiếp tục theo dõi những vấn đề phát sinh trong quá trình sử dụng, đặc biệt là các lỗi liên quan đến cấu hình, kết nối và khả năng hoạt động trên thiết bị Android. Những điều chỉnh cần thiết sẽ được cập nhật vào phiên bản ứng dụng trước khi bàn giao. Nhóm cũng sẽ hoàn thiện tài liệu hướng dẫn cài đặt và sử dụng dựa trên phiên bản cuối cùng.

Khi kết thúc giai đoạn này, nhóm dự kiến bàn giao mã nguồn, tài liệu hướng dẫn và phiên bản ứng dụng Android có thể cài đặt, trình diễn các chức năng đã hoàn thành.

| STT | Công việc | Bắt đầu dự kiến | Kết thúc dự kiến | Thành phẩm dự kiến |
|---|---|---|---|---|
| 1 | Cấu hình môi trường chạy và cài đặt ứng dụng trên thiết bị Android | 07/12/2026 | 09/12/2026 | Môi trường chạy và bản cài ứng dụng |
| 2 | Kiểm tra hoạt động sau triển khai, xử lý lỗi cấu hình và kết nối | 09/12/2026 | 11/12/2026 | Bản ứng dụng chạy được trên môi trường demo |
| 3 | Chuẩn bị ảnh minh họa và các tình huống thuyết trình | 10/12/2026 | 11/12/2026 | Dữ liệu và kịch bản demo |
| 4 | Hoàn thiện hướng dẫn cài đặt, sử dụng và cập nhật báo cáo | 10/12/2026 | 12/12/2026 | Tài liệu hướng dẫn và báo cáo được cập nhật |
| 5 | Chạy thử lần cuối, kiểm tra và đóng gói bài nộp | 12/12/2026 | 13/12/2026 | Mã nguồn, bản cài ứng dụng và tài liệu bàn giao |

## 5. Kế hoạch nhân sự & chi phí
### 5.1. Phân công nhân sự

Nhóm có 4 thành viên, dự kiến phân công theo các nhóm chức năng dưới đây. Mỗi người thực hiện phần việc của mình từ phân tích yêu cầu, thiết kế đến lập trình, kiểm thử và cập nhật báo cáo. Các thành viên cùng trao đổi khi tích hợp và hỗ trợ nhau nếu có phần việc khó hoặc mất nhiều thời gian.

| Thành viên | Chức năng phụ trách chính | Phần việc phối hợp |
|---|---|---|
| Cương | Đăng ký, đăng nhập, đăng xuất, kiểm tra quyền truy cập và hiển thị dung lượng tài khoản | Hỗ trợ Huy kiểm tra quyền và hạn mức, hỗ trợ Phúc kiểm tra và thực hiện các thao tác đã được người dùng xác nhận |
| Huy | Tải ảnh, xem ảnh, đổi tên, xóa ảnh và cập nhật dung lượng | 	Phối hợp với Cương xây dựng bước xử lý thông tin ảnh và cập nhật trạng thái phục vụ tìm kiếm |
| Quân | Xử lý thông tin ảnh, tìm kiếm theo mô tả, lọc và hiển thị kết quả | Phối hợp với Phúc để tác nhân gọi chức năng tìm kiếm |
| Phúc | Quản lý album và tương tác với tác nhân, gồm hỏi lại, đề xuất thao tác và chờ xác nhận | Phối hợp với Quân, Huy và Cương để kết nối tác nhân với các chức năng đã có |

Mỗi thành viên phụ trách cả giao diện Android và phần xử lý liên quan đến chức năng của mình. Những phần dùng chung như kết nối Backend, cấu trúc dữ liệu và cấu hình môi trường sẽ được cả nhóm thống nhất và chia thành các đầu việc cụ thể.

| Công đoạn | Công việc của mỗi thành viên |
|---|---|
| Phân tích yêu cầu | Viết yêu cầu chức năng, User Stories và đặc tả Use Case cho phần phụ trách, cùng góp ý yêu cầu phi chức năng |
| Thiết kế | Tham gia thiết kế giao diện, dữ liệu và luồng xử lý của phần phụ trách |
| Cài đặt | Trực tiếp viết code giao diện và phần xử lý liên quan, phối hợp tích hợp với các chức năng khác |
| Kiểm thử | Viết và chạy test case cho phần phụ trách, kiểm thử chéo phần của thành viên khác |
| Viết báo cáo | Viết và cập nhật nội dung phân tích, thiết kế, kiểm thử và hướng dẫn liên quan đến phần đã làm |


Nhóm dự kiến sử dụng Jira để phân công và theo dõi công việc, GitHub để quản lý mã nguồn và tài liệu. Mỗi thành viên trực tiếp commit phần mình làm và cập nhật tiến độ trên Jira. Trước khi tích hợp, các thành viên sẽ kiểm tra những thay đổi liên quan và trao đổi để xử lý các vấn đề phát sinh.

### 5.2. Chi phí dự kiến
Nhóm tận dụng máy tính cá nhân, thiết bị Android sẵn có và các công cụ miễn phí để thực hiện đồ án. Trong phạm vi môn học, nhóm không tính chi phí nhân công và cố gắng không phát sinh chi phí mua thiết bị hoặc dịch vụ.

Đối với máy chủ, cơ sở dữ liệu, lưu trữ ảnh và các dịch vụ AI, nhóm ưu tiên các phương án miễn phí. Dữ liệu thử nghiệm và số lượt sử dụng sẽ được giới hạn phù hợp với tài nguyên hiện có. Nếu cần sử dụng dịch vụ trả phí, cả nhóm sẽ trao đổi và thống nhất trước.
