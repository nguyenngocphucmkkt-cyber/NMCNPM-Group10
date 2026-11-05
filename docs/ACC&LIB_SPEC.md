# 1. ĐẶC TẢ YÊU CẦU

## 1.1. Yêu cầu chức năng

### A. Nhóm chức năng Tài khoản và quyền truy cập

| **Mã** | **Tên yêu cầu** | **Đặc tả yêu cầu** |
|---|---|---|
| FR-TK-01 | Đăng ký tài khoản | Hệ thống phải cho phép người dùng mới đăng ký tài khoản để sử dụng ứng dụng và tạo không gian lưu trữ riêng trên đám mây. |
| FR-TK-02 | Đăng nhập | Hệ thống phải cho phép người dùng đã đăng ký đăng nhập bằng thông tin tài khoản hợp lệ để truy cập thư viện ảnh cá nhân. |
| FR-TK-03 | Đăng xuất | Hệ thống phải cho phép người dùng đăng xuất khỏi tài khoản, kết thúc phiên truy cập hiện tại. |
| FR-TK-04 | Xác định tài khoản hiện tại | Sau khi đăng nhập, hệ thống phải xác định tài khoản đang thực hiện yêu cầu để giới hạn phạm vi dữ liệu được truy cập. |
| FR-TK-05 | Kiểm soát quyền truy cập | Hệ thống phải kiểm tra quyền truy cập trước khi cho phép người dùng xem hoặc thực hiện thao tác trên ảnh, album và thông tin dung lượng. |
| FR-TK-06 | Cách ly dữ liệu giữa các tài khoản | Hệ thống phải bảo đảm người dùng chỉ được truy cập và thay đổi dữ liệu thuộc tài khoản của mình, không được truy cập dữ liệu của tài khoản khác. |

### B. Nhóm chức năng Lưu trữ và quản lý thư viện ảnh

| **Mã** | **Tên yêu cầu** | **Đặc tả yêu cầu** |
|---|---|---|
| FR-TV-01 | Tải ảnh lên | Hệ thống phải cho phép người dùng chọn hình ảnh từ thiết bị Android và tải lên kho lưu trữ đám mây. |
| FR-TV-02 | Kiểm tra dung lượng khi tải ảnh | Trước khi tiếp nhận ảnh, hệ thống phải kiểm tra dung lượng còn lại của tài khoản. Nếu không đủ dung lượng, hệ thống phải từ chối lưu ảnh và thông báo cho người dùng. |
| FR-TV-03 | Ghi nhận trạng thái tải ảnh | Hệ thống phải thông báo kết quả tải ảnh. Chỉ được xác nhận thành công khi ảnh đã được lưu hoàn chỉnh. Nếu ảnh vẫn đang được xử lý để phục vụ tìm kiếm, hệ thống phải thể hiện trạng thái xử lý tương ứng. |
| FR-TV-04 | Xem thư viện ảnh | Hệ thống phải cho phép người dùng xem danh sách các hình ảnh đã lưu trong thư viện thuộc tài khoản hiện tại. |
| FR-TV-05 | Xem thông tin ảnh | Hệ thống phải cho phép người dùng xem ảnh và các thông tin liên quan, bao gồm tên, dung lượng, thời điểm tải lên và thời gian chụp, địa điểm nếu có dữ liệu tương ứng. |
| FR-TV-06 | Đổi tên ảnh | Hệ thống phải cho phép người dùng thay đổi tên của hình ảnh đã lưu trong thư viện. |
| FR-TV-07 | Xóa ảnh | Hệ thống phải cho phép người dùng xóa hình ảnh khỏi thư viện. Sau khi xóa thành công, hệ thống phải cập nhật dung lượng đã sử dụng và loại ảnh khỏi các album có chứa ảnh đó. |
| FR-TV-08 | Tạo album | Hệ thống phải cho phép người dùng tạo album để tổ chức các hình ảnh trong thư viện theo nhu cầu. |
| FR-TV-09 | Xem album | Hệ thống phải cho phép người dùng xem danh sách album và các hình ảnh thuộc từng album. |
| FR-TV-10 | Đổi tên album | Hệ thống phải cho phép người dùng thay đổi tên của album đã tồn tại. |
| FR-TV-11 | Xóa album | Hệ thống phải cho phép người dùng xóa album. Việc xóa album chỉ thay đổi cách tổ chức hình ảnh, không xóa các ảnh gốc trong thư viện. |
| FR-TV-12 | Thêm ảnh vào album | Hệ thống phải cho phép người dùng chọn các hình ảnh đã có trong thư viện và thêm vào album tương ứng. |
| FR-TV-13 | Loại ảnh khỏi album | Hệ thống phải cho phép người dùng loại một hoặc nhiều hình ảnh khỏi album mà không xóa ảnh gốc khỏi thư viện. |
| FR-TV-14 | Xem dung lượng lưu trữ | Hệ thống phải hiển thị dung lượng đã sử dụng và giới hạn dung lượng của gói hiện tại của tài khoản. |
| FR-TV-15 | Cập nhật dung lượng | Hệ thống phải cập nhật dung lượng đã sử dụng sau khi tải ảnh lên hoặc xóa ảnh thành công. |

