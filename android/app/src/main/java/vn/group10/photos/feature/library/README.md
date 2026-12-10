# Thư viện ảnh

Thư viện gồm danh sách ảnh, tải ảnh và chi tiết ảnh. Người dùng chọn ảnh bằng trình chọn tệp của hệ thống để giữ tên gốc và metadata dùng cho bộ lọc tỉnh. Tìm kiếm, trợ lý và album dùng chung màn chi tiết. App khởi tạo kết nối qua `LibraryFeature.live(Network.client, Network.baseUrl)`.

Thư viện có phân trang, dung lượng, trạng thái tải/rỗng/lỗi và thumbnail qua Coil. Chi tiết hiện ảnh gốc, tên, dung lượng, ngày giờ UTC+7 và tên tỉnh. Component ảnh quản lý URL có hạn và xin lại khi tải lỗi. Thông tin phân tích được cập nhật mỗi 4 giây khi màn đang hiển thị và app ở foreground, tối đa 10 ảnh mỗi lượt và luân phiên các ảnh còn PENDING/RUNNING. Lỗi cập nhật metadata không che ảnh đã tải.

Upload giữ requestId/itemId từ lượt chọn ảnh; thử lại đối chiếu server và giữ ảnh đã lưu. ViewModel sống trong phiên đăng nhập nên upload có thể tiếp tục khi rời màn; rotation giữ trạng thái, đăng xuất/đổi tài khoản hủy store. Không có WorkManager hay phục hồi sau process death.

Ảnh không đọc được thông tin sẽ được báo số lượng để chọn lại. Khi ảnh nguồn mất hoặc quyền đọc bị thu hồi trong lúc tải, app báo chọn lại ảnh và không cho thử lại cùng nguồn đó. Lỗi mạng vẫn cho gửi lại cùng mã yêu cầu.

Thư viện là tab đầu sau đăng nhập và dùng app bar chung. Chuyển tab giữ dữ liệu, phân trang và vị trí cuộn. Chi tiết ảnh giữ tỷ lệ tự nhiên, thông tin theo hàng nhãn/giá trị.

`FakeLibraryRepository` và `fakeForDevelopment()` phục vụ test hoặc giao diện phát triển có nhãn dữ liệu giả. App dùng repository HTTP. Cách chạy kiểm thử và cấu hình kết nối nằm trong `android/README.md`.
