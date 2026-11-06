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

Cùng với sự phổ biến của điện thoại thông minh, nhu cầu chụp ảnh, lưu trữ và quản lý hình ảnh cá nhân ngày càng gia tăng. Người dùng có thể lưu giữ hàng nghìn hình ảnh liên quan đến học tập, công việc, gia đình, du lịch và các hoạt động thường ngày. Những ứng dụng thư viện ảnh trên thiết bị di động hoặc dịch vụ lưu trữ đám mây như Google Photos đã hỗ trợ việc lưu trữ, đồng bộ và truy cập hình ảnh. Tuy nhiên, khi số lượng hình ảnh tăng lên, việc tìm kiếm và tổ chức dữ liệu vẫn có thể đòi hỏi nhiều thao tác thủ công.

Trong thực tế, người dùng thường không nhớ chính xác tên tệp, thời điểm chụp hoặc vị trí lưu trữ của hình ảnh cần tìm mà chỉ nhớ một số đặc điểm về nội dung. Chẳng hạn, người dùng muốn tìm lại hình ảnh chụp cùng một người bạn mặc áo len đỏ trong buổi nhận bằng khen, nhưng không nhớ hình ảnh được chụp vào ngày nào hoặc nằm trong album nào. Nếu chỉ dựa vào việc duyệt ảnh theo thời gian hoặc tìm kiếm bằng thông tin mô tả có sẵn, người dùng có thể phải kiểm tra nhiều hình ảnh trước khi tìm được kết quả mong muốn.

Bên cạnh việc truy vấn, các tác vụ quản lý một tập hợp lớn hình ảnh cũng gây bất tiện. Ví dụ, để tạo một album lưu giữ ảnh của chuyến du lịch, người dùng thường phải tự tìm kiếm, lựa chọn từng hình ảnh và thêm chúng vào album. Quá trình này có thể lặp lại khi người dùng muốn bổ sung, loại bỏ hoặc tổ chức lại hình ảnh theo những tiêu chí khác nhau.

Từ những vấn đề trên, nhóm đề xuất xây dựng Hệ thống lưu trữ hình ảnh tích hợp tác nhân thông minh phục vụ truy vấn dữ liệu. Hệ thống cung cấp môi trường lưu trữ và quản lý hình ảnh cá nhân trên đám mây thông qua ứng dụng Android, đồng thời cho phép người dùng sử dụng ngôn ngữ tự nhiên để tìm kiếm hình ảnh và yêu cầu thực hiện các tác vụ quản lý dữ liệu. Điểm khác biệt của giải pháp là khả năng kết hợp truy vấn nội dung hình ảnh với một tác nhân thông minh có thể tiếp nhận yêu cầu, sử dụng các chức năng sẵn có và phối hợp nhiều bước xử lý nhằm giảm số lượng thao tác thủ công.

### 2.2. Nghiệp vụ và phạm vi hệ thống

Đối tượng sử dụng chính của hệ thống là những cá nhân có nhu cầu lưu trữ, tìm kiếm và tổ chức hình ảnh. Người dùng cần đăng ký và đăng nhập tài khoản để sử dụng thư viện ảnh cá nhân. Mỗi tài khoản được cung cấp một không gian lưu trữ riêng, bao gồm các hình ảnh, album và thông tin dung lượng tương ứng. Hệ thống có trách nhiệm xác thực người dùng và bảo đảm rằng mỗi tài khoản chỉ có thể truy cập, tìm kiếm hoặc thay đổi dữ liệu thuộc quyền sở hữu của mình.

Dữ liệu được quản lý bao gồm thông tin tài khoản, tệp hình ảnh, siêu dữ liệu hình ảnh, album, quan hệ giữa hình ảnh và album, thông tin dung lượng lưu trữ và dữ liệu phục vụ truy vấn. Với mỗi hình ảnh, hệ thống ghi nhận những thông tin cần thiết như tên, dung lượng, thời điểm tải lên, thời gian chụp hoặc địa điểm nếu có. Thời gian chụp và thời gian tải lên được quản lý riêng biệt. Ngoài ra, mỗi hình ảnh có trạng thái xử lý để phân biệt giữa việc đã lưu trữ thành công và việc đã hoàn tất xử lý phục vụ tìm kiếm.

Quy trình nghiệp vụ lưu trữ bắt đầu khi người dùng lựa chọn hình ảnh từ thiết bị Android và yêu cầu tải lên. Hệ thống xác thực tài khoản, kiểm tra dung lượng lưu trữ còn lại và tiếp nhận hình ảnh nếu các điều kiện được đáp ứng. Sau khi hình ảnh được lưu trữ thành công, hệ thống ghi nhận siêu dữ liệu và tiến hành các bước xử lý cần thiết để phục vụ truy vấn nội dung. Người dùng có thể duyệt thư viện, xem chi tiết hình ảnh, đổi tên, xóa hình ảnh hoặc tổ chức hình ảnh vào các album. Hệ thống cũng hỗ trợ tạo, đổi tên và xóa album, thêm hoặc loại hình ảnh khỏi album mà không làm ảnh hưởng đến tệp ảnh gốc khi chỉ thay đổi cấu trúc album.