## 1.2. Yêu cầu phi chức năng

| **Mã** | **Nhóm yêu cầu** | **Đặc tả yêu cầu** |
|---|---|---|
| NFR-01 | Bảo mật | Thông tin trao đổi giữa ứng dụng Android và Backend phải được truyền tải an toàn. |
| NFR-02 | Bảo mật | Thông tin tài khoản và dữ liệu hình ảnh phải được bảo vệ trong quá trình lưu trữ, tránh truy cập trái phép. |
| NFR-03 | Phân quyền | Mọi yêu cầu xem, tải lên, đổi tên, xóa ảnh hoặc quản lý album phải được kiểm tra quyền truy cập theo tài khoản hiện tại. |
| NFR-04 | Tính toàn vẹn dữ liệu | Hệ thống chỉ xác nhận tải ảnh thành công khi tệp đã được lưu hoàn chỉnh; thao tác thất bại không được ghi nhận là đã hoàn thành. |
| NFR-05 | Tính nhất quán dữ liệu | Khi xóa ảnh thành công, thông tin ảnh, quan hệ giữa ảnh và album, cùng dung lượng sử dụng phải được cập nhật nhất quán. |
| NFR-06 | Tính nhất quán dữ liệu | Khi xóa album, hệ thống phải bảo toàn các ảnh gốc trong thư viện. |
| NFR-07 | Khả năng sử dụng | Giao diện cần hiển thị rõ trạng thái đăng nhập, kết quả tải ảnh, trạng thái xử lý ảnh và kết quả các thao tác quản lý. |
| NFR-08 | Khả năng sử dụng | Khi không đủ dung lượng, hệ thống phải thông báo rõ nguyên nhân và hướng dẫn người dùng giải phóng dữ liệu trước khi tải thêm ảnh. |
| NFR-09 | Khả năng tương thích | Ứng dụng phải hoạt động trên các thiết bị sử dụng hệ điều hành Android thuộc phạm vi phiên bản mà nhóm lựa chọn và kiểm thử. |
| NFR-10 | Khả năng phục hồi | Khi kết nối mạng bị gián đoạn hoặc thao tác thất bại, hệ thống phải thông báo trạng thái phù hợp và không được hiển thị thao tác chưa hoàn thành như đã thành công. |
| NFR-11 | Khả năng mở rộng | Cấu trúc quản lý tài khoản, ảnh và album cần cho phép mở rộng số lượng người dùng và dữ liệu mà không làm thay đổi toàn bộ hệ thống. |
| NFR-12 | Khả năng bảo trì | Các chức năng tài khoản, quản lý ảnh và quản lý album cần được tổ chức rõ ràng để thuận tiện cho việc kiểm thử, sửa lỗi và nâng cấp. |

# PHẦN 2. ĐẶC TẢ USE CASE

## 2.1. Xác định các Use Case

