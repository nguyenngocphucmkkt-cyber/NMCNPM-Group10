# Đăng nhập và tài khoản

Màn đăng nhập gửi email/mật khẩu tới `POST auth/login`. Mỗi trường báo thiếu riêng và bỏ thông báo đó khi người dùng nhập lại. Phím Next chuyển từ email sang mật khẩu; bàn phím mật khẩu dùng chế độ Password, phím Done gửi đăng nhập. Có nút Hiện/Ẩn mật khẩu; mặc định mật khẩu được che. Trong lúc gửi, hai trường và nút đăng nhập bị khóa để tránh gửi trùng.

## Tạo tài khoản

Nút **Tạo tài khoản** mở biểu mẫu tên, email, mật khẩu và xác nhận. App kiểm từng trường trước khi gửi; Backend vẫn kiểm tra độc lập. Khi API xác nhận gửi email, app xóa mật khẩu khỏi trạng thái và mở màn nhập mã sáu chữ số. Nút gửi lại có đếm ngược 60 giây; mã hết hạn hoặc sai đủ 5 lần thì cho đăng ký lại. Xác minh thành công trở về Đăng nhập, điền sẵn email và không tự đăng nhập.

RequestId được giữ khi thử lại do mất phản hồi, đổi khi sửa thông tin hoặc bắt đầu một lượt gửi mã mới. Mật khẩu, mã và thông tin chờ nằm trong RAM, không lưu vào saved state/preferences. Đổi màn hoặc hoàn tất sẽ xóa dữ liệu nhạy cảm. Luồng gọi `auth/register`, `auth/register/resend`, `auth/register/verify`; không dùng Supabase Auth.

Cần Backend có Resend/email gửi và bí mật HMAC để nhận mã thật. Khi thiếu cấu hình, app hiện thông báo từ Backend và giữ biểu mẫu để thử lại. Hồ sơ kiểm thử nằm ở [đăng ký tài khoản](../../../../../../../../../../reports/Template3/evidence/account-registration/README.md). Đổi mật khẩu và khôi phục mật khẩu chưa được triển khai.

## Google

Người dùng đã thử đăng nhập Google trên điện thoại 23113RKC6C với Backend/Supabase thật và xác nhận không gặp lỗi. DB test ghi nhận 2 tài khoản Google và 2 phiên đã thu hồi. Đây là kết quả thử thủ công; nhánh liên kết email trùng trên điện thoại chưa được xác nhận. Xem [bằng chứng điện thoại](../../../../../../../../../../reports/Template3/evidence/google-auth/phone-manual-review.json).

Nút **Tiếp tục với Google** mở Credential Manager để chọn tài khoản. ID token được gửi tới `POST auth/google`, không lưu vào tệp hoặc saved state. Google mới tạo tài khoản và đăng nhập trong cùng lượt, không cần nhập mật khẩu ứng dụng. Người dùng hủy chọn Google thì trở lại biểu mẫu, không gọi Backend.

Nếu Backend trả `LINK_REQUIRED`, app mở hộp thoại email che một phần và mật khẩu tài khoản hiện có. **Liên kết và đăng nhập** gửi `linkChallengeId` và mật khẩu tới `POST auth/google/link`; chưa thành công thì chưa mở thư viện. **Hủy** xóa trạng thái chờ trong app và không liên kết. Mật khẩu sai được nhập lại; challenge hết hạn hoặc đủ 5 lần sai thì đăng nhập Google lại. HTTP 401 từ hai API Google không kích hoạt refresh phiên cũ.

Backend giới hạn chung đăng nhập email, Google và xác nhận liên kết ở mức mặc định 10 lượt/60 giây/IP. Khi nhận HTTP 429, app hiển thị thông báo chờ rồi thử lại; không tự gửi lại hoặc refresh token. Giới hạn này độc lập với tối đa 5 mật khẩu sai trong từng challenge liên kết.

Thiết lập trong cùng Google Cloud project:

1. Giữ OAuth client loại **Web application** làm audience của ID token. Đặt client ID công khai đó vào `GOOGLE_WEB_CLIENT_ID` trong `android/local.properties`; Backend thêm cùng giá trị vào `GOOGLE_OAUTH_CLIENT_IDS`. Không đưa client secret vào Android.
2. Tạo OAuth client loại **Android** cho package `vn.group10.photos` và SHA-1 của khóa ký APK. Lấy SHA-1 trên máy build bằng `keytool -list -v -alias androiddebugkey -keystore "$HOME/.android/debug.keystore" -storepass android`. Mỗi máy có thể có khóa debug khác; APK release cần client tương ứng với khóa release.
3. Nếu consent screen đang Testing, thêm tài khoản dùng thử vào danh sách test users. Bảo đảm thiết bị có Google Play services và tài khoản Google, rồi build lại APK sau khi đổi `local.properties`.
4. Kiểm tra Google mới → thư viện riêng → tài khoản → đăng xuất → đăng nhập lại. Với email đã có mật khẩu, thử Hủy, sai mật khẩu, rồi xác nhận liên kết và kiểm tra ảnh cũ vẫn còn.

