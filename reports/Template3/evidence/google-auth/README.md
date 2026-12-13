# Đăng nhập Google và liên kết tài khoản

Thay đổi trên nhánh `feature/cuong-auth-account-completion`, sau commit `749f894`. Backend và Android đã có luồng Google; người dùng đã thử bằng tài khoản Google thật trên điện thoại và xác nhận không gặp lỗi. Liên kết khi trùng email trên điện thoại còn chờ kiểm tra.

## Phạm vi

- Backend dùng thư viện `google-auth` xác minh chữ ký, issuer, audience, hạn token và email đã xác minh. Test chữ ký dùng khóa RSA/chứng chỉ tổng hợp và chạy verifier thật, không gọi Google.
- API/DB dùng PostgreSQL Supabase trong schema ngẫu nhiên, tự dọn sau test. Google proof được tiêm fixture; không tạo tài khoản Google thật hoặc thay dữ liệu demo.
- Google mới tạo tài khoản không có mật khẩu. Trùng email phải xác nhận bằng mật khẩu cũ; chưa xác nhận thì chưa liên kết/cấp phiên. Challenge tối đa 5 phút, không vượt hạn Google proof, tối đa 5 lần sai, dùng một lần. Link/consume/session cùng giao dịch; lỗi lưu phải rollback toàn bộ.
- Kiểm tra thêm đăng nhập lại theo Google sub, refresh/logout, liên kết đồng thời, đăng ký email chưa xác minh, dữ liệu chờ hết hạn và thư viện/quota sau liên kết. Test tích hợp dùng migration 001–007, Storage/model/OCR fixture, DB thật.
- Android dùng Credential Manager, nút Google và hộp thoại xác nhận. Unit/Compose tiêm kết quả Google/API có nhãn; không chứng minh bộ chọn Google hoặc Google Cloud đã cấu hình đúng.

## Chạy lại

```bash
services/backend/.venv/bin/python -m pytest -c services/backend/pyproject.toml \
  services/backend/tests/auth services/backend/tests/core tests/contract/test_openapi.py -q
services/backend/.venv/bin/python -m pytest -c services/backend/pyproject.toml \
  tests/contract/test_integration.py -k google -q
```

```powershell
cd android
.\gradlew.bat testDebugUnitTest assembleDebug assembleDebugAndroidTest
adb install -r app\build\outputs\apk\debug\app-debug.apk
adb install -r app\build\outputs\apk\androidTest\debug\app-debug-androidTest.apk
adb shell am instrument -w -r -e class vn.group10.photos.feature.auth.GoogleAuthScreenTest vn.group10.photos.test/androidx.test.runner.AndroidJUnitRunner
```

## Kết quả local

- Backend/core/OpenAPI: 245 ca đạt, tính theo kết quả mới nhất của từng ca. Lượt hồi quy đầu có 242 đạt và 2 lỗi fixture thiếu dữ liệu bắt buộc của challenge. Sau khi sửa fixture, chạy lại toàn bộ 30 ca Google đều đạt; thêm 1 ca đối chiếu phản hồi Google thật với schema OpenAPI cũng đạt. Không coi lượt hồi quy đầu là đạt toàn bộ.
- Tích hợp Google → thư viện/quota: 1 ca đạt với DB thật, Storage/model/OCR và Google proof fixture. Tài khoản mới không xem được ảnh người khác; liên kết giữ nguyên ảnh/quota cũ.
- Android: 110 unit test đạt; 22 ca Compose đăng nhập, đăng ký, Google và tài khoản đạt trên `Group10_API36`. Bản dựng `testDebugUnitTest assembleDebug assembleDebugAndroidTest` thành công; nguồn trong bản dựng khớp thư mục làm việc.
- Ruff, kiểm tra phụ thuộc Python và `git diff --check` đạt cho phần thay đổi. SDK Google `1.2.1` đã thử nhưng không tương thích metadata Kotlin; bản cuối dùng `1.1.1` và build đạt.

Tổng hợp, checksum nguồn/APK và phạm vi thay thế nằm trong [verification.json](verification.json); log Compose nằm trong [compose-results.txt](compose-results.txt). Không đưa ID token, mật khẩu, khóa API hoặc DSN vào bằng chứng.

## Cần nghiệm thu tiếp

