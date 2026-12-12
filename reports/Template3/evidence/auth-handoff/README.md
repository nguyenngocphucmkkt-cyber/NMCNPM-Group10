# Bàn giao tài khoản và nền Backend · 11/12/2026

Nhánh `feature/cuong-auth-backend-completion`, commit nền `c78bbfa`. Các runner và thay đổi đợt 4 còn ở working tree tại thời điểm kiểm thử. Thời gian ghi nhận chính dùng UTC+7; dấu mốc gốc trong instrumentation dùng ISO UTC và `elapsedMs` để đối chiếu thời gian chờ.

| Phạm vi | Kết quả | Bằng chứng |
|---|---|---|
| Tài khoản trên app tích hợp, Uvicorn/HTTP và Supabase thật | 36/36 kiểm tra đạt; migration 001–007 chạy lại không trùng, seed giữ mật khẩu, A/B, login/me/refresh/logout và lỗi xác thực | [integrated-auth.json](integrated-auth.json) |
| Phiên và SSE qua socket HTTP thật, Supabase thật | 30/30 kiểm tra đạt; quyền A/B, heartbeat, reconnect, token hết hạn/thu hồi, refresh và trạng thái sau khởi động lại | [session-sse.json](session-sse.json) |
| Android API 36 trên emulator, app → Backend → Supabase thật | 3 ca đạt: sai mật khẩu, mất kết nối và A/B đăng nhập → refresh → hồ sơ/quota → đăng xuất | [android-real-api.json](android-real-api.json) |
| Hồi quy Backend auth/core và hợp đồng/tích hợp | 194 ca đạt, 2 skip handler Google chưa triển khai; 762,94 giây | Lệnh và phạm vi bên dưới |
| Giao diện tài khoản và test JVM của đợt 3 | 86 unit test và 11 ca Compose đạt; hai ca chạy lại ở chế độ tối cũng đạt, không tính thêm thành ca mới | [Bằng chứng giao diện](../android-auth-ui/README.md) |

Ca A/B cuối chạy trong 21,336 giây. Cả hai tài khoản thử đều tải được quota 100 MiB, chưa có ảnh nên đã dùng 0 byte. Test cuộn tới trường nhập/nút đăng xuất, chờ refresh thật hoàn tất và ghi dấu mốc từng bước vào file riêng của app. File bằng chứng giữ các dấu mốc này, không giữ thông tin đăng nhập hoặc token.

## Chạy lại

Từ gốc repository, với `.env` local có DB test và CA hợp lệ:

```bash
services/backend/.venv/bin/python tests/contract/run_integrated_auth_acceptance.py --output reports/Template3/evidence/auth-handoff/integrated-auth.json
services/backend/.venv/bin/python tests/contract/run_session_sse_acceptance.py
services/backend/.venv/bin/python -m pytest -c services/backend/pyproject.toml services/backend/tests/auth services/backend/tests/core tests/contract/test_openapi.py tests/contract/test_integration.py -q
```

Lượt pytest dùng DB Supabase trong schema riêng. Các ca liên module trong `test_integration.py` dùng Storage trên đĩa, LLM theo mẫu, encoder fixture qua HTTP và OCR tra bảng; chúng không thay bằng chứng Storage/OpenAI/PE-Core thật. Ruff và `git diff --check` cũng đạt. Không chạy lại toàn bộ test tìm kiếm local/worker/model trong lượt hồi quy này.

Android dùng helper và các bước trong [README tài khoản](../../../../android/app/src/main/java/vn/group10/photos/feature/auth/README.md). Test APK được dựng trên bản sao NTFS bằng Gradle Windows/JBR vì Gradle Windows không làm việc được với đường dẫn WSL UNC. Đã đối chiếu nguồn tài khoản, interceptor phiên và instrumentation với bản sao build; checksum APK và nguồn nằm trong JSON. APK thử trỏ `http://localhost:8000/v1/`, cần `adb reverse` tới Backend thử; đây chưa phải APK trỏ tới máy demo qua HTTPS.

## Phạm vi và dọn dữ liệu

- Hai runner HTTP và helper Android dùng schema Supabase ngẫu nhiên, tài khoản/mật khẩu tổng hợp, TLS `verify-full`. Không sửa schema demo `public` hoặc ảnh của người dùng. Đã kiểm tra lại DB: cả bốn schema của các lượt thử đợt 4 đã được dọn; schema lưu dữ liệu từ lần kiểm thử điện thoại trước vẫn còn.
- Đã dừng Backend tạm, xóa fixture mật khẩu local và hai file riêng trong app, gỡ mapping ADB do lượt này tạo và tắt emulator. AVD được giữ để chạy lại.
- SSE dùng tiến độ request tổng hợp ghi qua hàm nền; không thực thi album/worker. Poll/heartbeat thử là 0,25/1 giây, khác mặc định 1/15 giây. Mô phỏng hết hạn bằng thời điểm hết hạn của phiên thử trong DB, không đổi đồng hồ máy.
- Khởi động lại app và pool xác nhận dữ liệu request/cursor còn bền vững. Lượt này không mô phỏng kill đột ngột giữa một tác vụ nghiệp vụ và không chứng minh tự tiếp tục tác vụ đó.
- Ca Android refresh cố ý thay access token trong RAM bằng giá trị không hợp lệ; refresh token, việc xoay token và API/DB vẫn thật. Ca mất mạng gỡ mapping loopback, không đổi Wi-Fi hoặc dữ liệu di động.

## Phần cần phối hợp tiếp

| Nội dung | Trạng thái / người phối hợp |
|---|---|
| Chạy lại ca A/B trên điện thoại thật sau thay đổi UI | Chưa có điện thoại nối trong lượt này. Bằng chứng đạt thủ công 09–10/12 vẫn là lịch sử; chưa kết luận timeout instrumentation trên máy thật đã hết. Cương phối hợp người giữ thiết bị. |
| Đường HTTPS/ngrok trên máy demo và ngắt/nối mạng di động | Chưa chạy trong lượt này. Cương và Phúc kiểm tra khi máy demo bật; không dùng kết quả loopback để thay thế. |
| Màu nền tài khoản với theme/app bar/thanh điều hướng chung | Feature tài khoản đã chỉnh theo prototype; Huy cần review phần giao diện chung để thống nhất. |
| U018 mất mạng sau khi ghi một phần album; xóa hội thoại khi đang xử lý | Còn nghiệm thu đầy đủ trên máy demo với Quân. SSE lưu được trạng thái không đồng nghĩa tác vụ nghiệp vụ đã phục hồi được sau crash. |
| Upload bị bỏ dở, quota đang giữ và cleanup tệp sau restart | Cương phối hợp Phúc đối chiếu vòng đời upload/cleanup; không nằm trong các kiểm tra phiên/SSE này. Bằng chứng Storage thật trước đó ở [auth-backend](../auth-backend/README.md). |
| Google, đăng ký và khôi phục mật khẩu | Chưa có handler trong lát cắt demo. Google có hợp đồng `planned`; không hiển thị là tính năng chạy được. |

Các mô tả bàn giao cũ trong README Backend đã được cập nhật: router miền, adapter Assistant, hạn mức dùng chung và migration 007 đều đã có trong code. RateLimiter còn nằm trong RAM và app vẫn chạy một API worker; việc gọi model/LLM trong giao dịch DB vẫn cần lưu ý khi tăng tải.