Đối với nghiệp vụ truy vấn, người dùng có thể tìm kiếm hình ảnh bằng mô tả ngôn ngữ tự nhiên, chẳng hạn nội dung xuất hiện trong ảnh, đặc điểm của người hoặc vật thể và bối cảnh liên quan. Truy vấn có thể kết hợp với các điều kiện lọc về thời gian chụp hoặc địa điểm khi có thông tin tương ứng. Hệ thống tìm kiếm trong phạm vi thư viện của tài khoản hiện tại, đánh giá mức độ phù hợp và trả về danh sách kết quả để người dùng xem xét. Những hình ảnh thiếu siêu dữ liệu cần thiết sẽ không được đưa vào kết quả của bộ lọc tương ứng, nhưng vẫn có thể được tìm kiếm theo nội dung khi không áp dụng bộ lọc đó.

Bên cạnh tìm kiếm trực tiếp, hệ thống tích hợp tác nhân thông minh cho phép người dùng giao nhiệm vụ cho tác nhân thông qua hội thoại. Tác nhân tiếp nhận và phân tích yêu cầu, xác định đối tượng và các điều kiện liên quan, sau đó phối hợp những chức năng truy vấn và quản lý dữ liệu đã được hệ thống hỗ trợ. Người dùng có thể bổ sung hoặc điều chỉnh yêu cầu qua nhiều lượt hội thoại. Khi yêu cầu còn mơ hồ hoặc thiếu thông tin cần thiết, tác nhân cần trao đổi để làm rõ trước khi tiếp tục.

Một quy trình tiêu biểu là yêu cầu: "Tạo album ảnh đi chơi Đà Lạt vào mùa xuân năm 2026". Tác nhân trước tiên tìm kiếm những hình ảnh phù hợp, sau đó đề xuất danh sách ảnh và tên album. Người dùng có thể kiểm tra, bổ sung hoặc loại bỏ các hình ảnh được đề xuất; ngoài ra có thể gửi yêu cầu thêm để tác nhân thực hiện bổ sung. Chỉ sau khi người dùng xác nhận, hệ thống mới thực hiện thao tác tạo album. Nguyên tắc xác nhận này được áp dụng đối với tất cả thao tác làm thay đổi dữ liệu thông qua tác nhân, trong khi các yêu cầu chỉ đọc hoặc tìm kiếm có thể được trả kết quả trực tiếp. Mọi thao tác đều phải tuân thủ quy định xác thực, phân quyền và giới hạn dung lượng của hệ thống.

Trong phạm vi đồ án, hệ thống tập trung vào bốn nhóm chức năng: quản lý tài khoản và quyền truy cập; lưu trữ và quản lý thư viện ảnh; truy vấn hình ảnh; và tương tác với tác nhân thông minh. Phần chỉnh sửa hình ảnh chỉ bao gồm thay đổi tên ảnh hoặc album, không triển khai các chức năng chỉnh sửa nội dung hình ảnh như cắt, ghép hoặc áp dụng bộ lọc hình ảnh. Các gói dung lượng chỉ phục vụ quản lý giới hạn lưu trữ, không triển khai thanh toán trực tuyến. Phiên bản hiện tại tập trung vào ứng dụng Android, chưa bao gồm ứng dụng dành riêng cho iOS hoặc nền tảng web.

### 2.3. Môi trường hoạt động

Hệ thống được xây dựng theo mô hình Client–Server, trong đó ứng dụng Android đóng vai trò giao diện tương tác chính của người dùng, còn các chức năng xử lý nghiệp vụ, quản lý dữ liệu và điều phối tác nhân thông minh được thực hiện ở phía máy chủ.

Về thiết bị đầu cuối, người dùng sử dụng điện thoại thông minh hoặc máy tính bảng chạy hệ điều hành Android, có khả năng truy cập thư viện ảnh cục bộ và kết nối Internet thông qua Wi-Fi hoặc mạng di động. Thiết bị cần đáp ứng khả năng cài đặt ứng dụng, hiển thị hình ảnh, nhập nội dung truy vấn và tương tác với hệ thống. Các chức năng lưu trữ, tìm kiếm và quản lý dữ liệu trên đám mây yêu cầu kết nối mạng. Phiên bản Android tối thiểu và cấu hình phần cứng chính thức sẽ được xác định sau khi lựa chọn công nghệ phát triển và kiểm thử ứng dụng.

