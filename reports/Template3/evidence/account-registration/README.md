# Đăng ký tài khoản bằng email

Phần bổ sung U001 sau luồng demo chính. API, giao diện và kiểm thử được thêm trên nền `5c42c68`; thay đổi chưa commit tại thời điểm kiểm tra. Không sửa các kết quả lịch sử của bộ 25 ca T3.

## Luồng đã triển khai

1. Từ Đăng nhập, mở Tạo tài khoản và nhập tên, email, mật khẩu, xác nhận.
2. Backend giữ tên/mật khẩu đã băm trong challenge `REGISTER`, gửi mã sáu chữ số, chưa tạo user hoặc phiên.
3. Người dùng nhập mã hoặc gửi lại sau 60 giây. Mã có hạn 5 phút, tối đa 5 lần sai; gửi lại thay mã cũ.
4. Xác minh thành công tạo user và credential nguyên tử, xóa dữ liệu chờ rồi trở về Đăng nhập. Tài khoản mới đăng nhập bằng email/mật khẩu đã đăng ký.

Hạn mức lấy từ gói `REGISTRATION_PLAN_ID` có sẵn; mặc định là gói Demo. Bộ test DB dùng hạn mức fixture 10 MiB, độc lập với profile demo 100 MiB.

## Kiểm chứng

- Bộ tài khoản/nền/hợp đồng: **215 ca đạt, 2 skip** handler Google chưa triển khai, 297,77 giây. Sau khi giữ giới hạn 5 lần sai xuyên các lượt gửi lại trong cùng challenge, chạy lại bản cuối đạt **123 ca, 2 skip**, 104,61 giây, gồm 25 ca đăng ký/gateway và kiểm tra OpenAPI. Các ca bao phủ rollback khi ghi credential lỗi, xác minh đồng thời, giới hạn sai mã, hết hạn, gửi lại và khôi phục lượt gửi sau mất phản hồi.
- Một ca tích hợp bổ sung đạt trong 55,76 giây: đăng ký → xác minh → login → thư viện rỗng/quota riêng → không mở được ảnh của tài khoản khác. App dùng đủ migration 001–007.
- PostgreSQL/Supabase là thật trong schema tạm do fixture tạo/dọn. Email dùng mailbox giả và HTTP mock của Resend; ca liên module dùng Storage/model/OCR fixture có nhãn. Không gửi email ra ngoài và không thao tác ảnh demo của người dùng.
- Android dựng app/test APK bằng Gradle Windows trên bản sao NTFS: **99 unit test, 18 ca Compose đạt**, gồm 7 ca đăng ký và 11 ca hồi quy đăng nhập/tài khoản. Ca mới kiểm cả đăng ký lại sau khi mất phản hồi rồi mã hết hạn và điều hướng từ Đăng nhập. Kết quả, phạm vi, checksum nguồn và APK của bản cuối nằm trong [verification.json](verification.json).

Lệnh Backend từ gốc repo:

```bash
services/backend/.venv/bin/python -m pytest -c services/backend/pyproject.toml services/backend/tests/auth services/backend/tests/core tests/contract/test_openapi.py tests/contract/test_collection.py -q
services/backend/.venv/bin/python -m pytest -c services/backend/pyproject.toml tests/contract/test_integration.py -q -k registered_account
```

Android: `testDebugUnitTest assembleDebug assembleDebugAndroidTest`, sau đó chạy instrumentation cho `RegistrationScreenTest`, `AuthScreenTest`, `AccountScreenTest`.

## Chưa nghiệm thu email thật

Người dùng xác nhận chưa có cấu hình Resend và sẽ thiết lập sau. Cần điền `RESEND_API_KEY`, `EMAIL_FROM`, `EMAIL_CODE_SECRET` vào `.env` local, bảo đảm gói đăng ký đã được seed rồi khởi động lại Backend. Thiếu cấu hình, API trả 503 và app giữ biểu mẫu; không báo gửi mã thành công giả.

Sau khi cấu hình, thử một địa chỉ email thật do người dùng sở hữu: nhận mã, gửi lại mã, nhập sai mã rồi xác minh đúng, đăng nhập và kiểm tra thư viện/quota. Chưa chạy đăng ký trên điện thoại thật hoặc qua HTTPS/ngrok trong lượt này. Đổi mật khẩu và quên mật khẩu chưa được triển khai.