| **Mã** | **Tên Use Case** | **Nhóm** |
|---|---|---|
| UC-TK-01 | Đăng ký tài khoản | Tài khoản |
| UC-TK-02 | Đăng nhập | Tài khoản |
| UC-TK-03 | Đăng xuất | Tài khoản |
| UC-TV-01 | Tải ảnh lên | Thư viện ảnh |
| UC-TV-02 | Xem thư viện ảnh và thông tin ảnh | Thư viện ảnh |
| UC-TV-03 | Đổi tên ảnh | Thư viện ảnh |
| UC-TV-04 | Xóa ảnh | Thư viện ảnh |
| UC-TV-05 | Tạo album | Thư viện ảnh |
| UC-TV-06 | Xem album | Thư viện ảnh |
| UC-TV-07 | Đổi tên album | Thư viện ảnh |
| UC-TV-08 | Xóa album | Thư viện ảnh |
| UC-TV-09 | Quản lý ảnh trong album | Thư viện ảnh |
| UC-TV-10 | Xem dung lượng lưu trữ | Thư viện ảnh |

**Tác nhân chính:** Người dùng.

## 2.2. Đặc tả chi tiết Use Case

### UC-TK-01 — Đăng ký tài khoản

| **Thành phần** | **Đặc tả** |
|---|---|
| Tên Use Case | Đăng ký tài khoản |
| Tóm tắt | Cho phép người dùng mới tạo tài khoản để sử dụng ứng dụng và có không gian lưu trữ hình ảnh riêng trên đám mây. |
| Tác nhân | Người dùng mới. |
| Điều kiện tiên quyết | Người dùng chưa đăng nhập và chưa có tài khoản được đăng ký bằng thông tin cung cấp. |
| Kết quả | Tài khoản được tạo thành công và có không gian lưu trữ riêng. |
| Kịch bản chính | 1. Người dùng mở chức năng đăng ký.<br>2. Hệ thống hiển thị biểu mẫu đăng ký.<br>3. Người dùng nhập các thông tin được yêu cầu.<br>4. Người dùng gửi yêu cầu đăng ký.<br>5. Hệ thống kiểm tra tính hợp lệ của thông tin.<br>6. Hệ thống kiểm tra thông tin đăng ký đã tồn tại hay chưa.<br>7. Hệ thống tạo tài khoản và thiết lập không gian lưu trữ riêng.<br>8. Hệ thống thông báo đăng ký thành công. |
| Kịch bản phụ | - Ở bước 5: Người dùng nhập thiếu hoặc sai định dạng thông tin, hệ thống thông báo để nhập lại.<br><br>- Ở bước 6: Thông tin đăng ký đã được sử dụng, hệ thống thông báo và yêu cầu cung cấp thông tin khác.<br><br>- Ở bước 7: Xảy ra lỗi khi tạo tài khoản, hệ thống thông báo đăng ký thất bại và không thông báo thành công khi tài khoản chưa được tạo. |
| Ràng buộc phi chức năng | NFR-01, NFR-02, NFR-07, NFR-10. |

### UC-TK-02 — Đăng nhập

| **Thành phần** | **Đặc tả** |
|---|---|
| Tên Use Case | Đăng nhập |
| Tóm tắt | Cho phép người dùng đã đăng ký xác thực tài khoản để truy cập thư viện ảnh cá nhân. |
| Tác nhân | Người dùng đã đăng ký. |
| Điều kiện tiên quyết | Người dùng đã có tài khoản và hiện chưa đăng nhập. |
| Kết quả | Người dùng được xác thực và có thể truy cập dữ liệu thuộc tài khoản của mình. |
| Kịch bản chính | 1. Người dùng mở chức năng đăng nhập.<br>2. Hệ thống hiển thị biểu mẫu đăng nhập.<br>3. Người dùng nhập thông tin đăng nhập.<br>4. Người dùng gửi yêu cầu đăng nhập.<br>5. Hệ thống kiểm tra thông tin xác thực.<br>6. Hệ thống xác định tài khoản tương ứng và thiết lập phiên truy cập.<br>7. Hệ thống chuyển người dùng đến giao diện thư viện ảnh. |
| Kịch bản phụ | - Ở bước 3: Người dùng bỏ trống hoặc nhập thông tin không hợp lệ, hệ thống yêu cầu nhập lại.<br><br>- Ở bước 5: Thông tin đăng nhập không chính xác, hệ thống thông báo đăng nhập thất bại.<br><br>- Ở bước 5: Không thể kết nối đến Backend, hệ thống thông báo lỗi kết nối và không thiết lập phiên đăng nhập. |
| Ràng buộc phi chức năng | NFR-01, NFR-02, NFR-03, NFR-07, NFR-10. |

