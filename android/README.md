# Ứng dụng Android

Kotlin, Jetpack Compose Material 3, MVVM/Repository. compileSdk 36, minSdk 26, targetSdk 35. Hợp đồng ở `contracts/openapi/`, ví dụ ở `contracts/examples/`; hành vi thực tế đối chiếu `services/backend/api/`.

Sau đăng nhập, app mở tab Thư viện. Material 3 NavigationBar có năm mục kèm icon: Thư viện, Tìm kiếm, Album, Trợ lý, Tài khoản. Mỗi tab giữ ViewModel, dữ liệu đang nhập và vị trí cuộn khi chuyển tab. Back và mũi tên trên app bar đóng chi tiết ảnh/tải ảnh hoặc màn con album trước, sau đó về Thư viện; Back ở Thư viện rời app. Màn đăng nhập hỗ trợ email/mật khẩu, tạo tài khoản và Google; không có lối vào Tìm kiếm trước đăng nhập. Một app bar chung hiển thị tiêu đề hiện tại.

## Cấu hình và chạy

Tạo `android/local.properties` trên máy chạy, không đưa tài khoản hay token vào file:

```properties
sdk.dir=C:/Users/<user>/AppData/Local/Android/Sdk
API_BASE_URL=https://<api-host>/v1/
GOOGLE_WEB_CLIENT_ID=<web-client-id>.apps.googleusercontent.com
```

Chấp nhận HTTPS hoặc `http://localhost:<port>/v1/`. Mọi host HTTP khác bị từ chối khi cấu hình Gradle. Cleartext chỉ được mở cho localhost trong manifest debug; bản release vẫn chặn HTTP. Không dùng `10.0.2.2`.