1. Trên điện thoại, thử email Google trùng tài khoản đã có mật khẩu: Hủy, nhập sai mật khẩu và xác nhận đúng. Kiểm tra ảnh và quota cũ giữ nguyên. Các nhánh này đã kiểm bằng fixture/API/DB, chưa được xác nhận trên thiết bị với Google thật.
2. Khi đổi máy build hoặc khóa ký APK, tạo client Android phù hợp với package và SHA-1 mới; kiểm tra lại luồng Google trên bản APK đó.

Không suy ra các bước còn lại đã đạt từ test fixture hoặc từ lượt đăng nhập thông thường. Hướng dẫn chi tiết nằm ở [README tài khoản Android](../../../../android/app/src/main/java/vn/group10/photos/feature/auth/README.md#google).

## Chuẩn bị điện thoại thật

Đã cài APK cuối lên điện thoại 23113RKC6C và mở ứng dụng. Backend hiện tại dùng schema Supabase test riêng cho lượt Google, có migration 001–007 và gói 100 MiB; dữ liệu demo cũ được giữ nguyên. Kiểm tra liveness/readiness đều HTTP 200, Windows truy cập được Backend và USB chuyển cổng 8000 của điện thoại tới cổng 8008 trên máy. Schema được giữ lại sau khi dừng server để người dùng review, không tự dọn tài khoản Google thật vừa thử.

Chi tiết chuẩn bị ở [phone-setup.json](phone-setup.json) giữ trạng thái trước khi người dùng thao tác. Sau lượt thử được hướng dẫn, người dùng xác nhận không có lỗi. Kiểm tra DB chỉ đọc ghi nhận 2 tài khoản có Google credential, 2 phiên đều đã thu hồi và không còn access session hoạt động tại thời điểm kiểm tra. Không đọc email, tên hoặc token để đưa vào bằng chứng.

Kết quả thủ công và quan sát DB ở [phone-manual-review.json](phone-manual-review.json). Đây là xác nhận của người dùng kèm số liệu DB, không phải một lượt E2E điện thoại tự động; chưa xác nhận nhánh liên kết tài khoản trùng email. `verification.json` vẫn giữ nguyên kết quả local trước lượt thử điện thoại.

## Sửa sau rà soát

- Lưu các `delivery_request_ids` trong challenge đăng ký để phát lại lượt gửi cũ không tạo mã/email mới, kể cả sau restart. Khi đã có lượt mới gửi thành công, trả trạng thái challenge hiện tại; khi lượt mới còn chờ gửi, trả `REGISTRATION_EMAIL_PENDING` và không gọi dịch vụ email. Không đổi hạn mã hoặc bộ đếm nhập sai khi phát lại.
- Sửa mô tả OpenAPI đã lỗi thời về handler Google, bổ sung phản hồi 429 và ví dụ lỗi theo giới hạn IP.
- Đăng nhập email, Google và xác nhận liên kết dùng chung 10 lượt/60 giây/IP theo mặc định, tính cả thành công và sai đầu vào. Bộ đếm RAM dành cho một API worker, được đặt lại khi restart. Header chuyển tiếp chỉ được Uvicorn chấp nhận theo trusted proxy; middleware không tự tin header client.

Đã đạt **221 ca khác nhau** qua các lượt kiểm tra đăng ký/OpenAPI, Google/phiên/giới hạn IP, cấu hình và tích hợp. Ca tái hiện lỗi gửi lại mã trước đây thất bại đã chạy lại đạt. Có kiểm tra cửa sổ trượt, 100 lượt đồng thời, IPv4/IPv6, giới hạn bộ nhớ, header giả và middleware trên app FastAPI thật. Test gửi email dùng mailbox giả; không gửi email thật.

Backend thử trên điện thoại đã được khởi động lại với cùng schema và dữ liệu cũ. Kiểm tra HTTP từ IP loopback riêng xác nhận 10 lượt đầu sai đầu vào trả 422, lượt thứ 11 trả 429 cùng `Retry-After`; refresh và health không bị giới hạn. Không dùng IP của điện thoại cho lượt thử giới hạn này.

Kết quả, phạm vi và checksum nguồn sau sửa nằm trong [auth-hardening.json](auth-hardening.json). Các file bằng chứng trước đó giữ nguyên mốc chạy cũ; 221 ca trên là kiểm thử phần thay đổi, không phải toàn bộ E2E dự án. Chưa kiểm thêm gửi email thật, liên kết Google trùng email trên điện thoại hoặc chức năng thiết lập/đổi/khôi phục mật khẩu.