### UC-TK-03 — Đăng xuất

| **Thành phần** | **Đặc tả** |
|---|---|
| Tên Use Case | Đăng xuất |
| Tóm tắt | Cho phép người dùng kết thúc phiên truy cập hiện tại để bảo vệ thư viện ảnh cá nhân. |
| Tác nhân | Người dùng đã đăng nhập. |
| Điều kiện tiên quyết | Người dùng đang có phiên đăng nhập hợp lệ. |
| Kết quả | Phiên truy cập hiện tại kết thúc; người dùng phải đăng nhập lại để tiếp tục truy cập dữ liệu cá nhân. |
| Kịch bản chính | 1. Người dùng chọn chức năng đăng xuất.<br>2. Hệ thống tiếp nhận yêu cầu đăng xuất.<br>3. Hệ thống kết thúc phiên truy cập hiện tại.<br>4. Hệ thống chuyển về màn hình đăng nhập. |
| Kịch bản phụ | - Ở bước 2: Xảy ra lỗi khi xử lý yêu cầu đăng xuất, hệ thống thông báo trạng thái phù hợp và không hiển thị kết quả thành công khi phiên truy cập chưa được kết thúc.<br><br>- Nếu phiên truy cập đã hết hiệu lực, hệ thống đưa người dùng về màn hình đăng nhập. |
| Ràng buộc phi chức năng | NFR-01, NFR-02, NFR-07, NFR-10. |

### UC-TV-01 — Tải ảnh lên

| **Thành phần** | **Đặc tả** |
|---|---|
| Tên Use Case | Tải ảnh lên |
| Tóm tắt | Cho phép người dùng chọn hình ảnh từ thiết bị Android và tải lên không gian lưu trữ riêng trên đám mây. |
| Tác nhân | Người dùng đã đăng nhập. |
| Điều kiện tiên quyết | Người dùng đã đăng nhập; thiết bị có kết nối Internet; người dùng có quyền truy cập thư viện ảnh của mình. |
| Kết quả | Ảnh được lưu hoàn chỉnh trong thư viện; dung lượng sử dụng được cập nhật. Trạng thái xử lý phục vụ tìm kiếm được ghi nhận riêng. |
| Kịch bản chính | 1. Người dùng chọn chức năng tải ảnh lên.<br>2. Hệ thống hiển thị giao diện chọn ảnh từ thiết bị.<br>3. Người dùng chọn một hoặc nhiều ảnh cần tải lên.<br>4. Người dùng xác nhận tải ảnh.<br>5. Hệ thống kiểm tra dung lượng còn lại của tài khoản.<br>6. Hệ thống tiếp nhận và tải các ảnh lên kho lưu trữ đám mây.<br>7. Hệ thống ghi nhận thông tin của ảnh đã lưu.<br>8. Hệ thống cập nhật dung lượng đã sử dụng.<br>9. Hệ thống thông báo kết quả tải ảnh và trạng thái xử lý từng ảnh. |
| Kịch bản phụ | - Ở bước 3: Người dùng không chọn ảnh, hệ thống kết thúc thao tác mà không tải lên.<br><br>- Ở bước 5: Dung lượng còn lại không đủ, hệ thống từ chối lưu ảnh và thông báo để người dùng giải phóng dung lượng.<br><br>- Ở bước 6: Kết nối mạng bị gián đoạn hoặc quá trình lưu thất bại, hệ thống thông báo ảnh chưa được tải lên thành công.<br><br>- Ở bước 9: Ảnh đã lưu hoàn chỉnh nhưng còn đang xử lý thông tin phục vụ tìm kiếm, hệ thống thông báo ảnh đã được lưu nhưng chưa sẵn sàng cho truy vấn. |
| Ràng buộc phi chức năng | NFR-01, NFR-02, NFR-03, NFR-04, NFR-05, NFR-07, NFR-08, NFR-10. |

