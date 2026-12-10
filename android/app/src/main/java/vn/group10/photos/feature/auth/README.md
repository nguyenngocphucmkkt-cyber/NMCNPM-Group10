# Đăng nhập và tài khoản

Màn đăng nhập gửi email/mật khẩu tới `POST auth/login`. Mỗi trường báo thiếu riêng và bỏ thông báo đó khi người dùng nhập lại. Phím Next chuyển từ email sang mật khẩu; bàn phím mật khẩu dùng chế độ Password, phím Done gửi đăng nhập. Trong lúc gửi, hai trường và nút đăng nhập bị khóa để tránh gửi trùng.

- HTTP 401: “Email hoặc mật khẩu không đúng.”; HTTP 429: đề nghị thử lại sau.
- Mất kết nối: giữ nội dung nhập và cho thử lại, không mở thư viện. Sửa thông tin sẽ xóa thông báo lỗi cũ.
- Thành công: xóa mật khẩu khỏi trạng thái trước khi công bố phiên và mở tab Thư viện. Token nằm trong RAM; tiến trình bị hủy thì đăng nhập lại. Không có nút Google vì Backend chưa triển khai.
- Tài khoản đọc tên/email từ `GET me`. Đăng xuất gọi `POST auth/logout`, sau đó xóa đúng phiên hiện tại kể cả khi mất mạng. Phản hồi đăng xuất muộn của A không xóa phiên B mới.

## Kết quả review giai đoạn 3

Đã build APK app/test và chạy đạt **67 unit test** bằng Gradle Windows/JBR 25.0.3, compileSdk 36. Trong đó có 11 ca AuthViewModel, 4 ca AccountViewModel, 1 ca repository và 6 ca interceptor phiên. Các ca JVM dùng phản hồi mẫu/MockWebServer; không thay bằng chứng UI hoặc Supabase thật.

Build được chạy trên bản sao NTFS vì Gradle Windows không tạo được FileHasher trên đường dẫn WSL UNC. Checksum các file tài khoản trong bản build đã đối chiếu với workspace. Chi tiết ở `reports/Template3/evidence/android-auth/`.

Đã chạy đạt **6 test Compose** với phản hồi mẫu và **3 ca Android qua HTTP thật** trên `Group10_API36` (Google APIs x86_64, API 36). Ba ca gồm mất kết nối, sai mật khẩu và A/B đăng nhập → thư viện → refresh → tài khoản → đăng xuất. Các ca online dùng Backend ghép thật với schema Supabase riêng, TLS `verify-full`; tài khoản/mật khẩu tổng hợp được dọn sau lượt thử. Các ca không thuộc cờ môi trường đang chạy được ghi là bỏ qua, không tính vào số đạt.

Emulator API 37 trước đó lỗi Package Manager. Máy ảo API 36 được tạo qua terminal và giữ lại để chạy tiếp. Ảnh màn đăng nhập và kết quả từng ca nằm trong thư mục bằng chứng. Trên điện thoại 23113RKC6C, Android 16/API 36, đã đạt 6 ca Compose, ca mất mạng và ca sai mật khẩu qua API thật. Ca A/B đăng nhập → refresh → đăng xuất tự động hết thời gian chờ, chưa có kết quả hoàn tất. Người dùng đã xác nhận đạt cả 7 mục thử thủ công, gồm đăng nhập/đăng xuất, đổi tài khoản và làm mới phiên; đây là xác nhận của người dùng, không phải kết quả instrumentation. Xem `phone-manual-review.json` trong thư mục bằng chứng. Chưa kiểm đăng nhập Google.

## Chạy lại

Từ thư mục `android` trên máy có JDK/SDK phù hợp:

```powershell
.\gradlew.bat testDebugUnitTest assembleDebug assembleDebugAndroidTest
.\gradlew.bat connectedDebugAndroidTest '-Pandroid.testInstrumentationRunnerArguments.class=vn.group10.photos.feature.auth.AuthScreenTest'
```

`AuthScreenTest` kiểm các điều khiển Compose thật với phản hồi đăng nhập mẫu: thông báo trường trống, lỗi 401, mất mạng/thử lại, trạng thái đang gửi và thao tác bàn phím. Mặc định `AuthSupabaseTest` bỏ qua các ca chưa bật cờ môi trường.

### Android với Backend/Supabase thật

1. Cấu hình `.env` local có DB test/CA; trong `android/local.properties` dùng `API_BASE_URL=http://localhost:8000/v1/` rồi build/cài app và test APK.
2. Từ gốc repo, chạy helper dưới đây với một đường dẫn file mới, riêng tư, ngoài repository. Helper tạo schema 001–007 và A/B tổng hợp; Ctrl+C sẽ xóa file mật khẩu và schema đó.

```bash
services/backend/.venv/bin/python tests/contract/run_android_auth_backend.py --credentials-file /tmp/group10-auth-unique.json --port 8000
```

3. Nối cổng và chuyển nội dung file qua stdin vào thư mục riêng của app; không đưa mật khẩu vào tham số instrumentation hoặc Git. Lệnh dưới đây dùng Bash với `adb` đã có trong PATH:

```bash
adb reverse tcp:8000 tcp:8000
adb shell run-as vn.group10.photos mkdir -p files
adb shell run-as vn.group10.photos dd of=files/auth-e2e.json < /tmp/group10-auth-unique.json
adb shell run-as vn.group10.photos chmod 600 files/auth-e2e.json
adb shell am instrument -w -r -e class vn.group10.photos.feature.auth.AuthSupabaseTest -e authSupabase 1 vn.group10.photos.test/androidx.test.runner.AndroidJUnitRunner
```

Ca online kiểm sai mật khẩu và A → thư viện → refresh → tài khoản → logout → B. Refresh được kích hoạt bằng access token cố ý không hợp lệ trong RAM của test; refresh token và API/DB vẫn thật, không phải chờ 15 phút. Test không in token/mật khẩu và tự xóa file trong app sau khi chạy xong lớp.

Để kiểm lỗi mạng thật trước khi gửi, bỏ riêng mapping `tcp:8000`, chuyển lại file riêng tư rồi chạy cùng lớp với `-e authOffline 1`. App phải ở lại màn đăng nhập và cho thử lại. Sau lượt thử gỡ mapping do mình tạo và dừng helper để dọn schema; không thay thiết lập mạng của điện thoại.
