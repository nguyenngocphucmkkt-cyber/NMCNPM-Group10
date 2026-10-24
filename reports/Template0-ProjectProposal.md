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

Trước khi bắt đầu thiết kế, nhóm cần làm rõ người dùng sẽ sử dụng ứng dụng trong những tình huống nào và hệ thống cần đáp ứng những gì. Nhóm dự định tham khảo cách Google Photos tổ chức, tìm kiếm và quản lý ảnh, sau đó thảo luận để chọn ra những chức năng phù hợp với quy mô đồ án.

Từ đó, nhóm sẽ xác định yêu cầu chức năng, phi chức năng. Ngoài những thao tác như đăng ký, đăng nhập, tải ảnh lên và quản lý album, phần phân tích sẽ tập trung làm rõ cách người dùng tìm ảnh bằng ngôn ngữ tự nhiên và yêu cầu tác nhân thông minh hỗ trợ quản lý kho ảnh. Các vấn đề về bảo mật, quyền truy cập và giới hạn dung lượng cũng cần được xác định ngay từ đầu để tránh thiếu sót khi triển khai.

Sau khi thống nhất phạm vi, nhóm sẽ viết User Stories, xây dựng sơ đồ và đặc tả Use Case, đồng thời phác thảo giao diện cho những luồng sử dụng chính. Các thành viên sẽ cùng xem lại tài liệu để điều chỉnh những yêu cầu còn mơ hồ hoặc chưa hợp lý.

Những nội dung trên sẽ được tổng hợp trong tài liệu Phân tích yêu cầu (Template1), gồm các bên liên quan, yêu cầu chức năng và phi chức năng, sơ đồ và đặc tả Use Case cùng bản phác thảo giao diện.

### 4.2. Thiết kế phần mềm

Từ các yêu cầu đã xác định, nhóm sẽ xây dựng phương án thiết kế cho hệ thống. Trước hết là làm rõ các thành phần chính và cách ứng dụng Android trao đổi dữ liệu với hệ thống lưu trữ đám mây cũng như tác nhân thông minh.

Nhóm cũng sẽ thiết kế cấu trúc dữ liệu để quản lý tài khoản, hình ảnh, album và dung lượng lưu trữ. Với những chức năng quan trọng, nhóm cần mô tả rõ các bước xử lý thay vì chỉ liệt kê tên chức năng. Chẳng hạn, khi người dùng tải một ảnh lên, hệ thống cần lưu ảnh và ghi nhận thông tin phục vụ tìm kiếm. Khi người dùng yêu cầu tác nhân tạo hoặc thay đổi album, hệ thống phải cho họ xem nội dung dự kiến thay đổi trước khi xác nhận thực hiện. Việc kiểm tra quyền truy cập cũng phải được tính đến trong những luồng xử lý này.

Dựa trên các bản phác thảo giao diện đã xây dựng ở giai đoạn phân tích yêu cầu, nhóm sẽ tiếp tục thiết kế chi tiết những màn hình chính như thư viện ảnh, tìm kiếm và hội thoại với tác nhân thông minh. Ngoài việc bố trí các thành phần trên từng màn hình, nhóm cũng cần xác định cách người dùng chuyển giữa các màn hình, xem kết quả tìm kiếm và xác nhận những thao tác do tác nhân đề xuất. Những nội dung này sẽ giúp nhóm thống nhất cách người dùng tương tác với ứng dụng trước khi bắt đầu lập trình.

Các thiết kế sẽ được tổng hợp trong tài liệu Thiết kế phần mềm (Template2), bao gồm kiến trúc hệ thống, thiết kế dữ liệu, các luồng xử lý chính và giao diện ứng dụng.

### 4.3. Cài đặt phần mềm

Ở giai đoạn cài đặt, nhóm dự kiến chia công việc theo từng nhóm chức năng để có thể lập trình và chạy thử từng phần trước khi tích hợp. Những chức năng nền tảng của ứng dụng Android như đăng ký, đăng nhập, tải ảnh lên đám mây, xem ảnh và quản lý album sẽ được triển khai trước. Khi xây dựng chức năng tải ảnh, nhóm sẽ kết hợp kiểm tra giới hạn dung lượng của tài khoản. Các thao tác trên dữ liệu hình ảnh và album cũng cần được kiểm soát quyền truy cập phù hợp.