### UC-TV-02 — Xem thư viện ảnh và thông tin ảnh

| **Thành phần** | **Đặc tả** |
|---|---|
| Tên Use Case | Xem thư viện ảnh và thông tin ảnh |
| Tóm tắt | Cho phép người dùng duyệt các ảnh đã lưu và xem thông tin chi tiết của một hình ảnh. |
| Tác nhân | Người dùng đã đăng nhập. |
| Điều kiện tiên quyết | Người dùng đã đăng nhập và có quyền truy cập thư viện ảnh thuộc tài khoản của mình. |
| Kết quả | Danh sách ảnh hoặc thông tin chi tiết của ảnh được hiển thị. |
| Kịch bản chính | 1. Người dùng mở thư viện ảnh.<br>2. Hệ thống kiểm tra quyền truy cập.<br>3. Hệ thống lấy danh sách ảnh thuộc tài khoản hiện tại.<br>4. Hệ thống hiển thị danh sách ảnh.<br>5. Người dùng chọn một ảnh muốn xem.<br>6. Hệ thống hiển thị ảnh và thông tin liên quan, bao gồm tên, dung lượng, thời điểm tải lên và các thông tin metadata có sẵn như thời gian chụp, địa điểm. |
| Kịch bản phụ | - Ở bước 3: Thư viện chưa có ảnh, hệ thống hiển thị trạng thái thư viện trống.<br><br>- Ở bước 5: Ảnh không còn tồn tại hoặc không thuộc tài khoản hiện tại, hệ thống từ chối truy cập và cập nhật danh sách.<br><br>- Ở bước 6: Ảnh không có metadata về thời gian chụp hoặc địa điểm, hệ thống không hiển thị các thông tin này như dữ liệu đã xác định. |
| Ràng buộc phi chức năng | NFR-01, NFR-02, NFR-03, NFR-07, NFR-09, NFR-10. |

### UC-TV-03 — Đổi tên ảnh

| **Thành phần** | **Đặc tả** |
|---|---|
| Tên Use Case | Đổi tên ảnh |
| Tóm tắt | Cho phép người dùng thay đổi tên của một hình ảnh đã lưu trong thư viện. |
| Tác nhân | Người dùng đã đăng nhập. |
| Điều kiện tiên quyết | Người dùng đã đăng nhập; ảnh cần đổi tên tồn tại trong thư viện và thuộc tài khoản hiện tại. |
| Kết quả | Tên ảnh được cập nhật thành công; nội dung hình ảnh gốc không thay đổi. |
| Kịch bản chính | 1. Người dùng mở thư viện ảnh.<br>2. Người dùng chọn ảnh cần đổi tên.<br>3. Người dùng chọn chức năng đổi tên.<br>4. Hệ thống hiển thị tên hiện tại.<br>5. Người dùng nhập tên mới và xác nhận.<br>6. Hệ thống kiểm tra yêu cầu và quyền truy cập ảnh.<br>7. Hệ thống cập nhật tên ảnh.<br>8. Hệ thống thông báo đổi tên thành công. |
| Kịch bản phụ | - Ở bước 5: Người dùng nhập tên không hợp lệ hoặc để trống, hệ thống yêu cầu nhập lại.<br><br>- Ở bước 6: Ảnh không thuộc tài khoản hiện tại hoặc không còn tồn tại, hệ thống từ chối thao tác.<br><br>- Ở bước 7: Xảy ra lỗi cập nhật, hệ thống thông báo thất bại và giữ nguyên tên cũ. |
| Ràng buộc phi chức năng | NFR-01, NFR-02, NFR-03, NFR-05, NFR-07, NFR-10. |

### UC-TV-04 — Xóa ảnh

