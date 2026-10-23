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

Trong giai đoạn phân tích yêu cầu, nhóm sẽ tham khảo cách Google Photos tổ chức và quản lý hình ảnh, sau đó cùng thảo luận để lựa chọn những chức năng phù hợp với mục tiêu của đề tài.

Từ đó, nhóm sẽ xác định đối tượng sử dụng và các yêu cầu chức năng, phi chức năng của hệ thống. Nội dung phân tích tập trung vào quản lý tài khoản, lưu trữ hình ảnh trên đám mây, tìm kiếm hình ảnh bằng ngôn ngữ tự nhiên và quản lý hình ảnh thông qua tác nhân thông minh. Bên cạnh đó, nhóm cũng xem xét các yêu cầu về bảo mật, quyền truy cập và giới hạn dung lượng lưu trữ.

Sau khi xác định được các yêu cầu, nhóm sẽ xây dựng User Stories, sơ đồ và đặc tả Use Case, đồng thời thiết kế bản mẫu giao diện để hình dung rõ hơn cách người dùng tương tác với ứng dụng. Các thành viên sẽ cùng xem xét, góp ý và điều chỉnh những nội dung chưa phù hợp trước khi chuyển sang giai đoạn thiết kế phần mềm.

Kết quả của giai đoạn này là tài liệu Phân tích yêu cầu (Template1), trong đó trình bày các bên liên quan, yêu cầu chức năng và phi chức năng, sơ đồ và đặc tả Use Case cùng bản mẫu giao diện của hệ thống. Nhóm dự kiến hoàn thành tài liệu theo hạn nộp ngày 14/11/2026 của môn học.

### 4.2. Thiết kế phần mềm

Sau khi hoàn thành giai đoạn phân tích yêu cầu, nhóm sẽ tiến hành thiết kế phần mềm dựa trên các chức năng và yêu cầu đã xác định. Trong giai đoạn này, nhóm tập trung xây dựng kiến trúc hệ thống, xác định các thành phần chính và cách chúng tương tác với nhau.

Nhóm sẽ thiết kế cấu trúc dữ liệu phục vụ việc quản lý tài khoản, hình ảnh và album, đồng thời xác định cách trao đổi dữ liệu giữa ứng dụng Android, hệ thống lưu trữ đám mây và tác nhân thông minh. Các luồng xử lý quan trọng như tải ảnh lên, tìm kiếm hình ảnh bằng ngôn ngữ tự nhiên và thực hiện thao tác quản lý thông qua tác nhân cũng sẽ được mô tả rõ hơn. Đối với những thao tác làm thay đổi dữ liệu, thiết kế cần thể hiện bước xác nhận của người dùng trước khi thực hiện.

Bên cạnh đó, nhóm sẽ hoàn thiện thiết kế giao diện dựa trên bản mẫu đã xây dựng ở giai đoạn phân tích yêu cầu. Các màn hình và cách điều hướng trong ứng dụng sẽ được xem xét để người dùng có thể sử dụng các chức năng một cách thuận tiện.

Kết quả của giai đoạn này là tài liệu Thiết kế phần mềm (Template2), bao gồm kiến trúc hệ thống, thiết kế dữ liệu, các thành phần xử lý và giao diện ứng dụng. Nhóm dự kiến hoàn thành tài liệu theo hạn nộp ngày 28/11/2026 của môn học.

### 4.3. Cài đặt phần mềm

Dựa trên tài liệu phân tích yêu cầu và thiết kế phần mềm, nhóm sẽ tiến hành lập trình các chức năng của hệ thống. Công việc được chia thành những phần nhỏ để các thành viên có thể phát triển và kiểm tra từng chức năng trước khi tích hợp.

Nhóm dự kiến xây dựng các chức năng cơ bản của ứng dụng Android như đăng ký, đăng nhập, quản lý tài khoản, tải ảnh lên hệ thống lưu trữ đám mây, xem ảnh và quản lý album. Đồng thời, nhóm sẽ triển khai việc kiểm tra quyền truy cập và giới hạn dung lượng lưu trữ của từng tài khoản.

Tiếp theo, nhóm sẽ phát triển chức năng tìm kiếm hình ảnh bằng ngôn ngữ tự nhiên và tích hợp tác nhân thông minh để hỗ trợ người dùng quản lý hình ảnh, album thông qua hội thoại. Đối với những thao tác làm thay đổi dữ liệu, hệ thống cần hiển thị nội dung thay đổi dự kiến và chỉ thực hiện sau khi người dùng xác nhận.

Trong quá trình phát triển, nhóm sử dụng GitHub để quản lý mã nguồn và phối hợp công việc giữa các thành viên. Các chức năng sau khi hoàn thành sẽ được tích hợp và kiểm tra để phát hiện những vấn đề phát sinh trước khi chuyển sang giai đoạn kiểm thử.

Kết quả của giai đoạn này là mã nguồn hệ thống và phiên bản ứng dụng Android có thể chạy thử với các chức năng được triển khai theo phạm vi mà nhóm đã thống nhất.

### 4.4. Kiểm thử phần mềm

Sau khi các chức năng chính được triển khai, nhóm sẽ tiến hành kiểm thử để đánh giá khả năng hoạt động của hệ thống và phát hiện những lỗi còn tồn tại. Nhóm sẽ xây dựng các trường hợp kiểm thử dựa trên tài liệu yêu cầu và thiết kế, sau đó so sánh kết quả thực tế với kết quả mong đợi.