Khi các thao tác lưu trữ và quản lý ảnh đã có thể hoạt động, nhóm sẽ phát triển chức năng tìm kiếm bằng ngôn ngữ tự nhiên và kết nối tác nhân thông minh với những chức năng mà hệ thống hỗ trợ. Nhóm đặc biệt chú ý đến trường hợp yêu cầu của người dùng chưa rõ ràng hoặc có nhiều bước. Với các lệnh có thể làm thay đổi dữ liệu, tác nhân cần đưa ra nội dung thay đổi dự kiến và chờ người dùng xác nhận, thay vì tự thực hiện ngay.

Mã nguồn được quản lý trên GitHub để các thành viên có thể theo dõi phần việc của nhau và phối hợp khi tích hợp. Trong quá trình lập trình, mỗi chức năng sẽ được chạy thử và sửa những vấn đề phát hiện được, tránh để đến cuối mới kiểm tra toàn bộ hệ thống.

Sản phẩm của giai đoạn này là mã nguồn và một phiên bản ứng dụng Android chạy thử được, với các chức năng nằm trong phạm vi mà nhóm đã thống nhất.

### 4.4. Kiểm thử phần mềm

Nhóm sẽ dựa vào tài liệu yêu cầu để xây dựng các trường hợp kiểm thử, xác định kết quả mong đợi rồi đối chiếu với kết quả thực tế. Việc kiểm thử không chỉ nhằm xem từng chức năng có hoạt động hay không mà còn kiểm tra những tình huống người dùng có thể gặp trong quá trình sử dụng.

Với các chức năng cơ bản, nhóm sẽ thử đăng ký, đăng nhập, tải và xem ảnh, quản lý album, cũng như các trường hợp dung lượng lưu trữ không còn đủ. Nhóm cũng sẽ kiểm tra các yêu cầu về bảo mật và phân quyền, đặc biệt là việc ngăn người dùng truy cập, đổi tên hoặc xóa hình ảnh và album thuộc tài khoản khác.

Riêng phần tìm kiếm bằng ngôn ngữ tự nhiên, nhóm dự kiến xây dựng một bộ dữ liệu kiểm thử gồm tập hợp hình ảnh, các câu truy vấn bằng văn bản và danh sách ảnh phù hợp được xác định trước cho từng truy vấn. Nhóm sẽ so sánh những hình ảnh hệ thống trả về với danh sách tham chiếu, đồng thời kiểm tra cả trường hợp truy vấn không có hình ảnh phù hợp để đánh giá khả năng tìm kiếm.

Đối với tác nhân thông minh, nhóm sẽ tập trung kiểm tra những yêu cầu gồm nhiều bước, yêu cầu thiếu thông tin và các thao tác có thể làm thay đổi dữ liệu. Nhóm sẽ kiểm tra xem tác nhân có hỏi lại khi cần và có chờ xác nhận của người dùng trước khi thực hiện thao tác hay không.

Sau khi kiểm tra từng phần, nhóm sẽ thử các luồng sử dụng hoàn chỉnh để tìm lỗi xảy ra khi những chức năng kết hợp với nhau. Các lỗi được ghi lại, sửa và kiểm tra lại. Kết quả kiểm thử sẽ được tổng hợp thành tài liệu gồm các trường hợp đã thử, kết quả thực hiện và những vấn đề đã xử lý, đồng thời làm cơ sở để hoàn thiện ứng dụng trước khi trình diễn.

### 4.5. Triển khai, bảo trì

Mục tiêu của giai đoạn này là chuẩn bị một phiên bản ứng dụng đủ ổn định để cài đặt và trình diễn các chức năng đã xây dựng. Nhóm sẽ chạy ứng dụng trên thiết bị Android hoặc máy giả lập, kiểm tra kết nối tới hệ thống lưu trữ và các thành phần cần thiết trước khi trình bày sản phẩm.

Để buổi trình diễn dễ theo dõi, nhóm sẽ chuẩn bị sẵn dữ liệu ảnh mẫu và một số tình huống sử dụng tiêu biểu. Ví dụ, người dùng tải ảnh lên, tìm ảnh bằng một câu mô tả, sau đó yêu cầu tác nhân chọn ảnh và tạo album. Qua những tình huống này, nhóm có thể giới thiệu cả chức năng lưu trữ thông thường lẫn phần tương tác bằng ngôn ngữ tự nhiên.