Phía máy chủ cung cấp các API để ứng dụng Android gửi yêu cầu và nhận kết quả. Máy chủ chịu trách nhiệm xác thực người dùng, kiểm tra quyền truy cập và xử lý các nghiệp vụ lưu trữ, quản lý, tìm kiếm hình ảnh; đồng thời phối hợp với tác nhân thông minh để thực hiện yêu cầu bằng ngôn ngữ tự nhiên.

Tệp hình ảnh được lưu trữ trên hệ thống lưu trữ đám mây, trong khi cơ sở dữ liệu quản lý thông tin tài khoản, siêu dữ liệu hình ảnh, album và những quan hệ dữ liệu cần thiết. Thành phần xử lý hình ảnh thực hiện trích xuất thông tin và xây dựng dữ liệu phục vụ tìm kiếm. Tùy theo phương pháp truy vấn được lựa chọn, hệ thống có thể sử dụng thêm cơ chế lập chỉ mục hoặc lưu trữ biểu diễn đặc trưng hình ảnh.

Tác nhân thông minh được tích hợp vào quy trình xử lý phía máy chủ và có thể sử dụng mô hình trí tuệ nhân tạo được triển khai riêng hoặc dịch vụ của nhà cung cấp bên ngoài. Thành phần này không trực tiếp truy cập cơ sở dữ liệu hoặc kho lưu trữ bằng quyền không giới hạn mà phải sử dụng các chức năng được Backend cung cấp. Mọi giao tiếp giữa ứng dụng và máy chủ cần được thực hiện qua kết nối an toàn.

Trong quá trình phát triển và kiểm thử, nhóm sử dụng máy tính cá nhân, thiết bị Android thực tế hoặc máy giả lập. Các thành phần phía máy chủ có thể được triển khai cục bộ hoặc trên dịch vụ đám mây phù hợp. Khi trình diễn, hệ thống cần có môi trường triển khai thống nhất để ứng dụng Android có thể kết nối, truy xuất dữ liệu và thực hiện những luồng nghiệp vụ chính.

### 2.4. Ràng buộc thiết kế và triển khai

Hệ thống cần tuân theo kiến trúc phân lớp kết hợp mô hình Client–Server đã được đề xuất. Giao diện Android, thành phần xử lý nghiệp vụ, tác nhân thông minh và lớp lưu trữ dữ liệu phải có trách nhiệm được phân định rõ ràng. Backend đóng vai trò kiểm soát nghiệp vụ và quyền truy cập, tránh việc ứng dụng hoặc tác nhân thông minh trực tiếp thực hiện những thao tác vượt ngoài quyền hạn.

Do hệ thống quản lý hình ảnh cá nhân, các yêu cầu về bảo mật và quyền riêng tư cần được xem xét xuyên suốt quá trình thiết kế. Những thao tác truy cập dữ liệu phải được kiểm tra quyền tại phía máy chủ; dữ liệu truyền qua mạng phải sử dụng kết nối được mã hóa; thông tin xác thực và khóa bí mật của các dịch vụ không được nhúng trực tiếp trong ứng dụng Android hoặc công khai trong mã nguồn. Đối với việc tích hợp dịch vụ trí tuệ nhân tạo bên ngoài, nhóm cần xem xét phạm vi dữ liệu được cung cấp cho nhà cung cấp và chính sách xử lý dữ liệu tương ứng.

Thiết kế dữ liệu phải bảo đảm sự nhất quán giữa tệp hình ảnh, thông tin lưu trữ và các quan hệ nghiệp vụ. Một hình ảnh chỉ được ghi nhận tải lên thành công khi đã được lưu trữ hoàn chỉnh. Việc xóa ảnh khỏi thư viện phải cập nhật các quan hệ album và dung lượng liên quan; trong khi thao tác xóa album hoặc loại ảnh khỏi album không được xóa ảnh gốc. Những yêu cầu làm thay đổi dữ liệu thông qua tác nhân phải có bước xác nhận hợp lệ trước khi thực hiện, đồng thời tránh việc thực thi lặp lại khi cùng một xác nhận được gửi nhiều lần.

Do giới hạn về thời gian và nguồn lực của đồ án môn học, nhóm ưu tiên tận dụng thiết bị sẵn có và các dịch vụ đám mây có chi phí phù hợp. Quy mô dữ liệu và số lượng người dùng thử nghiệm sẽ được lựa chọn theo tài nguyên triển khai thực tế. Hệ thống không bắt buộc sử dụng GPU chuyên dụng hoặc triển khai các mô hình trí tuệ nhân tạo hoàn toàn trên hạ tầng riêng nếu có phương án thay thế đáp ứng nhu cầu.

