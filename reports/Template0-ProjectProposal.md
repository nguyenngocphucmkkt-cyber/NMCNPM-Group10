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

### 3.2. Phần cứng

## 4. Kế hoạch phát triển

### 4.1. Phân tích yêu cầu

### 4.2. Thiết kế phần mềm

### 4.3. Cài đặt phần mềm

### 4.4. Kiểm thử phần mềm

### 4.5. Triển khai, bảo trì

## 5. Kế hoạch nhân sự & chi phí