Sau khi triển khai ứng dụng vào môi trường chạy thử, nhóm sẽ tiếp tục theo dõi những vấn đề phát sinh trong quá trình sử dụng, đặc biệt là các lỗi liên quan đến cấu hình, kết nối và khả năng hoạt động trên thiết bị Android. Những điều chỉnh cần thiết sẽ được cập nhật vào phiên bản ứng dụng trước khi bàn giao. Nhóm cũng sẽ hoàn thiện tài liệu hướng dẫn cài đặt và sử dụng dựa trên phiên bản cuối cùng.

Khi kết thúc giai đoạn này, nhóm dự kiến bàn giao mã nguồn, tài liệu hướng dẫn và phiên bản ứng dụng Android có thể cài đặt, trình diễn các chức năng đã hoàn thành.

## 5. Kế hoạch nhân sự & chi phí

Nhóm có 4 thành viên. Vì hệ thống gồm nhiều phần có liên quan đến nhau, nhóm dự kiến phân chia công việc theo các mảng chính như ứng dụng Android, quản lý tài khoản và lưu trữ ảnh, tìm kiếm hình ảnh và tích hợp tác nhân thông minh. Cách phân chia cụ thể sẽ được cả nhóm thống nhất dựa trên khả năng và khối lượng công việc của từng người. Mỗi thành viên sẽ có những phần việc phụ trách chính, đồng thời vẫn tham gia vào các giai đoạn phân tích yêu cầu, thiết kế, lập trình và kiểm thử. Việc phân chia công việc sẽ được nhóm điều chỉnh khi cần để đảm bảo các thành viên đều có đóng góp trong quá trình phát triển phần mềm.

Để thuận tiện cho việc phối hợp, nhóm dự kiến sử dụng Jira để phân chia công việc, xác định người phụ trách và theo dõi tiến độ thực hiện. GitHub được sử dụng để quản lý mã nguồn, tài liệu và lịch sử thay đổi. Trước khi tích hợp một phần chức năng vào phiên bản chung, các thành viên sẽ trao đổi và kiểm tra những thay đổi có liên quan. Nếu một phần việc gặp khó khăn hoặc ảnh hưởng đến tiến độ của phần khác, nhóm sẽ cùng xem xét để điều chỉnh cách thực hiện.

Về chi phí, nhóm sử dụng máy tính cá nhân và các công cụ phục vụ lập trình, quản lý mã nguồn. Vì đây là đồ án môn học, nhóm không tính chi phí nhân công và ưu tiên những công cụ miễn phí hoặc có gói sử dụng phù hợp với nhu cầu học tập.

Những khoản chi phí có thể phát sinh chủ yếu liên quan đến việc lưu trữ hình ảnh trên đám mây và sử dụng các dịch vụ AI để tìm kiếm, xử lý yêu cầu bằng ngôn ngữ tự nhiên. Với phần lưu trữ, nhóm cần tính đến số lượng ảnh thử nghiệm, tổng dung lượng dữ liệu và nhu cầu tải ảnh lên hoặc tải ảnh xuống. Đối với phần AI, chi phí có thể phụ thuộc vào số ảnh cần xử lý, số lượt tìm kiếm và số lần hệ thống gọi dịch vụ để thực hiện yêu cầu của người dùng.

Do nhóm chưa thống nhất công nghệ và nhà cung cấp dịch vụ nên hiện tại chưa có đủ thông tin để đưa ra dự toán cụ thể. Trong giai đoạn phát triển và thử nghiệm, nhóm dự kiến ưu tiên các gói dịch vụ miễn phí, sử dụng tập ảnh có quy mô phù hợp và kiểm soát số lượt gọi dịch vụ AI để hạn chế chi phí không cần thiết. Sau khi lựa chọn công nghệ, nhóm sẽ ước lượng nhu cầu sử dụng và đối chiếu với giới hạn miễn phí cũng như cách tính phí của từng dịch vụ. Nếu cần sử dụng dịch vụ trả phí, nhóm sẽ thống nhất mức chi trước khi triển khai.