# Review Android · Đăng nhập và phiên

Giai đoạn 3 trên nhánh `feature/supabase-auth-verification`, commit nền `6863ea2`; thay đổi đang local, chờ review.

## Thay đổi

- Thông báo thiếu email/mật khẩu được xóa riêng khi người dùng nhập lại trường đó; sửa thông tin cũng bỏ lỗi server cũ.
- Email có phím Next; mật khẩu dùng bàn phím Password và phím Done để gửi. Đang gửi thì khóa trường nhập và tránh gửi lặp.
- Bổ sung điểm tiêm phụ thuộc để kiểm tra trạng thái đăng nhập và đăng xuất; mặc định vẫn gọi repository/Network thật. Đăng xuất chỉ xóa phiên mà màn hình đang giữ, không xóa phiên B do phản hồi A đến muộn.
- Kiểm repository giữ nguyên khoảng trắng của mật khẩu và chỉ trim email.

## Kết quả đã chạy

| Phần | Kết quả | Bằng chứng |
|---|---|---|
| Toàn bộ unit test Android | 67 đạt, 0 lỗi, 0 skip | [unit-tests.json](unit-tests.json) |
| Tài khoản | 11 ca AuthViewModel, 4 ca AccountViewModel, 1 ca repository nằm trong 67 ca trên | Mã test trong `android/app/src/test/.../feature/auth/` |
| Refresh và phạm vi phiên | 6 ca interceptor nằm trong 67 ca trên: refresh đồng thời, từ chối token, giữ phiên khi server bận, chặn dùng nhầm tài khoản | `SessionInterceptorTest` |
| APK app và test APK | Build thành công với compileSdk 36, Gradle 9.6.0 và JBR 25.0.3 | [verification.json](verification.json) |
| Compose UI với phản hồi mẫu | 6 đạt, 0 bỏ qua | [ui-fixtures.json](ui-fixtures.json) |
| Mất kết nối từ Android | 1 đạt; 2 ca online bỏ qua theo cờ môi trường | [ui-supabase-offline.json](ui-supabase-offline.json) |
| Android gọi Backend/Supabase thật | 2 đạt: sai mật khẩu; A/B đăng nhập → thư viện → refresh → tài khoản → logout. Ca offline bỏ qua theo cờ môi trường | [ui-supabase-online.json](ui-supabase-online.json) |
| Màn đăng nhập sạch | Chụp từ app trên emulator; nhãn và nút hiển thị đầy đủ | [login.png](login.png) |

Build dùng bản sao source trên NTFS vì Gradle Windows lỗi FileHasher khi build trực tiếp trên UNC của WSL. Checksum source trong bản build đã đối chiếu với workspace. Không commit APK, SDK, cache Gradle hoặc cấu hình local.

## Môi trường và phạm vi kiểm tra

Emulator `Group10_API36` được tạo qua terminal với Google APIs x86_64 revision 7, RAM 3 GiB và 2 CPU. Đã xác nhận boot hoàn tất và Package Manager hoạt động trước khi cài APK/chạy instrumentation. Máy ảo API 37 trước đó lỗi `system_server`/Package Manager; kết quả cuối ở trên được chạy lại trên API 36.

Helper Backend tạo schema Supabase riêng, chạy migration 001–007 và hai tài khoản tổng hợp. App gọi API qua `adb reverse tcp:8000 tcp:8000`; ca offline gỡ riêng mapping này. Refresh được kích hoạt bằng access token cố ý không hợp lệ trong RAM; refresh token, API và DB vẫn thật. Xem cách chạy lại trong `android/app/src/main/java/vn/group10/photos/feature/auth/README.md`.

Các kết quả emulator ở trên chỉ nghiệm thu phần tài khoản và chuyển màn liên quan. Chưa kiểm Google hoặc toàn luồng upload → tìm kiếm → trợ lý từ Android. Kết quả Storage thật ở giai đoạn 2 là phép kiểm riêng qua HTTP, không tính thành UI upload đạt.

Backend test, schema Supabase, file mật khẩu tạm và mapping ADB đã được dọn. Giữ emulator `Group10_API36` ở màn đăng nhập để review và sử dụng tiếp. Không thay AVD cũ. Kết quả cleanup nằm trong `verification.json`.

## Kiểm tra trên điện thoại thật

Thiết bị 23113RKC6C, Android 16/API 36, arm64-v8a; dùng đúng APK đã đối chiếu checksum ở trên.

| Phần | Kết quả | Bằng chứng |
|---|---|---|
| Compose UI với phản hồi mẫu | 6 đạt | [phone-ui-fixtures.json](phone-ui-fixtures.json) |
| Mất kết nối thật | 1 đạt | [phone-supabase-offline.json](phone-supabase-offline.json) |
| Sai mật khẩu qua Backend/Supabase | 1 đạt | [phone-supabase-online.json](phone-supabase-online.json) |
| A/B đăng nhập → refresh → đăng xuất tự động | Chưa hoàn tất: instrumentation vượt thời gian chờ 100 giây | [phone-verification.json](phone-verification.json) |
| Kiểm thử thủ công trên điện thoại | Người dùng xác nhận đạt 7 mục đã hướng dẫn | [phone-manual-review.json](phone-manual-review.json) |

Ban đầu HyperOS ghi `MIUILOG- Permission Denied Activity` khi bộ test mở màn hình. Người dùng bật thêm **USB debugging (Security settings)**; lượt Compose sau đó đạt. Các ca API được chạy riêng từng phương thức bằng `-e class <tên lớp>#<tên phương thức>`, mở app lên trước mỗi lượt; ca cuối chưa có kết quả hoàn tất, không tính là đạt.

Đã tạo hai tài khoản tạm riêng và kiểm login, `/me`, logout qua HTTP đạt; không thay mật khẩu A/B demo. Người dùng xác nhận các mục thử thủ công đều đạt. Không có phép đo độc lập thời gian chờ/token xoay trong ca refresh thủ công; trạng thái ca tự động chưa hoàn tất vẫn được giữ nguyên.

Sau xác nhận, đã dừng Backend thử, gỡ mapping USB và xóa các file mật khẩu tạm. Giữ nguyên schema test và dữ liệu người dùng đã tạo: **3 ảnh, 1 hội thoại**; không xóa đối tượng Storage. Helper có bước xóa schema khi dừng bình thường nên lượt này dừng riêng tiến trình mà không chạy bước đó để bảo toàn dữ liệu. Chi tiết postflight nằm trong `phone-verification.json`.
