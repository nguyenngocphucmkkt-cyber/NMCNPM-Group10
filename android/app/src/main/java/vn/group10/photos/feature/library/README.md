# Thư viện ảnh

Kế thừa repository, UploadCoordinator, ViewModel và màn tải ảnh của Phúc. Chọn ảnh bằng trình chọn tệp của hệ thống, vì Photo Picker xóa GPS và tên gốc nên ảnh không lọc được theo tỉnh. Đã ráp `LibraryFeature.live(Network.client, Network.baseUrl)` vào shell: danh sách → tải ảnh → chi tiết; search/chat/album mở chung màn chi tiết.

Thư viện có phân trang, dung lượng, trạng thái tải/rỗng/lỗi và thumbnail thật qua Coil. Chi tiết hiện ảnh gốc, tên, dung lượng, ngày giờ UTC+7 và tên tỉnh. URL ảnh tải lỗi được xin lại; không lưu URL làm dữ liệu lâu dài. Chỉ poll các ảnh còn bước phân tích PENDING/RUNNING, mỗi 4 giây khi màn đang hiển thị và app ở foreground.

Upload giữ requestId/itemId từ lượt chọn ảnh; thử lại đối chiếu server và giữ ảnh đã lưu. ViewModel sống trong phiên đăng nhập nên upload có thể tiếp tục khi rời màn; rotation giữ trạng thái, đăng xuất/đổi tài khoản hủy store. Không có WorkManager hay phục hồi sau process death.

FakeLibraryRepository vẫn dùng cho test/dev và có nhãn dữ liệu giả. Các test upload/repository hiện có được giữ lại; đã thêm dependency JVM cần thiết. Những kết quả kiểm tra của bản bàn giao 04/12 không thay thế việc kiểm tra bản tích hợp này. Chưa chạy lại Gradle/test/APK trong sandbox; xem `android/README.md`.

Thư viện là tab đầu sau đăng nhập, dùng một app bar chung. Chuyển tab giữ dữ liệu/phân trang và vị trí cuộn; poll chỉ chạy khi màn đang hiện. Chi tiết ảnh theo tỷ lệ tự nhiên, không có nền letterbox, thông tin theo hàng nhãn/giá trị. Lượt UI này chưa chạy lại test.