Google ID SDK ghim `1.1.1` để tương thích Kotlin của project; `1.2.1` dùng metadata Kotlin mới hơn và không build được với compiler hiện tại. Credential Manager dùng `1.6.0`. Không bỏ qua kiểm tra metadata của compiler. Hướng dẫn chính thức: [Credential Manager với Google](https://developer.android.com/identity/sign-in/credential-manager-siwg). Bằng chứng và phần chưa kiểm: [Google auth](../../../../../../../../../../reports/Template3/evidence/google-auth/README.md).

- HTTP 401: “Email hoặc mật khẩu không đúng.”; HTTP 429: đề nghị thử lại sau.
- Mất kết nối: giữ nội dung nhập và cho thử lại, không mở thư viện. Sửa thông tin sẽ xóa thông báo lỗi cũ.
- Thành công: xóa mật khẩu khỏi trạng thái trước khi công bố phiên và mở tab Thư viện. Token nằm trong RAM; tiến trình bị hủy thì đăng nhập lại.
- Tài khoản đọc tên/email từ `GET me`, dung lượng từ `GET me/quota`. Hiển thị phần đã dùng, hạn mức, còn lại và phần đang giữ cho upload. Tải quota lỗi vẫn giữ số liệu cũ; khi chưa có dữ liệu thì hiện trạng thái chưa tải được, không thay bằng 0.
- Có nút tải lại thông tin. Lỗi hồ sơ không chặn tải quota; phản hồi muộn của phiên A không được ghi vào màn của B. Đăng xuất gọi `POST auth/logout`, sau đó xóa đúng phiên hiện tại kể cả khi mất mạng. Phản hồi đăng xuất muộn của A không xóa phiên B mới.

## Giao diện cho mốc tích hợp 11/12

Hai màn tham khảo prototype Đăng nhập và Tài khoản trong Template2 §5.2.1/§5.2.6: nền xanh–tím nhạt, khối nhập liệu bo góc, nút đăng nhập chuyển màu và thẻ hồ sơ. Có bảng màu tối theo thiết bị; nội dung cuộn được khi mở bàn phím hoặc màn hình nhỏ. `AuthAppearance.kt` áp dụng màu trong feature tài khoản, không đổi theme, app bar hoặc thanh điều hướng chung.

Hồ sơ và quota dùng dữ liệu API. API hiện chưa trả tổng số ảnh nên màn này chưa hiển thị số ảnh. Google dùng màn đăng nhập; thao tác sửa hồ sơ và mật khẩu chưa triển khai.

Đợt bàn giao 11/12 đã chạy đạt **3 ca trên emulator với Backend/Supabase thật** sau thay đổi giao diện: sai mật khẩu, mất kết nối và A/B đăng nhập → refresh → hồ sơ/quota → đăng xuất. Ca A/B mất 21,336 giây, xác nhận quota 100 MiB cho cả hai tài khoản. Chưa có điện thoại kết nối trong lượt này nên chưa xác nhận lại timeout instrumentation trên máy thật; cần thử thêm qua HTTPS/ngrok của máy demo.

Đợt giao diện đã build app/test APK, chạy đạt **86 unit test** và **11 ca Compose** trên `Group10_API36`; hai ca có ảnh chạy lại ở chế độ tối cũng đạt. Các ca này dùng dữ liệu tổng hợp/MockWebServer. Ảnh sáng/tối, phạm vi và ghi nhận môi trường nằm ở [bằng chứng giao diện](../../../../../../../../../../reports/Template3/evidence/android-auth-ui/README.md). Kết quả Backend/Supabase thật sau đợt giao diện được ghi riêng trong [bàn giao 11/12](../../../../../../../../../../reports/Template3/evidence/auth-handoff/README.md).

## Kết quả kiểm thử trước đợt hoàn thiện giao diện (09–10/12)

Đã build APK app/test và chạy đạt **67 unit test** bằng Gradle Windows/JBR 25.0.3, compileSdk 36. Trong đó có 11 ca AuthViewModel, 4 ca AccountViewModel, 1 ca repository và 6 ca interceptor phiên. Các ca JVM dùng phản hồi mẫu/MockWebServer; không thay bằng chứng UI hoặc Supabase thật.

Build được chạy trên bản sao NTFS vì Gradle Windows không tạo được FileHasher trên đường dẫn WSL UNC. Checksum các file tài khoản trong bản build đã đối chiếu với workspace. Chi tiết ở `reports/Template3/evidence/android-auth/`.

Đã chạy đạt **6 test Compose** với phản hồi mẫu và **3 ca Android qua HTTP thật** trên `Group10_API36` (Google APIs x86_64, API 36). Ba ca gồm mất kết nối, sai mật khẩu và A/B đăng nhập → thư viện → refresh → tài khoản → đăng xuất. Các ca online dùng Backend ghép thật với schema Supabase riêng, TLS `verify-full`; tài khoản/mật khẩu tổng hợp được dọn sau lượt thử. Các ca không thuộc cờ môi trường đang chạy được ghi là bỏ qua, không tính vào số đạt.

Emulator API 37 trước đó lỗi Package Manager. Máy ảo API 36 được tạo qua terminal và giữ lại để chạy tiếp. Ảnh màn đăng nhập và kết quả từng ca nằm trong thư mục bằng chứng. Trên điện thoại 23113RKC6C, Android 16/API 36, đã đạt 6 ca Compose, ca mất mạng và ca sai mật khẩu qua API thật. Ca A/B đăng nhập → refresh → đăng xuất tự động hết thời gian chờ, chưa có kết quả hoàn tất. Người dùng đã xác nhận đạt cả 7 mục thử thủ công, gồm đăng nhập/đăng xuất, đổi tài khoản và làm mới phiên; đây là xác nhận của người dùng, không phải kết quả instrumentation. Xem `phone-manual-review.json` trong thư mục bằng chứng. Chưa kiểm đăng nhập Google.

## Chạy lại

Từ thư mục `android` trên máy có JDK/SDK phù hợp:

```powershell
.\gradlew.bat testDebugUnitTest assembleDebug assembleDebugAndroidTest
.\gradlew.bat connectedDebugAndroidTest '-Pandroid.testInstrumentationRunnerArguments.class=vn.group10.photos.feature.auth.AuthScreenTest,vn.group10.photos.feature.auth.AccountScreenTest'
```

`AuthScreenTest` gồm 7 ca Compose với phản hồi đăng nhập mẫu: thông báo trường trống, lỗi 401, mất mạng/thử lại, trạng thái đang gửi, thao tác bàn phím và ẩn/hiện mật khẩu. `AccountScreenTest` gồm 4 ca với dữ liệu tổng hợp: thiếu quota không hiện 0, giữ quota cũ khi lỗi, thử lại và đăng xuất. Thêm instrumentation argument `captureAuthUi=1` để hai ca tương ứng chụp ảnh dữ liệu tổng hợp vào thư mục riêng của app. Mặc định `AuthSupabaseTest` bỏ qua các ca chưa bật cờ môi trường.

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

Ca online kiểm sai mật khẩu và A → thư viện → refresh → tài khoản → logout → B. Màn tài khoản phải tải được tên, email và quota từ API; schema mới chưa có ảnh nên dung lượng đã dùng là 0. `quotaBytes` trong fixture do helper ghi theo hạn mức của hai tài khoản thử. Refresh được kích hoạt bằng access token cố ý không hợp lệ trong RAM của test; refresh token và API/DB vẫn thật, không phải chờ 15 phút. Test không in token/mật khẩu và tự xóa file trong app sau khi chạy xong lớp.

Ca A/B cuộn tới trường nhập/nút đăng xuất và chờ refresh hoàn tất trước khi kiểm hồ sơ. Dấu mốc chỉ gồm tên bước, chỉ số A/B và thời gian được ghi vào file riêng `files/auth-e2e-trace.jsonl`; không chứa email, mật khẩu hoặc token. Khi timeout, đọc file bằng `adb exec-out run-as vn.group10.photos cat files/auth-e2e-trace.jsonl`, rồi xóa sau khi lưu bằng chứng. Khi chạy riêng từng phương thức, chuyển lại fixture trước mỗi lần vì `AfterClass` đã xóa file cũ.

Để kiểm lỗi mạng thật trước khi gửi, bỏ riêng mapping `tcp:8000`, chuyển lại file riêng tư rồi chạy cùng lớp với `-e authOffline 1`. App phải ở lại màn đăng nhập và cho thử lại. Sau lượt thử gỡ mapping do mình tạo và dừng helper để dọn schema; không thay thiết lập mạng của điện thoại.
