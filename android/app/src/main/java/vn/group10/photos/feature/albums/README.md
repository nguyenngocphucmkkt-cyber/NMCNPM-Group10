# Album

Danh sách và chi tiết dùng phân trang của server, 30 mục/trang. Có tạo album kèm chọn ảnh, đổi tên, thêm/gỡ ảnh, xóa qua hộp xác nhận. Xóa album không xóa ảnh gốc. Thumbnail và chi tiết dùng URL mới từ API ảnh.

Mỗi thao tác giữ một body có requestId trong ViewModel. Khi mất phản hồi, nút gửi lại phát đúng body cũ; khóa chỉnh sửa tới khi biết kết quả. Lỗi trùng tên, ảnh không khả dụng và lỗi khác được báo bằng tiếng Việt. ViewModelStore theo phiên ngăn dữ liệu tài khoản cũ xuất hiện khi đổi tài khoản.

Test JVM dùng ví dụ hợp đồng và MockWebServer cho phân trang, CRUD, các lỗi nghiệp vụ và body phát lại. Chưa chạy Gradle/test trong sandbox.

Danh sách hiện ảnh bìa (hoặc ô trống), tên, số ảnh và ngày tạo. App bar chung hiện tên album/màn tạo-sửa; Back về danh sách rồi Thư viện. Bottom bar giữ dữ liệu/phân trang, lựa chọn và vị trí cuộn. Lượt UI này chưa chạy lại test.
