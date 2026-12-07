# feature/library · Ngọc Phúc

Màn Thư viện, Tải ảnh, Chi tiết ảnh cho U006/U007/U015. MVVM/Repository; không sửa Gradle, `core/` hay navigation.

> AI agent hỗ trợ viết ngày 04/12/2026. Cập nhật tối 04/12: đã ghép thử với Gradle shell của Huy (e625945) ngoài working tree; `:app:compileDebugKotlin` đạt trên Windows, gồm cả `ApiLibraryRepository`, ViewModel và Compose. `testDebugUnitTest`/`assembleDebug` chưa có kết quả vì lỗi môi trường JdkImageTransform với đường dẫn tiếng Việt, và Gradle chưa có dependency test ở mục "Huy cần ráp" bên dưới. Phần Kotlin thuần chạy bằng kotlinc + shim JUnit ngoài repo: `UploadCoordinatorTest` 8 và `UploadRetryRegressionTest` 6 đạt (không phải Gradle). Chi tiết và lệnh tự chạy: `docs/demo-runbook-phuc.md` mục 16.

| Thư mục | Nội dung |
|---|---|
| `model/` | DTO hiển thị, `UploadSession` (requestId/itemId sinh một lần khi chọn ảnh), `UploadPlanner` (chỉ gửi mục chưa lưu/lỗi), `AnalysisState` phân biệt "đã lưu" với "tìm được". |
| `domain/UploadCoordinator.kt` | Giữ chỗ cả lô → PUT tuần tự từng mục. "Thử lại" luôn đối chiếu lô với server bằng cùng requestId rồi gửi mọi mục server còn PENDING/FAILED (kể cả PUT mất mạng trước khi tới server, hay giữ chỗ mất phản hồi); không gửi lại STORED, không tranh UPLOADING. Thuần JVM. |
| `data/ApiLibraryRepository.kt` | OkHttp + `org.json`, stream byte từ `UploadSource` với Content-Length đúng; lỗi `{code,message,retryable}`; mất mạng → `NETWORK_ERROR` retryable. |
| `data/ContentUriUploadSource.kt` | Đọc Uri của Photo Picker, lấy tên/kích thước. |
| `data/FakeLibraryRepository.kt` | **FAKE** cho dev/test; UI hiện băng "Dữ liệu giả". |
| `ui/` | `LibraryViewModel`, `UploadViewModel`, `PhotoDetailViewModel`, các composable với ô thay thế thumbnail. |
| `LibraryFeature.kt` | Điểm ráp: `live(client, baseUrl)` / `fakeForDevelopment()`, 3 route. |

> Review 04/12 tối (AI agent): `UploadCoordinator` loại tệp không phải JPEG/PNG trước khi giữ chỗ (Backend từ chối cả lô nếu có), chặn lô >100 mục; enum lạ trả `BAD_RESPONSE`. Kotlin thuần 17/17 qua kotlinc + shim, chưa chạy Gradle (runbook mục 18).

## Huy cần ráp

1. Dependency app: OkHttp, kotlinx-coroutines-android, lifecycle-viewmodel-ktx/compose, activity-compose (Photo Picker), Compose Material3; thư viện tải ảnh (ví dụ Coil) để truyền slot `thumbnail`/`image` từ URL ký.
2. `testImplementation("org.json:json:<phiên bản>")` và `com.squareup.okhttp3:mockwebserver`, `kotlinx-coroutines-test`, JUnit4 cho `src/test` (android.jar chỉ có stub org.json).
3. `LibraryFeature.live(coreOkHttpClient, baseUrl)` với client đã gắn access token và header `ngrok-skip-browser-warning`; baseUrl kết thúc `/v1/`.
4. Navigation: `library` → `LibraryScreen`; `library/upload` → `UploadScreen(describe = ContentUriUploadSource(resolver)::describe)`; `library/photo/{photoId}` → `PhotoDetailScreen`. Màn chi tiết mở từ search/chat dùng cùng route và xin URL mới theo `photoId`.

## Còn thiếu

- Chưa có cache theo tài khoản; khi đăng xuất, ViewModel bị hủy cùng graph nên không giữ dữ liệu của tài khoản cũ (cần Huy xác nhận scope ViewModel theo phiên).
- Upload chạy trong `viewModelScope`; rời màn thì dừng. Có thể chuyển sang WorkManager sau mốc chính.
- Chưa có test instrumented (`androidTest`) vì chưa có thiết bị/shell.
