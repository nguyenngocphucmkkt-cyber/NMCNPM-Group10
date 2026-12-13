# Hoàn thiện màn Đăng nhập và Tài khoản · 11/12/2026

Nguồn chạy là nhánh `feature/cuong-auth-backend-completion`, sau commit `330723e`; phần giao diện đang chờ review. SHA-256 source, APK và ảnh trong [verification.json](verification.json).

| Kiểm tra | Kết quả | Phạm vi |
|---|---|---|
| Build app và test APK | Đạt | Windows/JBR, Gradle 9.6.0, compileSdk 36; bản sao NTFS. Đối chiếu đủ 11 file Kotlin của feature tài khoản với workspace. |
| Unit test | 86 đạt, không bỏ qua | MockWebServer/dữ liệu mẫu; gồm tải quota, giữ số liệu cũ khi lỗi, không gửi trùng và bỏ phản hồi muộn sau đổi phiên. |
| Compose chế độ sáng | 11/11 đạt | `AuthScreenTest` 7 ca và `AccountScreenTest` 4 ca trên `Group10_API36`, Android API 36. |
| Compose chế độ tối | 2/2 lượt chạy lại đạt | Hai ca có ảnh của Đăng nhập/Tài khoản; vẫn là 11 ca riêng biệt, không cộng thành 13 ca. |

## Ảnh giao diện

| Màn | Sáng | Tối |
|---|---|---|
| Đăng nhập trong bộ Compose | [Ảnh sáng](login-light.png) | [Ảnh tối](login-dark.png) |
| Tài khoản: giữ quota cũ khi mất kết nối | [Ảnh sáng](account-light.png) | [Ảnh tối](account-dark.png) |

[Màn Đăng nhập trong shell app](login-shell.png) hiển thị cả app bar chung. Các ảnh Compose chỉ chụp nội dung feature, không bao gồm thanh hệ thống hoặc điều hướng chung.

Tài khoản trong ảnh dùng dữ liệu tổng hợp: 5 MiB đã dùng, 2 MiB đang giữ cho upload, hạn mức 10 MiB và còn 3 MiB. Đây không phải thay đổi hạn mức demo 100 MiB. Dòng mất kết nối là tình huống được giả lập để kiểm tra giữ số liệu cũ.

## Chạy lại và giới hạn

Lệnh build/test trong README của `android/.../feature/auth/`. Bản build thử dùng `API_BASE_URL=http://localhost:8000/v1/`; không dùng APK này để suy ra đã kết nối máy chủ demo qua ngrok. Instrumentation argument `captureAuthUi=1` bật chụp ảnh dữ liệu tổng hợp vào thư mục riêng của app.

Các ca này không nghiệm thu đăng nhập Google, Supabase thật hoặc điện thoại thật. Kiểm tra phiên qua HTTP thật và luồng điện thoại tiếp tục ở đợt 4. Theme, app bar và thanh điều hướng chung chưa đổi trong đợt này.

Sau khi đổi theme, emulator từng hiện cảnh báo “System UI isn’t responding”. Chọn Wait rồi kiểm tra lại thấy màn Đăng nhập hiển thị bình thường; đây là ghi nhận riêng của môi trường, không tính thành một ca kiểm thử tài khoản đạt thêm.