| **Thành phần** | **Đặc tả** |
|---|---|
| Tên Use Case | Xóa ảnh |
| Tóm tắt | Cho phép người dùng xóa hình ảnh khỏi thư viện cá nhân. |
| Tác nhân | Người dùng đã đăng nhập. |
| Điều kiện tiên quyết | Người dùng đã đăng nhập; ảnh cần xóa tồn tại trong thư viện và thuộc tài khoản hiện tại. |
| Kết quả | Ảnh bị xóa khỏi thư viện và các album có chứa ảnh đó; dung lượng sử dụng được cập nhật sau khi xóa thành công. |
| Kịch bản chính | 1. Người dùng mở thư viện ảnh.<br>2. Người dùng chọn ảnh cần xóa.<br>3. Người dùng chọn chức năng xóa ảnh.<br>4. Hệ thống hiển thị thông tin ảnh được chọn và yêu cầu xác nhận.<br>5. Người dùng xác nhận xóa.<br>6. Hệ thống kiểm tra quyền truy cập và sự tồn tại của ảnh.<br>7. Hệ thống thực hiện xóa ảnh khỏi thư viện và loại bỏ các quan hệ giữa ảnh với album.<br>8. Hệ thống cập nhật dung lượng đã sử dụng.<br>9. Hệ thống thông báo xóa ảnh thành công. |
| Kịch bản phụ | - Ở bước 4: Người dùng hủy thao tác, hệ thống không xóa ảnh.<br><br>- Ở bước 6: Ảnh không tồn tại hoặc không thuộc tài khoản hiện tại, hệ thống từ chối thao tác.<br><br>- Ở bước 7: Xảy ra lỗi khi xóa, hệ thống thông báo thất bại và không ghi nhận thao tác xóa là hoàn thành.<br><br>- Ở bước 8: Nếu việc cập nhật dữ liệu liên quan gặp lỗi, hệ thống phải xử lý để không tạo ra trạng thái thư viện và dung lượng không nhất quán. |
| Ràng buộc phi chức năng | NFR-01, NFR-02, NFR-03, NFR-04, NFR-05, NFR-07, NFR-10. |

### UC-TV-05 — Tạo album

| **Thành phần** | **Đặc tả** |
|---|---|
| Tên Use Case | Tạo album |
| Tóm tắt | Cho phép người dùng tạo album mới để tổ chức các hình ảnh đã lưu trong thư viện. |
| Tác nhân | Người dùng đã đăng nhập. |
| Điều kiện tiên quyết | Người dùng đã đăng nhập và có quyền quản lý thư viện ảnh của mình. |
| Kết quả | Album mới được tạo trong thư viện của tài khoản hiện tại. |
| Kịch bản chính | 1. Người dùng mở chức năng quản lý album.<br>2. Người dùng chọn tạo album mới.<br>3. Hệ thống hiển thị biểu mẫu tạo album.<br>4. Người dùng nhập tên album và xác nhận.<br>5. Hệ thống kiểm tra thông tin và quyền truy cập.<br>6. Hệ thống tạo album mới.<br>7. Hệ thống thông báo tạo album thành công. |
| Kịch bản phụ | - Ở bước 4: Người dùng không nhập tên album hợp lệ, hệ thống yêu cầu nhập lại.<br><br>- Ở bước 5: Yêu cầu không hợp lệ, hệ thống thông báo và không tạo album.<br><br>- Ở bước 6: Xảy ra lỗi lưu dữ liệu, hệ thống thông báo tạo album thất bại. |
| Ràng buộc phi chức năng | NFR-01, NFR-02, NFR-03, NFR-05, NFR-07, NFR-10. |

### UC-TV-06 — Xem album

| **Thành phần** | **Đặc tả** |
|---|---|
| Tên Use Case | Xem album |
| Tóm tắt | Cho phép người dùng xem danh sách album và các hình ảnh được tổ chức trong một album. |
| Tác nhân | Người dùng đã đăng nhập. |
| Điều kiện tiên quyết | Người dùng đã đăng nhập và có quyền truy cập các album thuộc tài khoản hiện tại. |
| Kết quả | Danh sách album hoặc nội dung của album được hiển thị. |
| Kịch bản chính | 1. Người dùng mở mục album.<br>2. Hệ thống kiểm tra quyền truy cập.<br>3. Hệ thống lấy danh sách album của tài khoản hiện tại.<br>4. Hệ thống hiển thị danh sách album.<br>5. Người dùng chọn một album.<br>6. Hệ thống lấy và hiển thị các ảnh thuộc album đã chọn. |
| Kịch bản phụ | - Ở bước 3: Người dùng chưa có album, hệ thống hiển thị danh sách trống.<br><br>- Ở bước 5: Album không còn tồn tại hoặc không thuộc tài khoản hiện tại, hệ thống thông báo và không hiển thị nội dung album.<br><br>- Ở bước 6: Album chưa có ảnh, hệ thống hiển thị album trống. |
| Ràng buộc phi chức năng | NFR-01, NFR-02, NFR-03, NFR-05, NFR-07, NFR-09, NFR-10. |

