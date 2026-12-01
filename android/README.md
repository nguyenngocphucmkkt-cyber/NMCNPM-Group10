# Ứng dụng Android

Kotlin, Jetpack Compose, MVVM/Repository, minSdk 26. Retrofit/OkHttp gọi REST `/v1`, OkHttp SSE nhận sự kiện. Hợp đồng API ở [contracts/](../contracts/README.md), phân công ở [bàn giao Template3 §3, §5](../docs/TEMPLATE3-HANDOFF.md).

## Chủ sở hữu

| Đường dẫn | Chủ |
|---|---|
| Gradle wrapper, `settings.gradle.kts`, `app/build.gradle.kts`, `core/` (navigation, network, session hooks) | Huy |
| `feature/auth/` | Cương |
| `feature/library/` | Phúc |
| `feature/search/` | Huy |
| `feature/albums/`, `feature/assistant/` | Quân |

Package gốc `vn.group10.photos`. Test đặt trong `app/src/test` và `app/src/androidTest` theo cùng package của feature.

```text
android/
  app/src/main/java/vn/group10/photos/
    core/
    feature/{auth,library,search,albums,assistant}/
  app/src/{test,androidTest}/java/vn/group10/photos/...
```

## Quy ước

- Mỗi feature chỉ sửa package của mình. Cần đăng ký màn hình hoặc dependency vào `core/` thì gửi hàm khởi tạo và ghi dòng cần thêm trong PR; Huy ráp.
- Base URL và OAuth client ID công khai lấy từ `local.properties` hoặc biến build, không hard-code và không đưa khóa bí mật vào app.
- Khi phát triển UI có thể dùng fake repository; bằng chứng kiểm thử phải ghi rõ đang chạy fake hay API thật.
- Không commit `.gradle/`, `build/`, `local.properties`, keystore hay APK.

## Lệnh

```powershell
.\gradlew.bat testDebugUnitTest assembleDebug
adb install -r app\build\outputs\apk\debug\app-debug.apk
.\gradlew.bat connectedDebugAndroidTest   # khi có thiết bị
```