Trước tiên, nhóm sẽ kiểm tra các chức năng cơ bản như đăng ký, đăng nhập, tải ảnh lên, xem ảnh, quản lý album và giới hạn dung lượng lưu trữ. Các trường hợp liên quan đến bảo mật và quyền truy cập cũng sẽ được kiểm tra để đảm bảo người dùng chỉ có thể thao tác trên dữ liệu thuộc tài khoản của mình.

Đối với chức năng tìm kiếm hình ảnh bằng ngôn ngữ tự nhiên, nhóm dự kiến chuẩn bị một tập hình ảnh và các câu truy vấn mẫu để đánh giá mức độ phù hợp của kết quả tìm kiếm. Với tác nhân thông minh, nhóm sẽ kiểm tra khả năng xử lý yêu cầu của người dùng, đặc biệt là những yêu cầu gồm nhiều bước, yêu cầu chưa rõ ràng và các thao tác cần xác nhận trước khi thay đổi dữ liệu.

Sau đó, nhóm sẽ kiểm thử các chức năng khi được tích hợp với nhau để phát hiện những lỗi phát sinh trong quá trình sử dụng. Các lỗi được ghi nhận và sửa chữa, sau đó kiểm thử lại để đảm bảo hệ thống hoạt động đúng yêu cầu.

Kết quả của giai đoạn này là tài liệu kiểm thử phần mềm, bao gồm các trường hợp kiểm thử, kết quả thực hiện và những lỗi đã được phát hiện, xử lý. Nhóm cũng sẽ hoàn thiện phiên bản ứng dụng sau kiểm thử để chuẩn bị cho giai đoạn triển khai và trình diễn sản phẩm.

### 4.5. Triển khai, bảo trì

Sau khi hoàn thành quá trình cài đặt và kiểm thử, nhóm sẽ chuẩn bị phiên bản ứng dụng để triển khai và trình diễn sản phẩm. Ứng dụng Android sẽ được cài đặt trên thiết bị hoặc máy giả lập, đồng thời kết nối với các thành phần cần thiết của hệ thống để thực hiện những chức năng đã xây dựng.

Nhóm sẽ kiểm tra lại cấu hình, kết nối mạng và khả năng truy cập dữ liệu để đảm bảo ứng dụng hoạt động trong môi trường trình diễn. Bên cạnh đó, nhóm cũng chuẩn bị dữ liệu mẫu và các tình huống sử dụng để giới thiệu những chức năng chính như lưu trữ hình ảnh, tìm kiếm bằng ngôn ngữ tự nhiên và quản lý hình ảnh thông qua tác nhân thông minh.

Trong quá trình chạy thử và trình diễn, nếu phát hiện lỗi hoặc những chức năng hoạt động chưa đúng yêu cầu, nhóm sẽ ghi nhận và tiến hành sửa chữa. Các thay đổi sau đó được kiểm tra lại để hạn chế ảnh hưởng đến những chức năng đã hoàn thành. Nhóm cũng sẽ cập nhật tài liệu hướng dẫn cài đặt và sử dụng khi có những thay đổi cần thiết.

Kết quả của giai đoạn này là phiên bản ứng dụng có thể chạy và trình diễn các chức năng đã hoàn thành, đi kèm mã nguồn và tài liệu hướng dẫn cài đặt, sử dụng. Nhóm sẽ tiếp tục sửa các lỗi được phát hiện trong phạm vi thời gian thực hiện đồ án.

## 5. Kế hoạch nhân sự & chi phí

Nhóm thực hiện đề tài gồm 4 thành viên. Trong quá trình phát triển, công việc sẽ được phân chia dựa trên các chức năng của hệ thống và khả năng của từng thành viên. Mỗi thành viên đều tham gia vào các giai đoạn phân tích yêu cầu, thiết kế, lập trình và kiểm thử phần mềm. Nhóm sẽ thống nhất người phụ trách chính cho từng phần việc và điều chỉnh cách phân công khi cần thiết.

Nhóm sử dụng GitHub để quản lý mã nguồn và tài liệu, đồng thời theo dõi quá trình đóng góp của từng thành viên. Các công việc sau khi hoàn thành sẽ được thành viên khác xem xét và góp ý trước khi tích hợp vào phiên bản chung. Nhóm cũng sẽ trao đổi thường xuyên về tiến độ và những khó khăn gặp phải để phối hợp giải quyết.

Về nguồn lực thực hiện, các thành viên dự kiến sử dụng máy tính cá nhân và những công cụ hỗ trợ phát triển phần mềm phù hợp với công nghệ được lựa chọn. Do đây là đồ án môn học, nhóm không tính chi phí nhân công và sẽ ưu tiên sử dụng các công cụ miễn phí khi có thể.

Chi phí có thể phát sinh chủ yếu từ việc lưu trữ hình ảnh trên đám mây và sử dụng các dịch vụ AI phục vụ tìm kiếm hình ảnh cũng như xử lý yêu cầu bằng ngôn ngữ tự nhiên. Nhóm dự kiến ưu tiên những gói miễn phí hoặc có giới hạn sử dụng phù hợp với quy mô đồ án. Trong quá trình phát triển, nhóm sẽ theo dõi dung lượng lưu trữ và mức sử dụng dịch vụ để hạn chế chi phí phát sinh ngoài dự kiến.

Sau khi thống nhất kiến trúc hệ thống và các công nghệ sử dụng, nhóm sẽ xác định cụ thể những dịch vụ cần thiết và ước lượng chi phí dựa trên nhu cầu thực tế. Nếu cần sử dụng dịch vụ trả phí, các thành viên sẽ trao đổi và thống nhất mức chi trước khi triển khai.