### UC-TV-07 — Đổi tên album

| **Thành phần** | **Đặc tả** |
|---|---|
| Tên Use Case | Đổi tên album |
| Tóm tắt | Cho phép người dùng thay đổi tên một album đã tồn tại. |
| Tác nhân | Người dùng đã đăng nhập. |
| Điều kiện tiên quyết | Người dùng đã đăng nhập; album cần đổi tên tồn tại và thuộc tài khoản hiện tại. |
| Kết quả | Tên album được cập nhật thành công; các ảnh thuộc album được giữ nguyên. |
| Kịch bản chính | 1. Người dùng mở danh sách album.<br>2. Người dùng chọn album cần đổi tên.<br>3. Người dùng chọn chức năng đổi tên.<br>4. Hệ thống hiển thị tên hiện tại.<br>5. Người dùng nhập tên mới và xác nhận.<br>6. Hệ thống kiểm tra yêu cầu và quyền truy cập.<br>7. Hệ thống cập nhật tên album.<br>8. Hệ thống thông báo đổi tên thành công. |
| Kịch bản phụ | - Ở bước 5: Tên mới không hợp lệ hoặc để trống, hệ thống yêu cầu nhập lại.<br><br>- Ở bước 6: Album không thuộc tài khoản hiện tại hoặc không còn tồn tại, hệ thống từ chối thao tác.<br><br>- Ở bước 7: Xảy ra lỗi cập nhật, hệ thống thông báo thất bại và giữ nguyên tên cũ. |
| Ràng buộc phi chức năng | NFR-01, NFR-02, NFR-03, NFR-05, NFR-07, NFR-10. |

### UC-TV-08 — Xóa album

| **Thành phần** | **Đặc tả** |
|---|---|
| Tên Use Case | Xóa album |
| Tóm tắt | Cho phép người dùng xóa một album không còn sử dụng khỏi thư viện. |
| Tác nhân | Người dùng đã đăng nhập. |
| Điều kiện tiên quyết | Người dùng đã đăng nhập; album cần xóa tồn tại và thuộc tài khoản hiện tại. |
| Kết quả | Album bị xóa khỏi thư viện nhưng các ảnh gốc vẫn được giữ nguyên. |
| Kịch bản chính | 1. Người dùng mở danh sách album.<br>2. Người dùng chọn album cần xóa.<br>3. Người dùng chọn chức năng xóa album.<br>4. Hệ thống thông báo rằng thao tác chỉ xóa album, không xóa ảnh gốc và yêu cầu xác nhận.<br>5. Người dùng xác nhận xóa.<br>6. Hệ thống kiểm tra quyền truy cập và sự tồn tại của album.<br>7. Hệ thống xóa album và các quan hệ giữa album với ảnh.<br>8. Hệ thống thông báo xóa album thành công. |
| Kịch bản phụ | - Ở bước 4: Người dùng hủy thao tác, hệ thống giữ nguyên album.<br><br>- Ở bước 6: Album không thuộc tài khoản hiện tại hoặc không còn tồn tại, hệ thống từ chối thao tác.<br><br>- Ở bước 7: Xảy ra lỗi khi xóa, hệ thống thông báo thất bại và không ghi nhận album đã bị xóa. |
| Ràng buộc phi chức năng | NFR-01, NFR-02, NFR-03, NFR-05, NFR-06, NFR-07, NFR-10. |

### UC-TV-09 — Quản lý ảnh trong album

