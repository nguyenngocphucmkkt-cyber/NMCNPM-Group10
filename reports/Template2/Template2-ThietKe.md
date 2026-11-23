---
lang: vi
---

<!--
HƯỚNG DẪN ĐIỀN (không hiển thị trong HTML/PDF)

- Cấu trúc bám theo Template2-ThietKe.docx của giảng viên (mục 1-4) và thêm mục 5 Thiết kế giao diện
  theo phần "Tài liệu tập trung vào" của template.
- Nội dung trong [ngoặc vuông] và đoạn in nghiêng là gợi ý: thay bằng nội dung thật, rồi xóa gợi ý.
- Thiết kế phải bám Template1 (reports/Template1/Template1-PhanTich.md): mỗi lớp, bảng dữ liệu và màn hình
  nên truy được về chức năng hoặc Use Case tương ứng.
- Tiêu đề mục (##, ###, ####) không được trùng chữ nhau vì mục lục PDF tìm trang theo tiêu đề.
  Phần lặp lại trong từng lớp/màn hình dùng chữ đậm thay cho tiêu đề.
- Bảng dài đặt trong khối ::: {.spec-table .<loại>} để giữ độ rộng cột và viền khi bảng sang trang.
- Hình sơ đồ: lưu PNG trong images/diagrams/ (GitHub xem được) và SVG cùng tên (HTML/PDF dùng bản vector).
  Ảnh màn hình: lưu trong images/screens/<nhóm>/.
- Khi có hình thật, thay khối ::: {.figure-placeholder} bằng dòng ![Hình x.y. Tên hình](images/...).
- Dựng HTML/PDF: python tools/build_report.py --template 2   (xem tools/README.md).
-->

# TÀI LIỆU THIẾT KẾ

**Tên đề tài:** HỆ THỐNG LƯU TRỮ HÌNH ẢNH TÍCH HỢP TÁC NHÂN THÔNG MINH PHỤC VỤ TRUY VẤN DỮ LIỆU

**Môn học:** Nhập môn Công nghệ phần mềm

**Nhóm:** 10

## 1. Bảng đánh giá thành viên

| MSSV | Họ tên | % đóng góp (tối đa 100%) | Chữ ký |
|---|---|:---:|---|
| 24120505 | Ngô Nguyễn Đông Quân | [Điền tỷ lệ] | [Điền chữ ký] |
| 24120499 | Nguyễn Phạm Xuân Cương | [Điền tỷ lệ] | [Điền chữ ký] |
| 24120501 | Nguyễn Lê Thanh Huy | [Điền tỷ lệ] | [Điền chữ ký] |
| 24120214 | Nguyễn Ngọc Phúc | [Điền tỷ lệ] | [Điền chữ ký] |

## 2. Mô hình quan niệm

::: {.figure-placeholder}
[Hình 2.1. Mô hình quan niệm - Chưa có hình trong bản phác thảo.]
:::

### 2.1. Các thực thể và thuộc tính chính

::: {.spec-table .draft-summary}

| Thực thể | Thuộc tính chính |
|---|---|
| Tài khoản | Mã tài khoản, email, tên hiển thị, ảnh đại diện, thời điểm tạo, phương thức đăng nhập, dung lượng đã dùng. Dung lượng còn lại và số ảnh đã lưu là dữ liệu suy ra. |
| Gói dung lượng | Mã gói, tên gói, hạn mức lưu trữ. Mỗi tài khoản áp dụng một gói hiện tại. |
| Ảnh | Mã ảnh, tên ảnh, định dạng, kích thước tệp, độ phân giải, thời điểm tải lên, thời gian chụp và múi giờ nếu có, GPS nếu có, yêu thích, tham chiếu tệp, trạng thái lưu trữ. |
| Album | Mã album, tên album, thời điểm tạo. Số ảnh được suy ra từ các thành viên album. |
| Tỉnh thành | Mã tỉnh thành, tên địa phương trong danh mục được hỗ trợ. Vùng chụp được xác định từ GPS. |
| Lượt tìm trực tiếp | Mã lượt tìm, mô tả nội dung, từ khóa OCR, bộ lọc thời gian và địa điểm, thời điểm tìm, trạng thái kết quả. |
| Hội thoại | Mã hội thoại, thời điểm tạo, thời điểm cập nhật, trạng thái hiện tại gồm tác vụ, điều kiện tìm, ảnh/album đang chọn và thông tin còn thiếu. |
| Tin nhắn | Số thứ tự trong hội thoại, vai trò người dùng/tác nhân, nội dung, thời điểm, trạng thái phản hồi. Tin nhắn phụ thuộc vào hội thoại. |
| Đề xuất thao tác | Mã đề xuất, loại thao tác, nội dung và phạm vi thay đổi, phiên bản, trạng thái phê duyệt, trạng thái thực hiện, thời điểm tạo và xác nhận, thông tin đối tượng đã trình. |
| Mục kết quả tìm | Thứ tự trong lượt tìm, mã ảnh lịch sử, liên kết tới ảnh còn tồn tại. Mục phụ thuộc vào lượt tìm trực tiếp. |
| Mục kết quả hội thoại | Thứ tự trong danh sách, mã ảnh lịch sử, liên kết tới ảnh còn tồn tại. Chỉ giữ danh sách của phản hồi mới nhất. |
| Mục đề xuất | Thứ tự trong bản đề xuất, mã ảnh lịch sử, tên ảnh lúc đề xuất, vai trò của ảnh trong thao tác, kết quả thực hiện từng mục. |

:::

#### Diễn giải các thực thể và thuộc tính

**Tài khoản.** Đại diện cho một người sử dụng ứng dụng và là chủ sở hữu thư viện ảnh của người đó.

- **Mã tài khoản:** mã định danh dùng để liên kết ảnh, album, lượt tìm và hội thoại với đúng chủ sở hữu.
- **Phương thức đăng nhập:** cách truy cập tài khoản, chẳng hạn email và mật khẩu hoặc Google.
- **Dung lượng đã dùng:** tổng kích thước các tệp ảnh đang được tính vào hạn mức. Một ảnh nằm trong nhiều album vẫn chỉ được tính một lần. Dung lượng còn lại được tính từ hạn mức của gói trừ dung lượng đã dùng.

**Gói dung lượng.** Mô tả mức lưu trữ áp dụng cho tài khoản, chẳng hạn Free, Plus hoặc Pro. **Hạn mức lưu trữ** là tổng dung lượng ảnh tối đa tài khoản được phép sử dụng theo gói. Mỗi tài khoản có một gói hiện tại.

**Ảnh.** Đại diện cho một ảnh trong thư viện, gồm thông tin mô tả và thông tin để tìm đến tệp ảnh thực tế.

- **Định dạng:** loại tệp, chẳng hạn JPEG hoặc PNG. **Kích thước tệp** là dung lượng chiếm chỗ, thường tính bằng byte hoặc MB. **Độ phân giải** là chiều rộng và chiều cao tính bằng pixel, chẳng hạn 1920 × 1080.
- **Thời điểm tải lên:** lúc ảnh được đưa vào hệ thống. **Thời gian chụp** là lúc bức ảnh được chụp, có thể lấy từ thông tin kèm tệp nếu có. Hai thời điểm này có thể khác nhau. **Múi giờ chụp** giúp hiểu đúng thời gian chụp khi tệp có thông tin đó.
- **GPS:** tọa độ nơi chụp được ghi trong thông tin kèm ảnh. Ảnh không có GPS thì giữ là thiếu, không tự đoán địa điểm từ cảnh vật để thay thế.
- **Yêu thích:** dấu đánh dấu ảnh mà người dùng muốn lưu vào nhóm yêu thích, không tạo thêm một bản sao của ảnh.
- **Tham chiếu tệp:** mã hoặc đường dẫn nội bộ để hệ thống tìm đúng tệp trong kho lưu trữ, ví dụ `taikhoan_01/anh_02.jpg`. Đây không phải bản thân nội dung ảnh và không nhất thiết là đường link có thể mở trực tiếp. Khi người dùng cần xem hoặc tải ảnh, hệ thống kiểm tra quyền rồi mới cấp đường link phù hợp.
- **Trạng thái lưu trữ:** tình trạng của ảnh trong quá trình lưu và xóa, chẳng hạn đã lưu và đang được sử dụng, đã ghi nhận xóa và chờ dọn tệp, hoặc gặp lỗi lưu trữ. Tên trạng thái cụ thể sẽ chốt khi thiết kế chi tiết. Trạng thái này khác với việc đã đọc chữ hoặc phân tích ảnh bằng AI hay chưa.

**Album.** Tập hợp các ảnh do người dùng tổ chức theo chủ đề. Album chỉ quản lý các liên kết tới ảnh có sẵn. **Số ảnh trong album** được đếm từ các liên kết này, không cần nhập như một thông tin độc lập.

**Tỉnh thành.** Danh mục địa phương mà ứng dụng hỗ trợ lọc tìm. **Mã tỉnh thành** xác định một địa phương trong danh mục. Ảnh được gắn với địa phương khi có đủ dữ liệu GPS để xác định vùng chụp.

**Lượt tìm trực tiếp.** Ghi lại một lần người dùng tìm bằng màn hình tìm kiếm, tách với tìm kiếm qua hội thoại tác nhân.

- **Mô tả nội dung:** điều người dùng muốn tìm trong ảnh, ví dụ “ảnh có con mèo”.
- **Từ khóa OCR:** chữ cần tìm trong ảnh. OCR là kỹ thuật nhận dạng chữ từ hình ảnh, ví dụ tìm ảnh hóa đơn có chữ “siêu thị”.
- **Bộ lọc thời gian và địa điểm:** điều kiện giới hạn kết quả, ví dụ chỉ tìm trong một khoảng ngày hoặc tại một tỉnh thành. Loại thời gian cho biết đang lọc theo ngày chụp hay ngày tải lên.
- **Trạng thái kết quả:** tình trạng của lần tìm, dùng để phân biệt đã tìm thành công và có ảnh, đã tìm thành công nhưng không có ảnh, hoặc tìm thất bại. Không có ảnh phù hợp không đồng nghĩa với lỗi hệ thống.

**Hội thoại.** Một cuộc trao đổi giữa người dùng và tác nhân. Ngoài tin nhắn, hội thoại giữ thông tin cần để hiểu các câu tiếp theo.

- **Tác vụ hiện tại:** việc đang trao đổi, chẳng hạn tìm ảnh hoặc chuẩn bị tạo album.
- **Điều kiện tìm:** các yêu cầu đã hiểu, như nội dung, khoảng thời gian và địa điểm.
- **Ảnh/album đang chọn:** đối tượng mà các câu như “thêm những ảnh này” hoặc “đổi tên album đó” đang nhắc tới.
- **Thông tin còn thiếu:** điều tác nhân cần hỏi lại, chẳng hạn tên album mới chưa được cung cấp.

**Tin nhắn.** Một lượt gửi nội dung trong hội thoại. **Số thứ tự** xác định vị trí tin nhắn trong chính hội thoại đó, không dùng riêng để định danh tin nhắn trên toàn hệ thống. **Vai trò** phân biệt người dùng với tác nhân. **Trạng thái phản hồi** cho biết phản hồi đang được tạo, đã hoàn tất hay bị lỗi, khác với nội dung của tin nhắn.

**Đề xuất thao tác.** Bản mô tả một thay đổi mà tác nhân đưa ra để người dùng xem và xác nhận trước khi thực hiện.

- **Loại thao tác:** việc định làm, chẳng hạn tạo album, đổi tên hoặc thêm ảnh vào album.
- **Nội dung và phạm vi thay đổi:** thông tin mới cùng các đối tượng bị tác động, ví dụ thêm 5 ảnh đã chọn vào album “Du lịch”.
- **Phiên bản:** phân biệt nội dung đề xuất trước và sau khi sửa. Xác nhận chỉ áp dụng cho đúng nội dung đã trình. Cách lưu các phiên bản chưa được chốt trong bản phác thảo.
- **Trạng thái phê duyệt:** người dùng đã xác nhận, từ chối hay vẫn đang chờ quyết định. **Trạng thái thực hiện:** sau khi được xác nhận, thao tác đang chạy, đã hoàn thành, hoàn thành một phần hay bị lỗi. Đã xác nhận không có nghĩa là đã thực hiện thành công.
- **Thông tin đối tượng đã trình:** thông tin được giữ tại thời điểm đưa ra đề xuất để biết người dùng đã xem và xác nhận những gì, kể cả khi kết quả hội thoại về sau thay đổi.

**Mục kết quả tìm.** Một vị trí trong danh sách ảnh trả về của lượt tìm trực tiếp, không phải một bản sao của ảnh.

- **Thứ tự:** vị trí của ảnh trong danh sách kết quả.
- **Mã ảnh lịch sử:** mã ảnh được ghi nhận khi tìm, vẫn được giữ để hiểu kết quả cũ sau khi ảnh bị xóa.
- **Liên kết tới ảnh còn tồn tại:** tham chiếu tới đối tượng Ảnh trong mô hình để mở ảnh nếu ảnh còn khả dụng. Đây là liên kết giữa các đối tượng dữ liệu, khác với đường dẫn tệp trong kho lưu trữ. Khi ảnh đã bị xóa, lịch sử có thể báo ảnh không còn khả dụng.

**Mục kết quả hội thoại.** Một vị trí trong danh sách ảnh của phản hồi mới nhất trong hội thoại. **Thứ tự**, **mã ảnh lịch sử** và **liên kết tới ảnh còn tồn tại** có ý nghĩa tương tự Mục kết quả tìm. Danh sách này được thay khi có phản hồi mới, còn nội dung các tin nhắn cũ vẫn được giữ.

**Mục đề xuất.** Ghi nhận từng ảnh thuộc phạm vi một đề xuất, tách với danh sách kết quả hội thoại đang hiển thị.

- **Tên ảnh lúc đề xuất:** tên được giữ tại thời điểm trình đề xuất, tránh nhầm nếu ảnh được đổi tên về sau.
- **Vai trò của ảnh trong thao tác:** ảnh được dùng làm gì, chẳng hạn ảnh sẽ được thêm vào album hoặc được chọn làm đối tượng thao tác.
- **Kết quả thực hiện từng mục:** tình trạng xử lý riêng của từng ảnh, để biết ảnh nào đã làm xong và ảnh nào cần xử lý tiếp. Khi thử lại, không làm lặp phần đã thành công.
- **Thứ tự** và **mã ảnh lịch sử** dùng để giữ đúng danh sách đã trình cho người dùng xác nhận.

### 2.2. Quan hệ nghiệp vụ và bản số

Bản số (min, max) đặt cạnh một thực thể cho biết một đối tượng của thực thể đó có thể liên kết với bao nhiêu đối tượng phía còn lại. Min là số ít nhất, max là số nhiều nhất và N là nhiều. Ví dụ Tài khoản (0,N) – Ảnh (1,1) nghĩa là một tài khoản có thể chưa có ảnh hoặc có nhiều ảnh, còn mỗi ảnh thuộc đúng một tài khoản.

::: {.spec-table .draft-relations}

| Quan hệ | Phía thứ nhất | Phía thứ hai | Mô tả ngắn |
|---|---|---|---|
| Áp dụng | Tài khoản (1,1) | Gói dung lượng (0,N) | Mỗi tài khoản dùng đúng một gói hiện tại. Một gói có thể chưa có tài khoản dùng hoặc được nhiều tài khoản dùng. |
| Sở hữu ảnh | Tài khoản (0,N) | Ảnh (1,1) | Tài khoản có thể chưa có ảnh hoặc sở hữu nhiều ảnh. Mỗi ảnh có đúng một chủ sở hữu. |
| Sở hữu album | Tài khoản (0,N) | Album (1,1) | Tài khoản có thể chưa có album hoặc có nhiều album. Mỗi album thuộc đúng một tài khoản. |
| Chứa | Album (0,N) | Ảnh (0,N) | Album có thể rỗng hoặc chứa nhiều ảnh. Một ảnh có thể chưa vào album nào hoặc nằm trong nhiều album, nhưng vẫn chỉ có một tệp ảnh gốc. |
| Thuộc vùng | Ảnh (0,1) | Tỉnh thành (0,N) | Ảnh có thể chưa xác định được vùng chụp hoặc được gắn với một tỉnh thành. Một tỉnh thành có thể gắn với nhiều ảnh. |
| Thực hiện | Tài khoản (0,10) | Lượt tìm trực tiếp (1,1) | Mỗi lượt tìm đã lưu thuộc một tài khoản. Mỗi tài khoản giữ tối đa 10 lượt trong lịch sử tìm trực tiếp. |
| Có kết quả | Lượt tìm trực tiếp (0,N) | Mục kết quả tìm (1,1) | Một lượt tìm có thể không trả về ảnh hoặc có nhiều mục kết quả. Mỗi mục kết quả thuộc đúng một lượt tìm. |
| Trỏ tới ảnh tìm | Mục kết quả tìm (0,1) | Ảnh (0,N) | Mục kết quả mở được tối đa một ảnh còn tồn tại. Khi ảnh bị xóa, mục lịch sử vẫn giữ thông tin nhưng không còn liên kết để mở ảnh. Một ảnh có thể xuất hiện trong nhiều lượt tìm. |
| Có hội thoại | Tài khoản (0,N) | Hội thoại (1,1) | Tài khoản có thể có nhiều hội thoại hoặc chưa có hội thoại nào. Mỗi hội thoại thuộc đúng một tài khoản. |
| Gồm | Hội thoại (0,N) | Tin nhắn (1,1) | Hội thoại mới có thể chưa có tin nhắn, sau đó chứa nhiều tin nhắn. Mỗi tin nhắn thuộc đúng một hội thoại. |
| Phản hồi mới nhất | Hội thoại (0,1) | Tin nhắn tác nhân (0,1) | Hội thoại đánh dấu tối đa một tin nhắn tác nhân là phản hồi mới nhất. Tin nhắn được đánh dấu phải thuộc chính hội thoại đó, không thể là tin nhắn của cuộc khác. |
| Kết quả hiện tại | Hội thoại (0,N) | Mục kết quả hội thoại (1,1) | Hội thoại giữ danh sách từ không đến nhiều mục kết quả của phản hồi mới nhất. Mỗi mục thuộc một hội thoại. Phản hồi mới không có ảnh thì danh sách này rỗng. |
| Trỏ tới ảnh hội thoại | Mục kết quả hội thoại (0,1) | Ảnh (0,N) | Mục kết quả hội thoại trỏ tới tối đa một ảnh còn tồn tại. Một ảnh có thể được nhắc trong kết quả của nhiều hội thoại. Ảnh bị xóa thì mục giữ mã lịch sử nhưng không mở được ảnh. |
| Phát sinh | Hội thoại (0,N) | Đề xuất thao tác (1,1) | Một hội thoại có thể chưa có đề xuất hoặc phát sinh nhiều đề xuất. Mỗi đề xuất thuộc đúng một hội thoại. |
| Hiển thị | Tin nhắn tác nhân (0,1) | Đề xuất thao tác (0,N) | Một tin nhắn tác nhân có thể không hiển thị đề xuất hoặc gắn với một đề xuất. Cùng một đề xuất có thể được nhắc lại trong nhiều tin nhắn của chính hội thoại đó. |
| Có mục | Đề xuất thao tác (0,N) | Mục đề xuất (1,1) | Đề xuất có thể không cần danh sách ảnh, như đổi tên album, hoặc có nhiều mục ảnh. Mỗi mục thuộc đúng một đề xuất. |
| Trỏ tới ảnh đề xuất | Mục đề xuất (0,1) | Ảnh (0,N) | Mỗi mục đề xuất có thể trỏ tới một ảnh còn tồn tại. Nếu ảnh đã bị xóa thì không còn liên kết để mở ảnh. Một ảnh có thể tham gia nhiều đề xuất khác nhau. |
| Tác động album | Đề xuất thao tác (0,1) | Album (0,N) | Đề xuất tác động tối đa một album có sẵn, như đổi tên hoặc thêm ảnh. Một album có thể được nhiều đề xuất tác động ở các thời điểm khác nhau. |
| Tạo ra album | Đề xuất thao tác (0,1) | Album (0,1) | Đề xuất tạo album có thể tạo ra một album. Đề xuất khác chưa chắc tạo album, còn album do người dùng tạo trực tiếp không cần gắn với đề xuất. Mỗi album đầu ra gắn tối đa một đề xuất tạo ra nó. |
| Thay thế | Đề xuất mới (0,1) | Đề xuất cũ (0,1) | Đề xuất mới có thể thay một đề xuất cũ khi nội dung được sửa. Mỗi bản cũ được nối với tối đa một bản thay thế kế tiếp. Cách lưu phiên bản cụ thể còn được thống nhất khi hoàn thiện mô hình. |

:::

Quan hệ Chứa có thuộc tính Thời điểm thêm; mỗi cặp album–ảnh xuất hiện tối đa một lần. Tin nhắn và các mục kết quả, mục đề xuất phụ thuộc vào đối tượng sở hữu. Liên kết Phản hồi mới nhất chỉ nối tin nhắn tác nhân trong chính hội thoại đó.


### 2.3. Các quy tắc nghiệp vụ chính

**1. Quyền sở hữu.** Ảnh, album, lượt tìm và hội thoại thuộc một tài khoản. Đề xuất và các mục kế thừa phạm vi đó. Các đối tượng liên kết phải cùng tài khoản; tin nhắn hiển thị đề xuất phải cùng hội thoại.

**2. Tên ảnh và album.** Tên không trống và duy nhất trong tài khoản theo từng loại đối tượng. Tải lên trùng tên ảnh thì thêm hậu tố; đổi tên trùng thì báo lỗi. Mã định danh không thay đổi theo tên.

**3. Tổ chức album.** Một ảnh có thể thuộc nhiều album mà không nhân bản tệp. Album có thể rỗng. Gỡ ảnh chỉ xóa liên kết; xóa album xóa bản ghi album và các liên kết, giữ ảnh gốc.

**4. Ngày giờ và địa điểm.** Thời gian chụp tách biệt thời điểm tải lên; metadata thiếu được giữ rõ là thiếu. Không dùng thời điểm tải lên thay ngày chụp hoặc suy GPS từ cảnh vật. Khi hội thoại chưa có loại thời gian, mặc định dùng thời gian tải lên.

**5. Yêu thích và Kỷ niệm.** Yêu thích là thuộc tính của ảnh. Kỷ niệm được suy từ ngày chụp cùng ngày, tháng ở mốc 1, 2, 5 hoặc 10 năm trước; loại ảnh thiếu ngày chụp.

**6. Dung lượng.** Chỉ cộng khi tệp và bản ghi ảnh đã lưu thành công; chỉ trừ một lần khi xóa ảnh hoàn tất. Ảnh nằm trong nhiều album không bị tính lặp. Upload đồng thời phải được kiểm tra bằng cơ chế giữ chỗ dung lượng.

**7. Lịch sử tìm trực tiếp.** Giữ tối đa 10 lượt đã lưu; chỉ loại lượt cũ sau khi lưu lượt mới thành công. Mở lịch sử không tìm lại; chọn Tìm lại tạo lượt mới. Tìm qua tác nhân không tạo lịch sử tìm trực tiếp.

**8. Hội thoại.** Lưu toàn bộ tin nhắn và trạng thái nhưng chỉ giữ danh sách ảnh của phản hồi mới nhất. Phản hồi mới không có ảnh thì danh sách rỗng. Cuộc mới có ngữ cảnh rỗng; không lấy trạng thái từ cuộc khác.

**9. Đề xuất và xác nhận.** Giữ nội dung cùng danh sách ảnh đã trình, độc lập với kết quả hội thoại đang hiển thị. Sửa nội dung thì tăng phiên bản và xác nhận lại. Kiểm tra lại quyền, đối tượng và phạm vi trước khi thực hiện. Xác nhận lặp không làm lại phần đã thành công.

**10. Xóa và kết quả một phần.** Ảnh đã ghi nhận xóa không được xem, tìm hoặc cấp URL mới. Các mục lịch sử giữ mã ảnh để báo không còn khả dụng. Giữ album đầu ra và kết quả từng mục để tiếp tục đúng phần còn thiếu; mở lịch sử không tự thực hiện lại thao tác.

## 3. Thiết kế kiến trúc

### 3.1. Sơ đồ kiến trúc

#### 3.1.1. Phân rã hệ thống

::: {.figure-placeholder}
[Hình 3.1. Cây phân rã hệ thống - Chưa có hình trong bản phác thảo.]
:::

::: {.spec-table .draft-summary}

| Thành phần | Các phần trực thuộc | Vai trò tổng quát |
|---|---|---|
| Ứng dụng Android | Tài khoản và hồ sơ, thư viện ảnh, album, dung lượng, tìm trực tiếp và lịch sử, hội thoại và xác nhận đề xuất, bộ phận gọi REST API và nhận SSE, Auth SDK. | Phần người dùng nhìn thấy và thao tác trên điện thoại. |
| Backend | API REST và SSE, xác thực và kiểm tra phiên, service nghiệp vụ, Agent, LLM Gateway, adapter Storage, lớp truy cập dữ liệu, quản lý tác vụ và sự kiện. | Tiếp nhận yêu cầu, kiểm tra quyền và điều phối việc xử lý. |
| Worker xử lý ảnh | Nhận việc từ hàng đợi, đọc metadata, nhận dạng OCR, tạo embedding ảnh, cập nhật trạng thái từng loại và thử lại phần lỗi. | Xử lý ảnh ở nền để chuẩn bị dữ liệu phục vụ tìm kiếm. |
| Mô hình truy vấn | Dịch mô tả nội dung tiếng Việt sang tiếng Anh, mã hóa văn bản tương thích với bộ mã hóa ảnh. | Chuyển mô tả cần tìm thành dữ liệu có thể so sánh với ảnh. |
| Dịch vụ ngoài | Supabase Auth, PostgreSQL với pgvector và PostGIS, Supabase Storage, nhà cung cấp LLM. | Cung cấp các dịch vụ xác thực, lưu dữ liệu, lưu tệp và mô hình ngôn ngữ. |

:::

**Ứng dụng Android.** Các phần trực thuộc gồm:

- **Tài khoản và hồ sơ:** màn hình đăng nhập, đăng xuất và thông tin người dùng.
- **Thư viện ảnh và album:** hiển thị, mở ảnh và tổ chức ảnh theo album.
- **Dung lượng:** hiển thị mức đã dùng và hạn mức của tài khoản.
- **Tìm trực tiếp và lịch sử:** nhập điều kiện tìm, xem kết quả và mở các lượt đã lưu.
- **Hội thoại và xác nhận đề xuất:** trao đổi với tác nhân, xem phạm vi thay đổi rồi xác nhận hoặc từ chối.
- **REST API client:** bộ phận gửi yêu cầu từ Android tới Backend và nhận câu trả lời. API là giao diện để các phần mềm trao đổi với nhau. REST là cách tổ chức API quanh các tài nguyên như ảnh, album và hội thoại, thường qua HTTP. Ví dụ Android gửi yêu cầu lấy danh sách album hoặc tạo album.
- **SSE client:** bộ phận nhận cập nhật do Backend gửi xuống qua một kết nối, ví dụ thông báo tác vụ đã hoàn thành. SSE là viết tắt của Server-Sent Events, truyền sự kiện một chiều từ máy chủ tới ứng dụng. Khi kết nối bị ngắt, ứng dụng tra cứu lại trạng thái ở Backend.
- **Auth SDK:** bộ thư viện có sẵn hỗ trợ ứng dụng làm việc với dịch vụ đăng nhập. Auth là xác thực, còn SDK là bộ công cụ phát triển phần mềm. Trong phương án dùng Supabase Auth, SDK hỗ trợ các thao tác liên quan đến tài khoản và phiên đăng nhập.

**Backend.** Đây là phần xử lý phía máy chủ, gồm:

- **API REST và SSE:** điểm nhận yêu cầu từ Android và điểm gửi các cập nhật về điện thoại. Android có bộ phận gọi và nhận, còn Backend có bộ phận cung cấp hai giao diện này.
- **Xác thực và kiểm tra phiên:** xác định tài khoản gửi yêu cầu và kiểm tra lần đăng nhập còn hiệu lực. Quyền sở hữu tiếp tục được kiểm tra trước khi đọc hoặc thay đổi ảnh, album.
- **Service nghiệp vụ:** các phần xử lý quy tắc của ứng dụng, như kiểm tra trùng tên album, tính dung lượng hoặc lưu lịch sử tìm kiếm. Thao tác từ màn hình và từ tác nhân dùng chung các phần xử lý này.
- **Agent, hay tác nhân:** hiểu yêu cầu trong hội thoại, xác định việc cần làm, hỏi lại khi thiếu thông tin và lập đề xuất trước các thao tác thay đổi dữ liệu.
- **LLM Gateway:** đầu mối gọi mô hình ngôn ngữ lớn, viết tắt là LLM. Ví dụ khi cần diễn giải câu “tạo album từ những ảnh này”, Agent gửi yêu cầu qua Gateway thay vì tự kết nối đến từng nhà cung cấp mô hình.
- **Adapter Storage:** lớp trung gian làm việc với kho tệp, gồm lưu, đọc, xóa tệp và cấp đường link sau khi kiểm tra quyền. Các phần nghiệp vụ gọi lớp này thay vì tự xử lý chi tiết kết nối kho tệp.
- **Lớp truy cập dữ liệu:** phần đọc và ghi các thông tin như ảnh, album, hội thoại trong cơ sở dữ liệu.
- **Quản lý tác vụ và sự kiện:** giữ trạng thái của công việc, chẳng hạn đang xử lý, đã xong hay bị lỗi, đồng thời gửi thông báo tiến độ. Sự kiện là thông báo về một thay đổi, không thay thế bản ghi trạng thái được lưu.

**Worker xử lý ảnh.** Worker là tiến trình làm việc ở nền, tách với luồng tiếp nhận yêu cầu của Backend, gồm:

- **Nhận việc từ hàng đợi:** lấy các công việc xử lý ảnh đang chờ để thực hiện, thay vì bắt người dùng chờ toàn bộ việc phân tích ngay lúc tải ảnh.
- **Đọc metadata:** đọc thông tin kèm tệp, như ngày chụp, độ phân giải hoặc GPS nếu có. Thư viện Pillow được dùng cho phần đọc thông tin ảnh.
- **Nhận dạng OCR:** lấy chữ xuất hiện trong ảnh để phục vụ tìm theo văn bản. PaddleOCR là công cụ được đề xuất cho phần này.
- **Tạo embedding ảnh:** dùng mô hình PE-Core-L14-336 chuyển nội dung ảnh thành một dãy số, gọi là vector, để hỗ trợ so sánh và tìm ảnh theo nội dung. Dãy số này không phải tên tệp hoặc một bản sao để xem ảnh.
- **Cập nhật trạng thái và thử lại:** ghi riêng việc đọc metadata, OCR và tạo embedding đã xong hay lỗi. Phần nào lỗi thì có thể xử lý lại phần đó, không làm mất ảnh gốc đã lưu.

**Mô hình truy vấn.** Phần này phục vụ yêu cầu tìm theo mô tả, gồm:

- **Dịch mô tả:** chuyển riêng câu mô tả nội dung từ tiếng Việt sang tiếng Anh. Tên địa phương trong bộ lọc và từ khóa OCR không đưa qua bước dịch này.
- **Mã hóa văn bản:** chuyển mô tả sau dịch thành vector trong cùng không gian so sánh với vector ảnh. Nhờ vậy, hệ thống có thể đối chiếu nội dung mô tả với nội dung ảnh.
- **Checkpoint:** bộ trọng số đã được huấn luyện của mô hình. Bộ mã hóa ảnh và bộ mã hóa văn bản phải là cặp tương thích thuộc cùng checkpoint, không lấy tùy ý hai mô hình khác nhau.
- **Giới hạn 32 token sau dịch:** kiểm tra độ dài đầu vào của bộ mã hóa văn bản theo phương án đang đề xuất. Token là đơn vị văn bản mà mô hình tách ra để xử lý, không nhất thiết bằng một từ hoặc một ký tự.

**Dịch vụ ngoài.** Các thành phần được sử dụng trong phương án kiến trúc gồm:

- **Supabase Auth:** dịch vụ phụ trách tài khoản đăng nhập và phiên xác thực. Đây vẫn là phương án ưu tiên có điều kiện, cần kiểm chứng các luồng nêu ở mục 3.1.6.
- **PostgreSQL:** hệ quản trị cơ sở dữ liệu lưu thông tin có cấu trúc, như tài khoản, ảnh, album và hội thoại. Phần này lưu bản ghi và tham chiếu tệp, còn nội dung tệp ảnh nằm ở kho tệp.
- **pgvector:** phần mở rộng của PostgreSQL để lưu và tìm kiếm theo vector, dùng cho dữ liệu biểu diễn nội dung ảnh và mô tả.
- **PostGIS:** phần mở rộng của PostgreSQL hỗ trợ xử lý dữ liệu địa lý, dùng cho các thao tác liên quan tọa độ và vùng chụp.
- **Supabase Storage:** kho lưu các tệp ảnh gốc và ảnh đại diện. Kho được dùng ở chế độ riêng tư, việc mở ảnh cần qua kiểm tra quyền.
- **Nhà cung cấp LLM:** dịch vụ cung cấp mô hình ngôn ngữ để diễn giải hội thoại. Nhà cung cấp cụ thể chưa được chốt.

#### 3.1.2. Cấu trúc kiến trúc

::: {.figure-placeholder}
[Hình 3.2. Sơ đồ kiến trúc tổng thể - Chưa có hình trong bản phác thảo.]
:::

Hệ thống sử dụng kiến trúc Client–Server, tức mô hình ứng dụng khách và máy chủ. Android là phía khách, tiếp nhận thao tác và hiển thị. Backend là phía máy chủ, kiểm tra phiên, quyền sở hữu và thực hiện nghiệp vụ.

Android tổ chức theo MVVM và Repository. MVVM tách phần giao diện, trạng thái phục vụ giao diện và dữ liệu để dễ chỉnh sửa từng phần. Repository là đầu mối cung cấp dữ liệu cho ứng dụng, giúp phần giao diện không phải tự gọi từng nguồn dữ liệu. Lớp Use Case dùng để phối hợp những luồng gồm nhiều bước, chẳng hạn gửi xác nhận rồi theo dõi kết quả thao tác.

Agent và LLM Gateway là các module trong Backend. Agent diễn giải yêu cầu, gọi công cụ đọc và lập đề xuất cho thao tác thay đổi dữ liệu. Service nghiệp vụ thực hiện sau xác nhận hợp lệ. Agent không truy cập trực tiếp cơ sở dữ liệu.

Worker là tiến trình riêng để xử lý ảnh sau khi lưu. Trạng thái metadata, OCR và embedding được ghi riêng; lỗi xử lý tìm kiếm không làm mất ảnh đã lưu. Bộ dịch và bộ mã hóa văn bản phục vụ truy vấn được Backend gọi; vị trí chạy chung hay riêng chờ đo tài nguyên.

REST tiếp nhận thao tác và tra cứu trạng thái. SSE truyền cập nhật, không giữ trạng thái chính thức của tác vụ. Backend lưu mã yêu cầu và kết quả để khôi phục sau mất kết nối.

#### 3.1.3. Trách nhiệm các thành phần

::: {.spec-table .draft-summary}

| Thành phần | Trách nhiệm chính |
|---|---|
| Android | Hiển thị và giữ trạng thái màn hình; gửi yêu cầu; theo dõi tác vụ; xóa bộ đệm tài khoản khi đăng xuất hoặc đổi tài khoản. |
| API và xác thực | Nhận mã yêu cầu; kiểm tra phiên, đầu vào và giới hạn gửi; tiếp nhận xác nhận/hủy; tra cứu trạng thái; phát sự kiện SSE. |
| Service nghiệp vụ | Kiểm tra quyền; xử lý ảnh, album, dung lượng, tìm kiếm, lịch sử, hội thoại và đề xuất; dùng chung cho thao tác trực tiếp và tác nhân. |
| Agent và LLM Gateway | Diễn giải và hỏi lại; gọi công cụ được phép; quản lý lời gọi LLM; chỉ gửi văn bản cần thiết, không gửi ảnh gốc hoặc thông tin xác thực. |
| Mô hình truy vấn | Dịch riêng mô tả nội dung; tạo vector văn bản cùng checkpoint ảnh; kiểm tra giới hạn 32 token sau dịch. Từ khóa OCR và bộ lọc không qua dịch. |
| Worker | Pillow đọc metadata; PaddleOCR nhận dạng chữ; PE-Core-L14-336 tạo embedding ảnh. Chỉ ghi kết quả khi ảnh còn dùng; không xóa tệp hoặc đổi trạng thái lưu trữ. |
| Adapter và truy cập dữ liệu | Ghi/đọc dữ liệu qua phạm vi quyền được cấp; ghi/xóa tệp và cấp URL có thời hạn sau kiểm tra quyền. |

:::

#### 3.1.4. Nơi lưu dữ liệu

::: {.spec-table .draft-summary}

| Nơi lưu | Dữ liệu |
|---|---|
| Supabase Auth | Thông tin đăng nhập, danh tính liên kết và phiên theo phương án xác thực được kiểm chứng. |
| PostgreSQL | Tài khoản ứng dụng; ảnh; album; quan hệ; lịch sử; hội thoại; đề xuất; trạng thái xử lý; hàng đợi và tác vụ. |
| Storage riêng tư | Tệp ảnh gốc và ảnh đại diện. Backend ghi/xóa; Worker chỉ đọc. |
| Android | Thông tin phiên, tức dữ liệu chứng minh lần đăng nhập còn hiệu lực, nằm trong vùng lưu được bảo vệ. Bộ đệm là dữ liệu lưu tạm trên điện thoại và được tách theo tài khoản. Nội dung đang nhập được giữ để thử lại. |
| Máy Backend/Worker | Khóa dịch vụ, cấu hình và trọng số mô hình, tức các tham số đã học của mô hình AI. Không đưa các dữ liệu này vào APK, là gói cài đặt Android, hoặc kho mã. |

:::

#### 3.1.5. Các luồng trao đổi dữ liệu chính

**Tải ảnh và xử lý nền.** Android gửi tệp cùng mã yêu cầu, là mã nhận diện lần thao tác để theo dõi hoặc thử lại mà không tạo kết quả trùng. Backend kiểm tra phiên, tệp, tên và giữ chỗ dung lượng, tức tạm dành phần hạn mức cần cho lần tải lên để tránh nhiều lần tải đồng thời cùng dùng vượt hạn mức; lưu tệp, thông tin ảnh và việc xử lý. Chỉ báo thành công khi có đủ tệp và bản ghi. Worker xử lý từng loại và ghi trạng thái riêng; lỗi giữa Storage và database được ghi nhận để dọn hoặc hoàn tất.

**Tìm trực tiếp.** Backend kiểm tra mã yêu cầu và giới hạn gửi trước khi xử lý. Service tìm kiếm kết hợp nội dung, OCR và bộ lọc theo dữ liệu đã sẵn sàng. Lưu điều kiện và danh sách mã ảnh theo thứ tự. Nếu lưu lịch sử lỗi, vẫn hiển thị kết quả và cho lưu lại cùng mã yêu cầu mà không tìm lại.

**Hội thoại và thao tác sau xác nhận.** Backend khôi phục trạng thái đúng hội thoại. Agent diễn giải; Backend kiểm tra thông tin và hỏi lại khi thiếu. Nếu cần tìm, dùng service chung. Thao tác ghi tạo đề xuất; người dùng sửa hoặc xác nhận; Backend kiểm tra lại rồi thực hiện và lưu kết quả từng phần.

**Gián đoạn và tiếp tục.** Tác vụ giữ trạng thái độc lập với kết nối. Khi mở lại, Android tra cứu mã yêu cầu rồi tiếp tục nhận cập nhật. Kết quả đến muộn không ghi đè lượt mới. Thử lại chỉ xử lý phần chưa hoàn thành.

**Xóa ảnh.** Backend ghi nhận xóa để ngừng trả ảnh, sau đó dọn tệp và dữ liệu, trừ dung lượng một lần. Worker bỏ kết quả đến muộn; việc kiểm tra trạng thái và ghi phải phối hợp nhất quán với luồng xóa. Các mục lịch sử giữ thông tin tham chiếu.

#### 3.1.6. Phương án triển khai

Backend và Worker chạy trên máy một thành viên trong phương án demo; Supabase Auth, PostgreSQL và Storage nằm trên cloud. Android gọi Backend qua HTTPS, tức giao thức HTTP có mã hóa kết nối. Các kết nối tới dịch vụ ngoài cũng được mã hóa. Cần đo khi tải ảnh, tìm kiếm và xử lý nền chạy đồng thời trước khi chốt cấu hình máy.

Supabase Auth là phương án ưu tiên có điều kiện. Các luồng Google trùng email, mã xác thực, đổi mật khẩu và kiểm tra hiệu lực phiên cần được thử. Nhà cung cấp LLM, điểm vào HTTPS, vị trí chạy mô hình truy vấn và mức sẵn sàng tìm kiếm một phần chưa được chốt. Cách lưu các phiên bản đề xuất được thống nhất khi hoàn thiện mô hình.

### 3.2. Sơ đồ lớp

*Trình bày sơ đồ lớp của hệ thống, thể hiện thuộc tính, phương thức chính và quan hệ giữa các lớp (kế thừa, kết hợp, phụ thuộc).*

::: {.figure-placeholder}
[Hình 3.3. Sơ đồ lớp — `images/diagrams/03-so-do-lop.png`]
:::

### 3.3. Đặc tả lớp

*Mỗi lớp trong sơ đồ lớp có một mục đặc tả. Sao chép khung bên dưới cho từng lớp.*

#### 3.3.1. Lớp [TênLớp1]

[Mô tả vai trò của lớp trong hệ thống.]

- **Kế thừa từ:** [Tên lớp cha hoặc Không].

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | [tenThuocTinh] | [private] | [Not Null, Unique…] | [Ý nghĩa của thuộc tính] |
| 2 | [tenThuocTinh] | [private] | [Ràng buộc] | [Ý nghĩa của thuộc tính] |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | [tenPhuongThuc(thamSo)] | [public] | [Điều kiện gọi hoặc -] | [Chức năng, đầu vào, đầu ra] |
| 2 | [tenPhuongThuc(thamSo)] | [public] | [Điều kiện gọi hoặc -] | [Chức năng, đầu vào, đầu ra] |

:::

#### 3.3.2. Lớp [TênLớp2]

[Mô tả vai trò của lớp trong hệ thống.]

- **Kế thừa từ:** [Tên lớp cha hoặc Không].

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | [tenThuocTinh] | [private] | [Ràng buộc] | [Ý nghĩa của thuộc tính] |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | [tenPhuongThuc(thamSo)] | [public] | [Điều kiện gọi hoặc -] | [Chức năng, đầu vào, đầu ra] |

:::

## 4. Thiết kế dữ liệu

### 4.1. Sơ đồ dữ liệu

*Vẽ sơ đồ dữ liệu của hệ thống, xác định các thành phần dữ liệu cần lưu trữ và mối quan hệ giữa chúng (khóa chính, khóa ngoại, bản số).*

::: {.figure-placeholder}
[Hình 4.1. Sơ đồ dữ liệu — `images/diagrams/04-so-do-du-lieu.png`]
:::

### 4.2. Đặc tả dữ liệu

*Nếu dùng cơ sở dữ liệu, mô tả từng bảng: tên thuộc tính, kiểu dữ liệu, ràng buộc giá trị, ràng buộc khóa và diễn giải. Sao chép khung bên dưới cho từng bảng.*

#### 4.2.1. Bảng [ten_bang_1]

[Mô tả dữ liệu mà bảng lưu trữ.]

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | [ten_thuoc_tinh] | [kiểu] | [Not Null, Auto Increment…] | [Ý nghĩa] |
| FK | [ten_thuoc_tinh] | [kiểu] | [Tham chiếu ten_bang.ten_cot] | [Ý nghĩa] |
|  | [ten_thuoc_tinh] | [kiểu] | [Ràng buộc] | [Ý nghĩa] |

:::

#### 4.2.2. Bảng [ten_bang_2]

[Mô tả dữ liệu mà bảng lưu trữ.]

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | [ten_thuoc_tinh] | [kiểu] | [Ràng buộc] | [Ý nghĩa] |

:::

#### 4.2.3. Dữ liệu lưu ngoài cơ sở dữ liệu

*Nếu lưu dữ liệu bằng tệp, kho lưu trữ đối tượng, chỉ mục tìm kiếm hoặc định dạng tự định nghĩa (JSON, XML…), mô tả cấu trúc, thuộc tính, ràng buộc kiểu dữ liệu và giá trị, kèm ví dụ nội dung. Xóa mục này nếu không áp dụng.*

**[Tên kho dữ liệu]**

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
|  | [ten_truong] | [kiểu] | [Ràng buộc] | [Ý nghĩa] |

:::

Ví dụ nội dung:

```json
{
  "[ten_truong]": "[giá trị ví dụ]"
}
```

## 5. Thiết kế giao diện người dùng

### 5.1. Sơ đồ màn hình

*Vẽ sơ đồ chuyển đổi giữa các màn hình và hộp thoại; ghi thao tác gây chuyển màn hình trên mũi tên. Danh sách màn hình lấy từ bản Figma của Template1.*

::: {.figure-placeholder}
[Hình 5.1. Sơ đồ màn hình — `images/diagrams/05-so-do-man-hinh.png`]
:::

::: {.spec-table .screen-list}

| STT | Màn hình | Mô tả | Use Case liên quan |
|---|---|---|---|
| 1 | [Tên màn hình] | [Mục đích của màn hình] | [U00x] |
| 2 | [Tên màn hình] | [Mục đích của màn hình] | [U00x] |

:::

### 5.2. Đặc tả màn hình

*Mỗi màn hình trong danh sách ở mục 5.1 có một mục đặc tả, đánh số theo cùng thứ tự. Sao chép khung bên dưới cho từng màn hình. Màn hình nhiều phần tử có thể chia bảng theo vùng (ví dụ: A. Thanh tiêu đề, B. Danh sách ảnh).*

#### 5.2.1. Màn hình [Tên màn hình 1]

::: {.figure-placeholder}
[Hình 5.2. Màn hình [Tên màn hình 1] — `images/screens/[nhom]/[ten-man-hinh].png`]
:::

**Thông tin chung**

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | [Tên màn hình] |
| Mô tả | [Mục đích và nội dung chính của màn hình] |
| Truy cập từ | [Màn hình hoặc thao tác dẫn tới màn hình này] |
| Use Case liên quan | [U00x] |

:::

**Danh sách phần tử**

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | [Tên phần tử] | [Button, Text Field, Image…] | [Dữ liệu hiển thị, kiểm tra hợp lệ, hành động khi chạm] |
| 2 | [Tên phần tử] | [Loại] | [Quy tắc] |

:::

#### 5.2.2. Màn hình [Tên màn hình 2]

::: {.figure-placeholder}
[Hình 5.3. Màn hình [Tên màn hình 2] — `images/screens/[nhom]/[ten-man-hinh].png`]
:::

**Thông tin chung**

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | [Tên màn hình] |
| Mô tả | [Mục đích và nội dung chính của màn hình] |
| Truy cập từ | [Màn hình hoặc thao tác dẫn tới màn hình này] |
| Use Case liên quan | [U00x] |

:::

**Danh sách phần tử**

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | [Tên phần tử] | [Loại] | [Quy tắc] |

:::

## 6. Link Figma

[https://www.figma.com/design/wB7utfxWa1BQgDnc7TbQht](https://www.figma.com/design/wB7utfxWa1BQgDnc7TbQht)
