# Đăng nhập và tài khoản

Login chỉ gửi email và password tới `POST auth/login`. UI có trạng thái đang gửi, sai thông tin, quá nhiều lần và mất kết nối. Không có nút Google vì backend chưa hỗ trợ.

Tài khoản đọc tên/email từ `GET me`. Đăng xuất gọi `POST auth/logout` rồi xóa phiên kể cả khi API lỗi. Token nằm trong RAM; người dùng đăng nhập lại sau khi tiến trình bị hủy. Rotation giữ màn đang nhập, mật khẩu được xóa sau khi đăng nhập thành công.

Test MockWebServer kiểm tra body login theo ví dụ hợp đồng. Chưa chạy được Gradle trong sandbox; xem README Android.

Màn đăng nhập dùng app bar chung và chỉ có email/mật khẩu. Sau đăng nhập mở tab Thư viện; không còn nút Tìm kiếm trên màn đăng nhập.