Các quyết định cụ thể về ngôn ngữ lập trình, framework Android, công nghệ Backend, hệ quản trị cơ sở dữ liệu, dịch vụ lưu trữ, mô hình trí tuệ nhân tạo và phương pháp tìm kiếm ngữ nghĩa chưa được xác định cố định trong đề xuất ban đầu. Nhóm sẽ lựa chọn sau khi đánh giá mức độ phù hợp với chức năng, khả năng tích hợp, hiệu năng và chi phí. Tương tự, các giới hạn cụ thể về dung lượng của từng gói, kích thước ảnh hỗ trợ, cấu hình máy chủ và những ngưỡng hiệu năng cần được thống nhất trong quá trình thiết kế và kiểm thử, thay vì giả định trước khi có cơ sở đánh giá.

## 3. Tổng quan yêu cầu

### 3.1. Danh sách các stakeholder

Các bên liên quan của hệ thống bao gồm người sử dụng trực tiếp, nhóm phát triển và vận hành phần mềm, giảng viên đánh giá đồ án, cùng những nhà cung cấp dịch vụ kỹ thuật cần thiết. Mỗi bên có vai trò, nhu cầu và mức độ tương tác khác nhau đối với hệ thống.

| STT | Stakeholder | Mô tả |
|---|---|---|
| 1 | Người dùng chưa có tài khoản | Là những cá nhân có nhu cầu sử dụng dịch vụ lưu trữ và quản lý hình ảnh nhưng chưa đăng ký tài khoản. Họ tương tác với các chức năng đăng ký và đăng nhập, quan tâm đến sự đơn giản của quy trình tạo tài khoản và tính bảo mật của thông tin cá nhân. |
| 2 | Người dùng đã đăng nhập | Là đối tượng sử dụng chính của hệ thống. Họ sử dụng ứng dụng Android để tải lên, xem, tìm kiếm và quản lý hình ảnh, tổ chức album, theo dõi dung lượng lưu trữ và tương tác với tác nhân thông minh. Nhóm này quan tâm đến khả năng tìm kiếm chính xác, thao tác thuận tiện, tốc độ phản hồi, tính an toàn và sự riêng tư của dữ liệu. |
| 3 | Nhóm phát triển phần mềm | Là nhóm sinh viên thực hiện đồ án, chịu trách nhiệm thu thập và phân tích yêu cầu, thiết kế kiến trúc, xây dựng ứng dụng Android, Backend, thành phần truy vấn và tác nhân thông minh. Nhóm cũng thực hiện kiểm thử, tích hợp và hoàn thiện sản phẩm. Các thành viên cần bảo đảm các chức năng hoạt động đúng yêu cầu, có khả năng tích hợp và phù hợp với nguồn lực dự án. |
| 4 | Nhóm vận hành và bảo trì hệ thống | Chịu trách nhiệm triển khai, cấu hình, theo dõi tình trạng hoạt động, phát hiện và xử lý lỗi, sao lưu dữ liệu và cập nhật phần mềm. Trong phạm vi đồ án, vai trò này do nhóm phát triển đảm nhiệm. Mối quan tâm chính là tính ổn định, khả năng giám sát, bảo trì và khôi phục hệ thống khi có sự cố. |
| 5 | Giảng viên hướng dẫn và đánh giá đồ án | Là bên liên quan đến việc xác định phạm vi, theo dõi tiến độ và đánh giá kết quả thực hiện theo yêu cầu học phần. Giảng viên quan tâm đến tính đầy đủ và nhất quán của tài liệu phân tích, thiết kế, kiểm thử; mức độ đáp ứng yêu cầu và khả năng vận hành, trình diễn của sản phẩm. |
| 6 | Nhà cung cấp hạ tầng và dịch vụ lưu trữ đám mây | Cung cấp tài nguyên phục vụ triển khai Backend, lưu trữ hình ảnh, cơ sở dữ liệu và các dịch vụ liên quan tùy theo phương án triển khai. Đây là bên liên quan kỹ thuật gián tiếp, ảnh hưởng đến khả năng lưu trữ, độ sẵn sàng, an toàn dữ liệu, giới hạn tài nguyên và chi phí vận hành của hệ thống. |
| 7 | Nhà cung cấp dịch vụ trí tuệ nhân tạo (nếu sử dụng) | Cung cấp API hoặc hạ tầng suy luận cho mô hình ngôn ngữ, mô hình xử lý hình ảnh hay các chức năng trí tuệ nhân tạo khác khi nhóm lựa chọn tích hợp dịch vụ bên ngoài. Bên này ảnh hưởng đến chất lượng xử lý yêu cầu, thời gian phản hồi, chi phí và chính sách bảo vệ dữ liệu được gửi đến dịch vụ. |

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

**Biểu mẫu và quy định nghiệp vụ liên quan (nếu có):**

[Điền nội dung hoặc chèn tài liệu minh họa, đồng thời chỉ rõ yêu cầu chức năng áp dụng. Nếu không có, ghi Không áp dụng.]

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