| **Thành phần** | **Đặc tả** |
|---|---|
| Tên Use Case | Quản lý ảnh trong album |
| Tóm tắt | Cho phép người dùng thêm các ảnh đã có trong thư viện vào album hoặc loại ảnh khỏi album. |
| Tác nhân | Người dùng đã đăng nhập. |
| Điều kiện tiên quyết | Người dùng đã đăng nhập; album và các ảnh được chọn tồn tại, thuộc cùng tài khoản hiện tại. |
| Kết quả | Các quan hệ giữa ảnh và album được cập nhật theo lựa chọn của người dùng. Ảnh gốc vẫn được giữ trong thư viện. |
| Kịch bản chính | 1. Người dùng mở một album.<br>2. Người dùng chọn chức năng quản lý ảnh trong album.<br>3. Hệ thống hiển thị các ảnh hiện có và các ảnh có thể thêm từ thư viện.<br>4. Người dùng chọn thao tác thêm ảnh hoặc loại ảnh khỏi album.<br>5. Người dùng chọn các ảnh tương ứng và xác nhận.<br>6. Hệ thống kiểm tra quyền truy cập đối với album và các ảnh được chọn.<br>7. Hệ thống cập nhật quan hệ giữa ảnh và album.<br>8. Hệ thống hiển thị album sau khi cập nhật. |
| Kịch bản phụ | - Ở bước 4: Người dùng không chọn thao tác hoặc hủy, hệ thống không thay đổi dữ liệu.<br><br>- Ở bước 5: Người dùng không chọn ảnh nào, hệ thống kết thúc thao tác mà không cập nhật.<br><br>- Ở bước 6: Có ảnh hoặc album không thuộc tài khoản hiện tại, hệ thống từ chối thao tác tương ứng.<br><br>- Ở bước 7: Xảy ra lỗi cập nhật, hệ thống thông báo thất bại và giữ nguyên trạng thái trước thao tác. |
| Ràng buộc phi chức năng | NFR-01, NFR-02, NFR-03, NFR-05, NFR-07, NFR-10. |

### UC-TV-10 — Xem dung lượng lưu trữ

| **Thành phần** | **Đặc tả** |
|---|---|
| Tên Use Case | Xem dung lượng lưu trữ |
| Tóm tắt | Cho phép người dùng xem dung lượng đã sử dụng và giới hạn dung lượng của gói hiện tại. |
| Tác nhân | Người dùng đã đăng nhập. |
| Điều kiện tiên quyết | Người dùng đã đăng nhập và có quyền truy cập thông tin dung lượng của tài khoản hiện tại. |
| Kết quả | Thông tin dung lượng đã sử dụng và giới hạn lưu trữ được hiển thị. |
| Kịch bản chính | 1. Người dùng mở mục thông tin dung lượng.<br>2. Hệ thống xác định tài khoản hiện tại.<br>3. Hệ thống lấy dung lượng đã sử dụng và giới hạn của gói hiện tại.<br>4. Hệ thống hiển thị thông tin dung lượng cho người dùng. |
| Kịch bản phụ | - Ở bước 3: Không thể lấy thông tin dung lượng do lỗi kết nối hoặc lỗi hệ thống, hệ thống thông báo không thể tải dữ liệu.<br><br>- Nếu thông tin dung lượng chưa được cập nhật sau một thao tác trước đó, hệ thống cần thông báo trạng thái phù hợp thay vì hiển thị số liệu sai lệch như dữ liệu mới nhất. |
| Ràng buộc phi chức năng | NFR-01, NFR-02, NFR-03, NFR-05, NFR-07, NFR-10. |

## 2.3. Những điểm cần thống nhất trước khi chốt
| **Nội dung** | **Điểm cần làm rõ** |
|---|---|
| Đăng ký | Những trường thông tin bắt buộc là gì? Email, mật khẩu hay còn thông tin khác? |
| Đăng nhập | Người dùng đăng nhập bằng email và mật khẩu hay phương thức khác? |
| Tải ảnh | Có giới hạn dung lượng hoặc định dạng ảnh được tải lên không? |
| Tải nhiều ảnh | Nếu một số ảnh tải thành công, một số ảnh thất bại thì hệ thống xử lý và thông báo thế nào? |
| Đổi tên ảnh/album | Có cho phép hai ảnh hoặc hai album trùng tên trong cùng tài khoản không? |
| Dung lượng | Những loại dữ liệu nào được tính vào dung lượng sử dụng? |