Google cần OAuth client Android theo package và SHA-1 khóa ký APK, cùng project với Web client ID. Xem [hướng dẫn Google và liên kết](app/src/main/java/vn/group10/photos/feature/auth/README.md#google). Thiếu Web client ID vẫn build được nhưng nút Google sẽ báo chưa cấu hình.

```powershell
$env:JAVA_HOME = 'C:/Program Files/Android/Android Studio/jbr'
.\gradlew.bat testDebugUnitTest assembleDebug
adb install -r app\build\outputs\apk\debug\app-debug.apk
.\gradlew.bat connectedDebugAndroidTest
```

## Phiên và dữ liệu

- Token chỉ nằm trong RAM. Người dùng **đăng nhập lại sau khi tiến trình ứng dụng bị hủy**. Không lưu mật khẩu/token vào preferences, file hay saved state.
- Một OkHttpClient dùng chung cho API và Coil. Bearer và `ngrok-skip-browser-warning` chỉ gắn cho đúng origin API (scheme/host/port); không chuyển tiếp redirect. URL ảnh trên host khác không nhận các header này. Coil không có cache đĩa; khóa cache RAM chứa phạm vi phiên.
- Một lần 401 chỉ refresh tối đa một lần và phát lại một lần. Khóa dùng chung giữ trọn lần gọi refresh, tránh dùng lại refresh token đã xoay. Refresh thất bại hoặc lần phát lại vẫn 401 thì xóa phiên.
- ViewModelStore riêng cho từng phiên; đổi tài khoản hoặc đăng xuất hủy store cũ. Rotation giữ ViewModel, nội dung nhập và thao tác đang chờ. Read/write timeout 90 giây.
- Thư viện/chi tiết cập nhật các ảnh còn PENDING/RUNNING mỗi 4 giây khi màn hình đang hiển thị và app ở foreground. Chat tra yêu cầu RUNNING theo cùng chu kỳ. Ảnh tải lỗi được xin URL mới một lần, sau đó có nút thử lại.
- RequestId được tạo cho từng thao tác và giữ nguyên cùng body khi gửi lại. Confirm mất phản hồi sẽ tra `GET requests/{requestId}`; chỉ khi 404 mới phát lại confirm cũ. Retry phần lỗi luôn dùng mã yêu cầu thực thi gốc. Album chỉ được ghi sau xác nhận.
- Ngày giờ hiển thị theo UTC+7, `dd/MM/yyyy HH:mm`. Bộ lọc ngày mở Material 3 DatePicker, hiện `dd/MM/yyyy` và có nút xóa; giá trị gửi API vẫn là `yyyy-MM-dd`.

## Giao diện

- PhotoTheme dùng tông xanh teal cho sáng/tối theo hệ thống. enableEdgeToEdge và màu icon hệ thống theo theme giúp đọc status bar trên cả hai nền.
- Tìm kiếm có form gọn, lựa chọn Ngày tải lên / Ngày chụp và grid kết quả ba cột. Lịch sử hiện tên tỉnh và ngày dd/MM/yyyy; không thay nhầm từ khóa OCR là số thành tên tỉnh.
- Chat có gợi ý bấm được, ô nhập cùng hàng với nút gửi icon (contentDescription “Gửi”), tự cuộn đến nội dung mới và hiện “Trợ lý đang xử lý…” khi chờ. Ảnh giữ số thứ tự; checkbox đề xuất nằm trên góc thumbnail.
- “Cuộc trò chuyện mới” làm trống giao diện; hội thoại mới chỉ được tạo khi gửi tin đầu. Hành động này bị khóa trong lúc xử lý, khi còn request chưa rõ kết quả hoặc khi thực thi đang RUNNING. Không xóa lịch sử trên server hay tự xác nhận/hủy đề xuất cũ.
- Chi tiết ảnh hiển thị tỷ lệ tự nhiên không có nền letterbox, thông tin theo hàng nhãn/giá trị. Album có ảnh bìa, tên, số ảnh và ngày tạo.

## Kiểm thử

Test JVM dùng MockWebServer và body từ `contracts/examples`, gồm refresh đồng thời, chặn rò token, album, gửi lại tin nhắn, phục hồi confirm, retry mã gốc và chuyển tài khoản. Bổ sung test ngày/lịch sử dễ đọc và cuộc trò chuyện mới không làm mất request đang chờ. SearchNavigationTest đăng nhập bằng Network.update trước khi chọn tab, kiểm tra đổi tài khoản và giữ nội dung qua chuyển tab/Back; trạng thái chưa đăng nhập được kiểm tra bằng SearchScreen độc lập. SearchHttpTest vẫn kiểm tra OCR và kết quả rỗng trên API fixture, render trực tiếp grid trong vùng có chiều cao hữu hạn.

E2E thật chỉ chạy khi có `e2e=1`, dùng tài khoản từ instrumentation args. Tài khoản cần có ảnh biển đã phân tích và còn hạn mức tìm kiếm. Test tạo một album tên duy nhất và để lại album đó để kiểm tra.

1. Đặt `API_BASE_URL=http://localhost:8000/v1/` rồi build debug.
2. Chạy `adb reverse tcp:8000 tcp:8000` cho emulator/thiết bị nối tới API trên máy.
3. Truyền thông tin đăng nhập từ môi trường local, không lưu trong source:

```powershell
.\gradlew.bat connectedDebugAndroidTest `
  '-Pandroid.testInstrumentationRunnerArguments.class=vn.group10.photos.PhotoAppE2eTest' `
  '-Pandroid.testInstrumentationRunnerArguments.e2e=1' `
  "-Pandroid.testInstrumentationRunnerArguments.email=$env:DEMO_EMAIL" `
  "-Pandroid.testInstrumentationRunnerArguments.password=$env:DEMO_PASSWORD"
```

Luồng: đăng nhập → tab Thư viện có ảnh → tab Tìm kiếm tìm “biển” → tab Trợ lý tìm biển và lập đề xuất album → xác nhận → tab Album mở album có ảnh → tab Tài khoản đăng xuất. Test chọn mục NavigationBar theo nhãn có hành động click, và bấm nút gửi icon bằng contentDescription “Gửi”.

Chạy lại unit test và build APK trên phiên bản chuẩn bị commit. Kiểm thử JVM dùng máy chủ giả không thay thế việc chạy E2E trên emulator hoặc điện thoại với API thật.
