# Backend · phần của Cương

Phạm vi theo [bàn giao Template3](../../docs/TEMPLATE3-HANDOFF.md): tài khoản, cấu hình, DB, request/idempotency và SSE. Mã thư viện, tìm kiếm, album, tác nhân, LLM và Android thuộc các owner khác.

## Bản hiện tại

- Hợp đồng [root.yaml](../../contracts/openapi/root.yaml), [common.yaml](../../contracts/openapi/common.yaml), [auth.yaml](../../contracts/openapi/auth.yaml). Cả 13 endpoint tài khoản/nền đã có handler và ví dụ thành công, lỗi, gồm đăng ký/gửi lại mã/xác minh, đăng nhập email/Google, liên kết Google, refresh, logout, me, tra request, SSE và health.
- Backend giữ phiên của ứng dụng. Mật khẩu Argon2id, access token tối đa 15 phút, refresh token xoay trong phiên tối đa 7 ngày. DB chỉ giữ hash token. Dùng lại refresh token đã xoay sẽ thu hồi cả phiên, kể cả khi API trả lỗi.
- Migration `001` tạo extension và bảng tài khoản; `002` tạo request, cursor SSE và mapping mã yêu cầu thay thế. Runner có khóa, giao dịch riêng cho từng migration và checksum không phụ thuộc LF/CRLF.
- Có seed A/B chạy lại được, không ghi đè mật khẩu cũ; quota và mật khẩu đọc từ cấu hình local. Script kiểm tra/tạo bucket riêng tư chỉ chạy khi có `-EnsureBucket`.

Đăng ký và xác minh email cần cấu hình Resend để nhận mã thật. Google đã có Backend và Android; người dùng đã thử trên điện thoại với Backend/Supabase thật và xác nhận không gặp lỗi. Luồng trùng email/liên kết chưa được xác nhận trên điện thoại thật. Khôi phục/đổi mật khẩu chưa có handler. Không dùng Supabase Auth thay BackendAuthAdapter. Các bằng chứng 03–11/12 bên dưới thuộc từng lượt chạy trước khi bổ sung đăng ký/Google; không suy ra chúng đã kiểm chức năng mới.

### Đăng ký bằng email

- `POST /v1/auth/register`: nhận `requestId`, tên, email, mật khẩu và xác nhận. Tên được trim, tối đa 100 ký tự; email trim/chuyển chữ thường; mật khẩu ít nhất 8 ký tự có hoa, thường và số. Email đã dùng trả `EMAIL_IN_USE`.
- Thông tin chờ nằm trong `email_verifications` với purpose `REGISTER`. Chưa có dòng `users` hoặc phiên trước xác minh; `pending_registration` giữ tên và Argon2id password hash. Mã sáu chữ số được dẫn xuất bằng HMAC từ bí mật máy chủ và nonce ngẫu nhiên; DB chỉ giữ HMAC kiểm chứng, nonce và trạng thái gửi. Điều này cho phép thử lại đúng email sau restart mà không lưu mã thô. Resend nhận idempotency key theo nonce; lời gọi email không giữ connection/giao dịch DB.
- `POST /v1/auth/register/resend`: nhận `challengeId`, `requestId`; gửi mới cách ít nhất 60 giây, thay mã và đặt hạn mới 5 phút, giữ nguyên số lần nhập sai trong challenge. Giữ requestId khi thử lại vì mất phản hồi; dùng requestId mới cho lượt gửi lại mới. Challenge đã hết hạn yêu cầu đăng ký lại.
- `POST /v1/auth/register/verify`: nhận `challengeId` và mã. Sai mã lưu số lần dù phản hồi lỗi; đủ 5 lần thì vô hiệu. Đúng mã ghi user/credential và tiêu thụ mã trong cùng giao dịch. Không tự cấp phiên; người dùng trở về đăng nhập.
- `payload` bổ sung `delivery_nonce`, `delivery_request_id`, `delivery_request_ids`, `delivery_state` (`PENDING`/`SENT`). Danh sách `delivery_request_ids` giữ các mã yêu cầu đã xử lý trong challenge, kể cả sau restart. Phát lại lượt cũ trả trạng thái hiện tại, không đổi mã, gia hạn hoặc gửi thêm email; nếu lượt mới chưa gửi xong, trả `REGISTRATION_EMAIL_PENDING`. Chỉ chấp nhận xác minh sau khi xác nhận gửi thành công. Hết hạn được vô hiệu khi truy cập và dọn nền mỗi 60 giây; payload/code hash được xóa. Không sửa migration đã áp dụng.
- Tài khoản mới dùng `REGISTRATION_PLAN_ID`, mặc định là gói Demo đã seed; Backend không tự tạo hoặc thay hạn mức gói. Khi dùng profile demo đã chốt, hạn mức là 100 MiB. Bộ test dùng gói fixture riêng.

Cấu hình trong `.env` local: `RESEND_API_KEY`, `EMAIL_FROM`, `EMAIL_CODE_SECRET` (bí mật ngẫu nhiên ít nhất 32 byte, giữ ổn định qua restart). Không đặt bí mật vào Android. Thiếu cấu hình trả 503, không báo đăng ký thành công giả. Nếu đổi bí mật HMAC, các mã đang chờ sẽ không xác minh được; dọn challenge và yêu cầu đăng ký lại. Định dạng request gửi email theo [Resend Send Email](https://resend.com/docs/api-reference/emails/send-email).

Kiểm thử: `services/backend/.venv/bin/python -m pytest -c services/backend/pyproject.toml services/backend/tests/auth/test_registration.py -q`. Test dùng PostgreSQL trong schema tạm và mailbox giả; không gửi email thật. Xem [hồ sơ đăng ký](../../reports/Template3/evidence/account-registration/README.md) để biết kết quả và phạm vi đã kiểm.

### Đăng nhập Google và liên kết tài khoản

- `POST /v1/auth/google` nhận `idToken`. Backend xác minh bằng chứng Google rồi cấp phiên ứng dụng. Khi email đã có tài khoản nhưng chưa liên kết Google, trả `409 LINK_REQUIRED` kèm `linkChallengeId`, `maskedEmail`, `expiresAt`; chưa tạo liên kết hoặc cấp phiên.
- `POST /v1/auth/google/link` nhận `linkChallengeId` và mật khẩu tài khoản hiện có. Thành công mới liên kết và cấp phiên. Challenge hạn tối đa 5 phút, không vượt hạn ID token, tối đa 5 lần sai và dùng một lần; việc ghi liên kết, tiêu thụ challenge và tạo phiên phải cùng giao dịch.
- Hai API không nhận email, ownerId hoặc Google sub do client tự khai. Hợp đồng có ví dụ token Google sai, mật khẩu sai, challenge hết hạn/không hợp lệ/đủ số lần sai và danh tính đã thuộc tài khoản khác. `LINK_REQUIRED` dùng schema riêng vì có thêm dữ liệu challenge ngoài lỗi chung; không chứa token phiên.

Backend dùng `google-auth` để xác minh chữ ký, issuer, audience, hạn dùng và `email_verified=true`. Danh sách audience lấy từ `GOOGLE_OAUTH_CLIENT_IDS` (Web client ID, phân cách bằng dấu phẩy). Chứng chỉ Google được cache theo HTTP; mỗi lời gọi lấy chứng chỉ có timeout 10 giây, thực hiện ngoài giao dịch DB. Không dùng `tokeninfo` cho luồng đăng nhập.

Tài khoản mới dùng cùng `REGISTRATION_PLAN_ID` với đăng ký email và không có mật khẩu. Nếu có đăng ký email chưa xác minh, vô hiệu dữ liệu chờ đó, không lấy mật khẩu của lần đăng ký chưa xác minh gắn vào tài khoản Google. Danh tính đã liên kết luôn được tra bằng `sub`, không đổi email tài khoản theo claim mới.

Challenge dùng purpose `LINK_GOOGLE`, lưu `google_sub`, `google_email`, `google_verified_at`, `proof_expires_at` trong JSONB; không lưu ID token. Khóa theo Google sub → email → tài khoản → challenge để xử lý đồng thời. Mật khẩu sai vẫn ghi bộ đếm trước khi trả lỗi; hết hạn, đủ số lần sai hoặc dùng xong thì xóa payload. Tác vụ dọn mỗi 60 giây xử lý cả challenge đăng ký và liên kết. Không sửa migration cũ.

Android dùng Credential Manager và Google ID SDK. Hướng dẫn OAuth client/package/SHA-1 ở [README tài khoản Android](../../android/app/src/main/java/vn/group10/photos/feature/auth/README.md). [Hồ sơ Google](../../reports/Template3/evidence/google-auth/README.md) tách kiểm thử bằng fixture khỏi lượt thử Google thật do người dùng xác nhận trên điện thoại. Tham khảo [xác minh Google ID token phía Backend](https://developers.google.com/identity/sign-in/android/backend-auth).

## Profile demo đã chốt

### Giới hạn thử đăng nhập theo IP

`POST /v1/auth/login`, `/v1/auth/google` và `/v1/auth/google/link` dùng chung một hạn mức cho mỗi IP: mặc định **10 lượt trong 60 giây**. Hai biến cấu hình là `AUTH_LOGIN_RATE_LIMIT` và `AUTH_LOGIN_RATE_WINDOW_SECONDS`. Tính mọi lượt gửi, kể cả thành công hoặc sai đầu vào; không đặt lại bộ đếm khi đổi email, tạo challenge Google mới hoặc đăng nhập thành công. Khi hết hạn mức, trả HTTP 429 với `AUTH_LOGIN_RATE_LIMITED`, `retryable=true`, `Retry-After` tính bằng giây và `Cache-Control: no-store`. Lượt bị chặn không gia hạn thời gian chờ.

Middleware chạy trước khi đọc/kiểm tra biểu mẫu, băm mật khẩu hoặc xác minh Google. Refresh, logout, `/me` và các API nghiệp vụ không dùng hạn mức này. Bộ đếm dùng cửa sổ trượt, đồng hồ monotonic và khóa thread; tối đa 4.096 IP còn hoạt động. Khi bộ nhớ đã đủ, IP mới nhận 429 cho đến khi có chỗ, không xóa hạn mức của IP đang hoạt động để nhận IP mới.

IP lấy từ kết nối ASGI sau xử lý proxy của Uvicorn; code không tự đọc `X-Forwarded-For` do client gửi. Với ngrok trên cùng máy, chỉ tin proxy loopback theo cấu hình Uvicorn (`--proxy-headers --forwarded-allow-ips 127.0.0.1`); proxy phải cung cấp IP thật. Các thiết bị dùng chung IP/NAT cùng chia hạn mức, còn kết nối USB có thể cùng hiện là loopback. Tham khảo [FastAPI về trusted proxy](https://fastapi.tiangolo.com/advanced/behind-a-proxy/).

Bộ đếm nằm trong RAM của **một API worker** theo kiến trúc demo hiện tại. Restart API đặt lại bộ đếm. Khi chuyển sang nhiều worker hoặc nhiều máy, cần chuyển hạn mức sang kho dùng chung trước khi coi đây là giới hạn toàn hệ thống.

### Cấu hình môi trường

| Mục | Cấu hình |
|---|---|
| Region Supabase | `ap-northeast-1` (Tokyo) |
| Demo (`APP_ENV=live`) | Schema `public`, bucket riêng tư `photos` |
| Test (`APP_ENV=test`) | Cùng project/DB, schema `test_group10`, bucket riêng tư `photos-test` |
| Quota mỗi tài khoản demo | 100 MiB = `104857600` byte |
| Giới hạn mỗi ảnh | 20 MiB = `20971520` byte; JPEG/JPG và PNG |
| Kết nối DB | Direct IPv6, TLS `verify-full`, CA tại `secrets/supabase-ca.crt`, múi giờ UTC+7 |

`TEST_DATABASE_URL` trỏ cùng DB với `DATABASE_URL`; profile test bắt buộc chọn schema riêng và không có `public` trong search path. `STORAGE_BUCKET` giữ tên bucket demo; `TEST_STORAGE_BUCKET` giữ tên bucket test. `Settings.storage_bucket` trả tên tương ứng với profile, từ chối cấu hình test trùng bucket demo. Đây là hạn mức phục vụ demo; Backend quản lý quota mỗi tài khoản.

### Nạp cấu hình Backend

App mặc định gọi `api.core.config.load_settings()` trước khi dựng các module. Thứ tự ưu tiên là biến môi trường có giá trị, `.env` ở gốc repo, rồi giá trị mặc định. Vì vậy, chạy Uvicorn trực tiếp và chạy qua `start.ps1` dùng cùng quy tắc; biến được đặt trong terminal được ưu tiên hơn file. Đổi cấu hình thì khởi động lại tiến trình API.

`SearchRuntimeSettings` kiểm kiểu và giới hạn của `SEARCH_*`, `REQUEST_RATE_LIMIT_PER_MINUTE` và `REQUEST_MAX_RUNNING` trước khi dựng app. Chặn ngưỡng cosine ngoài [-1, 1] hoặc không hữu hạn, RRF k không dương, trang ngoài 1–30, số kết quả ngoài 1–100, lịch sử ngoài 1–10, giới hạn mô tả ngoài 1–32 token và hạn mức lượt không dương. Bản một API worker hiện hỗ trợ đúng một lượt đang chạy cho mỗi tài khoản, nên `REQUEST_MAX_RUNNING` phải bằng 1.

Các module tìm kiếm hiện đọc `os.getenv`; loader chỉ đưa tám biến công khai đã kiểm tra vào môi trường tiến trình để các consumer đó nhận đúng cấu hình. DSN, mật khẩu và khóa dịch vụ vẫn được đọc qua `Settings`, không được loader xuất thêm vào môi trường hoặc log. Khi truyền `settings=` vào `create_app` để test, factory giữ cấu hình đã tiêm và không tự nạp lại runtime; test cần cấu hình tìm kiếm riêng thì gọi loader với file tổng hợp trước khi dựng app.

Quy tắc đối chiếu DB dành cho worker của Phúc: so host/port/database, không dựa vào user hoặc mật khẩu; cổng không ghi coi là 5432, tên DNS không phân biệt hoa/thường hoặc dấu chấm cuối. Cùng DB demo phải có schema `test_*` hợp lệ; search path dùng schema đó và `extensions`, không có `public`. DB test độc lập vẫn có thể dùng `public`. Bucket test luôn khác bucket demo; profile live dùng TLS `verify-full` và CA. Phần worker cần áp dụng quy tắc này trong phạm vi của Phúc.

## Chạy

Python từ 3.12. Bộ hiện tại đã kiểm trên Linux/Python 3.14. Cú pháp `bootstrap.ps1` đã qua parser Windows PowerShell; chưa chạy trọn bootstrap và Backend trên Windows. Mỗi service dùng môi trường riêng. Các phiên bản đã kiểm được ghim trong `pyproject.toml` và `requirements.lock`.

Từ gốc repository, sao `.env.example` thành `.env` rồi điền DB. Profile đã chốt dùng `TEST_DATABASE_URL` cùng DB demo và `TEST_DATABASE_SCHEMA=test_group10`. Không đưa `public` vào search path của profile test dùng schema riêng. Với live, cấu hình `DATABASE_URL` có `sslmode=verify-full` và CA ở `DATABASE_SSL_ROOT_CERT`.

Kết nối Supabase demo dùng **Direct connection qua IPv6**, cổng 5432, user `postgres`. Máy chạy Backend cần có đường truyền IPv6 tới DB; vẫn phải xác minh TLS bằng CA. Lựa chọn này thay cho session pooler trong phương án ban đầu của handoff.

Với WSL2, kiểm tra Windows có IPv6 Internet trước. Dùng `networkingMode=mirrored` dưới mục `[wsl2]` trong `%USERPROFILE%\.wslconfig` để WSL hỗ trợ IPv6. Sau khi lưu công việc, chạy `wsl --shutdown` trong PowerShell rồi mở lại WSL để áp dụng. Lệnh này dừng các phiên WSL đang chạy. [Hướng dẫn Microsoft](https://learn.microsoft.com/en-us/windows/wsl/networking#mirrored-mode-networking).

```powershell
.\scripts\demo\bootstrap.ps1 -Profile test
# Sau khi điền hai mật khẩu tài khoản demo:
.\scripts\demo\bootstrap.ps1 -Profile test -SeedAccounts

$env:APP_ENV = "test"
cd services/backend
.\.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --workers 1
```

`/health/live` chỉ kiểm tiến trình. `/health/ready` của app tích hợp kiểm DB và đủ migration 001–007; không gọi model, worker hoặc LLM. Các test nền có thể truyền bộ migration 001–002 riêng, nhưng không dùng cấu hình đó để nghiệm thu app tích hợp.

### App đã ghép

`api/main.py` gọi `api/composition.py` để ghép thư viện, tìm kiếm, album và trợ lý vào cùng ứng dụng. `api/adapters.py` nối cổng của module này với module kia (bảng ở đầu tệp). Migration `007_cross_domain.sql` thêm các khóa và ràng buộc giữa các miền, nên phải chạy đủ 001–007. Tìm kiếm và trò chuyện dùng chung hạn mức mỗi tài khoản: 10 lượt/phút, một lượt đang chạy.

Một lượt trò chuyện hoặc tìm kiếm giữ một giao dịch DB trong suốt thời gian gọi LLM và mô hình, kèm khóa hàng của tài khoản. Yêu cầu gửi thêm của cùng tài khoản được trả 429 sớm để không xếp hàng chờ khóa.

## Test

### Bàn giao tài khoản và SSE ngày 11/12

Chạy lại trên schema Supabase ngẫu nhiên, độc lập với dữ liệu demo:

```bash
services/backend/.venv/bin/python tests/contract/run_integrated_auth_acceptance.py --output reports/Template3/evidence/auth-handoff/integrated-auth.json
services/backend/.venv/bin/python tests/contract/run_session_sse_acceptance.py
```

Lượt tài khoản đạt **36/36 kiểm tra** qua app tích hợp. Lượt phiên/SSE đạt **30/30 kiểm tra** qua Uvicorn và socket HTTP thật: heartbeat, reconnect với `Last-Event-ID`, quyền A/B, refresh, logout, access token hết hạn, thu hồi khi dùng lại refresh token và đọc lại request sau khi khởi động app/pool mới. Hai schema thử đã được dọn. SSE phát snapshot mới nhất; không phát lại từng thay đổi trung gian.

Hồi quy `tests/auth`, `tests/core`, `tests/contract/test_openapi.py` và `test_integration.py` đạt **194 ca, 2 skip** handler Google chưa triển khai trong 762,94 giây. Bộ liên module dùng Storage/model/LLM/OCR fixture có nhãn; không suy ra các dịch vụ đó đã được nghiệm thu thật. Android đạt ba ca API thật trên emulator sau khi sửa thao tác cuộn và bổ sung dấu mốc; chạy lại điện thoại và HTTPS/ngrok vẫn cần phối hợp.

Runner SSE tự tạo tiến độ tổng hợp bằng hàm nền, không chạy tác vụ album/worker. Để thử nhanh, poll là 0,25 giây và heartbeat là 1 giây; mặc định Backend vẫn là 1 và 15 giây. Hết hạn access token được mô phỏng bằng cách đổi thời điểm hết hạn của đúng phiên thử trong DB. Khởi động lại chỉ xác nhận trạng thái/cursor được giữ, chưa chứng minh tác vụ đang chạy được tự phục hồi. Lượt này dùng loopback, chưa đi qua ngrok hoặc mạng di động. Phạm vi, kết quả và phần bàn giao còn lại ở [bằng chứng 11/12](../../reports/Template3/evidence/auth-handoff/README.md).

### Kiểm tra tài khoản với Supabase sau tích hợp (08/12)

Đã cập nhật `test_group10` và `public` lên migration 007 bằng runner hiện có. A/B demo giữ nguyên email, mật khẩu và quota 100 MiB. Không sửa các migration đã merge.

```bash
# Schema tạm, áp dụng đủ 001–007 và seed A/B tổng hợp; tự dọn sau lượt chạy:
services/backend/.venv/bin/python tests/contract/run_integrated_auth_acceptance.py
# A/B demo đã có trong public; không migrate/seed hoặc đổi mật khẩu:
services/backend/.venv/bin/python tests/contract/run_demo_smoke.py
```

Cả hai lượt dùng app tích hợp qua Uvicorn/HTTP thật, PostgreSQL Supabase qua TLS `verify-full`, múi giờ UTC+7. Mỗi lượt đạt 36 kiểm tra: readiness 001–007 và checksum, A/B/quota, login/me/refresh/logout, sai mật khẩu/email chưa đăng ký/thiếu mật khẩu, từ chối token cũ và thu hồi phiên khi dùng lại refresh token. Phiên thử đã được thu hồi; schema tạm đã dọn. Lượt schema tạm còn kiểm migration chạy lại không áp dụng trùng và seed không ghi đè mật khẩu.

Kết quả mới là `integrated-auth-test.json`, `integrated-auth-live.json` và `integrated-auth-migrations.json` trong [bằng chứng tài khoản](../../reports/Template3/evidence/auth-backend/README.md). `demo-smoke.json` vẫn giữ kết quả lịch sử ngày 06/12. Lượt này chưa nghiệm thu Storage, model, LLM hoặc Android; chúng thuộc các giai đoạn tiếp theo.

### Kiểm tra lưu ảnh với Storage thật sau tích hợp

```bash
services/backend/.venv/bin/python tests/contract/run_integrated_storage_acceptance.py --live-storage
```

Runner dùng router mặc định của app tích hợp qua Uvicorn/HTTP thật, PostgreSQL Supabase và bucket test riêng tư từ cấu hình. Không thay router hoặc Storage bằng bản giả. Runner tự tạo schema ngẫu nhiên, áp dụng 001–007, seed A/B tổng hợp với quota 100 MiB; không ghi ảnh vào schema/bucket demo. Phải có cờ `--live-storage` để bật ghi/xóa dữ liệu thử.

Đã đạt **109/109 kiểm tra**: JPG/JPEG/PNG, tên trùng `(1)`, gửi lại cùng request/byte, xung đột đầu vào, quyền A/B, URL ký/no-store, tải đúng byte gốc và thumbnail JPEG. JPG hỏng bị từ chối và trả giữ chỗ. Hai lượt giữ chỗ đồng thời 60 MiB chỉ một lượt được nhận, lượt còn lại trả 507; tổng dùng và giữ chỗ không vượt quota.

Bốn ảnh gốc dùng tổng 1.975 byte, có 4 thumbnail và 12 job chờ; worker không chạy trong lượt này. Sau thử, runner dừng server, xóa đúng các key từ bảng cleanup trong schema riêng và xác nhận qua `storage.objects`, rồi mới xóa schema. Kết quả và checksum mã nguồn nằm trong [integrated-storage-live.json](../../reports/Template3/evidence/auth-backend/integrated-storage-live.json). Chưa nghiệm thu lỗi Storage qua restart, worker/model/LLM, Android hoặc máy demo.

```powershell
# Từ gốc repo, cấu hình DB test/CA/schema trong .env hoặc biến môi trường:
.\services\backend\.venv\Scripts\python.exe -m pytest -c services/backend/pyproject.toml -q services/backend/tests tests/contract
.\services\backend\.venv\Scripts\python.exe -m ruff check services/backend/api services/backend/tests tests/contract db/migrate.py
```

Đây là lệnh chạy chung Backend và contract; giữ `-c services/backend/pyproject.toml` khi đổi thứ tự các đường dẫn. Helper của trợ lý/thư viện đã tách khỏi `conftest.py` để test không import nhầm fixture của nhau. Ca hồi quy `tests/contract/test_collection.py` kiểm cả thứ tự đảo ngược và chạy từ thư mục Backend; hướng dẫn ở [tests/README.md](../../tests/README.md).

Harness đọc cấu hình test từ `.env` hoặc biến môi trường. Mỗi lượt tạo schema `test_group10_<mã ngẫu nhiên>` rồi dọn đúng schema đó; search path không chứa `public`. Quota fixture dùng 10 MiB để kiểm tra biên, độc lập với quota demo 100 MiB. Thiếu DSN thì các ca DB được đánh dấu skip, không thay bằng SQLite và không suy ra Passed. Kiểm tra schema và ví dụ chạy cho cả 13 endpoint tài khoản/nền; cả hai API Google đã được đối chiếu với handler FastAPI, không còn skip vì chưa triển khai. Bucket adapter dùng HTTP mock trong unit test; kết quả đó không chứng minh kết nối Supabase thật. Test dùng tài khoản tổng hợp A/B, không in mật khẩu hoặc chuỗi kết nối.

Lượt rà soát cuối ngày 03/12/2026: **104 ca đạt, 2 ca skip** trên Supabase PostgreSQL 17.12, PostGIS 3.3.7 và pgvector 0.8.2 qua Direct IPv6 và TLS `verify-full`, thời gian 233,19 giây. Hai ca skip là đối chiếu handler Google chưa triển khai. Đã kiểm tra chọn bucket theo profile, từ chối bucket test trùng demo và chạy các ca auth/request/migration trên schema tạm. Kiểm tra sau test xác nhận schema tạm đã được dọn, schema `test_group10` còn nguyên và `public` chưa có bảng ứng dụng demo. Đã bổ sung kiểm tra lỗi cấu hình không in dữ liệu đầu vào. Ruff lint/format và kiểm tra tương thích bộ phụ thuộc đạt; còn cảnh báo deprecation của Starlette về test adapter httpx. Kết quả này chưa bao gồm đọc/ghi tệp qua Storage API.

Đối chiếu lịch sử 03/12: RequestStore và ví dụ hợp đồng dùng snapshot Album/Tác nhân `1611125`. App hiện đã ghép các router miền qua `api/composition.py`.

## Nghiệm thu local cho mốc 06/12

Các runner dưới đây nằm trong vùng Cương phụ trách. Chúng dùng schema test mới, seed tài khoản tổng hợp và dọn đúng schema đã tạo; không bootstrap DB demo `public`.

```bash
services/backend/.venv/bin/python tests/contract/run_auth_acceptance.py
services/backend/.venv/bin/python tests/contract/check_contracts.py --snapshot library=origin/feature/phuc-library-contract --snapshot search=origin/feature/template3-search --snapshot assistant=origin/feature/assistant-albums --output reports/Template3/evidence/auth-backend/contracts.json
services/backend/.venv/bin/python tests/contract/check_library_integration.py
```

Windows dùng Python trong `.venv/Scripts/python.exe`. Snapshot phải có trong Git local; các runner đọc commit cụ thể vào thư mục tạm, không merge hoặc sửa code owner khác.

- Nghiệm thu tài khoản: 18 kiểm tra đạt qua Uvicorn/HTTP thật với PostgreSQL Supabase, gồm A/B, lỗi đăng nhập, refresh, logout, request status và SSE. Kiểm tra idempotency nền dùng giao dịch DB.
- Hợp đồng: root API tạm có 35 operation, 120 ví dụ hợp lệ; 3 operation model được kiểm riêng. Schema/ví dụ của các miền đều đạt. Đây chưa phải kiểm thử handler hoặc nghiệp vụ của toàn bộ 35 API.
- Ghép thử thư viện: 1 ca tích hợp đạt với session/DB thật và Storage giả. Kiểm ảnh trùng tên, quota theo byte, quyền sở hữu và cùng requestId/khác đầu vào. Đã bổ sung Pillow 13.0.0 theo bản bàn giao của Phúc.
- Hồi quy Backend/harness: 108 ca đạt, 2 skip Google. Một cảnh báo deprecation của Starlette trong test còn hiển thị.

Bằng chứng, commit snapshot, checksum runner/app, phạm vi thật/giả và lệnh chạy lại nằm ở [evidence/auth-backend](../../reports/Template3/evidence/auth-backend/README.md). Lượt này chạy với thay đổi local chưa commit; cần người khác chạy lại trên SHA đã duyệt.

Ngày 06/12 đã thử thêm Storage thật với `check_library_integration.py --live-storage`: **1 ca tích hợp đạt, 44 phép kiểm**, DB/xác thực thật và HTTPS tới `photos-test`; API chạy qua TestClient trong bản ghép tạm. Hai ảnh khác nội dung cùng tên được giữ với hậu tố `(1)`; 2 bản gốc và 2 thumbnail tải lại được qua URL ký, byte gốc khớp; replay/quota/quyền A/B đạt. Đã dọn 4 đối tượng và schema thử. Chưa chạy worker/model/Android hoặc các ca quota đồng thời, lỗi Storage và cleanup sau restart. Chi tiết và lệnh chạy lại trong bằng chứng ở trên.

Lượt ghép thử 06/12 truyền router thư viện vào `create_app(..., routers=(...,))`. App hiện tại đã đăng ký mặc định thư viện, tìm kiếm, album và trợ lý qua `api/composition.py`, cùng prefix `/v1`.

Đối chiếu bộ ca U002 tại thời điểm 06/12; bảng này giữ trạng thái lịch sử. Kết quả Android 09–11/12 được ghi riêng trong [README tài khoản](../../android/app/src/main/java/vn/group10/photos/feature/auth/README.md):

| Ca | Bằng chứng local | Phần còn cần chạy |
|---|---|---|
| TC-U002-01 · đúng tài khoản A | `test_login_me_and_owner`, smoke HTTP login/me A/B | Android mở đúng thư viện A |
| TC-U002-02 · sai mật khẩu | `test_bad_login_is_generic_and_creates_no_session` với A | Thông báo trên Android |
| TC-U002-03 · email chưa đăng ký | Cùng test trên với email chưa có | Thông báo trên Android |
| TC-U002-04 · thiếu trường bắt buộc | `test_required_login_fields_are_rejected` trả 422 | UI chỉ đúng trường cần nhập |
| TC-U002-05 · mất mạng khi đăng nhập | Chưa chạy trên điện thoại | Huy/Cương thử ngắt mạng, nhận lại kết quả và trạng thái phiên |

## Dữ liệu demo và kiểm tra HTTP thật ngày 06/12

Schema `public` đã được áp dụng migration `001–002` và seed hai tài khoản `demo.a@example.com`, `demo.b@example.com`, mỗi tài khoản có quota 100 MiB. Mật khẩu được tạo riêng và lưu trong `DEMO_ACCOUNT_A_PASSWORD`, `DEMO_ACCOUNT_B_PASSWORD` của `.env` local bị Git bỏ qua; DB giữ hash Argon2id. Seed không ghi đè mật khẩu đã có.

Để khởi tạo cùng cấu hình trên môi trường demo đã thống nhất, từ gốc repo:

```bash
services/backend/.venv/bin/python db/migrate.py --profile live --through 002
PYTHONPATH=services/backend services/backend/.venv/bin/python -m api.auth.seed --profile live
services/backend/.venv/bin/python tests/contract/run_demo_smoke.py
```

Runner smoke luôn chọn profile `live` và schema `public`; chỉ kiểm tài khoản đã có, không chạy migration/seed. Runner bật Uvicorn trên loopback với cổng tạm, kiểm A/B qua HTTP rồi dừng server và thu hồi đúng các phiên do lượt chạy tạo. Kết quả: **23/23 kiểm tra đạt**, gồm readiness, quota/tài khoản, login, `/me`, refresh giữ hạn phiên, token cũ bị từ chối, logout và từ chối token sau logout. Bằng chứng nằm trong [demo-smoke.json](../../reports/Template3/evidence/auth-backend/demo-smoke.json). Chưa kiểm Android hoặc upload qua API thư viện.

`.env` vẫn mặc định `APP_ENV=test` để giữ cách chạy test hiện có. Khi cần bật Backend dùng DB demo trong terminal Linux/WSL:

```bash
APP_ENV=live services/backend/.venv/bin/python -m uvicorn api.main:app --app-dir services/backend --host 127.0.0.1 --port 8000 --workers 1
```

Windows dùng Python tại `services/backend/.venv/Scripts/python.exe`, đặt `$env:APP_ENV="live"` trước khi chạy Uvicorn. Để seed trên PowerShell, đặt `$env:PYTHONPATH="services/backend"` rồi gọi cùng module `api.auth.seed --profile live`. Mật khẩu và cấu hình máy demo chuyển qua kênh riêng của nhóm, không đưa vào Git.

## Port bàn giao

- `core.dependencies.current_identity`: trả `Identity` có `user_id`, `owner_id` và `session_id`. `owner_id` là alias của `user_id`, lấy từ access token, không lấy từ body.
- `core.uow.PostgresUnitOfWork(pool)`: write dùng READ COMMITTED; read-only dùng REPEATABLE READ. `savepoint(conn)` tách rollback nghiệp vụ khỏi reservation của request. Không giữ giao dịch khi gọi Storage/model/LLM.
- `core.request_store.PostgresRequestStore(record_factory=...)`: cung cấp `begin/get/save/find_proposal` theo port Quân đã đề xuất trong `feature/assistant-albums`. Có thể truyền `api.albums.ports.RequestRecord` vào factory khi ghép. Cache phản hồi HTTP nằm trong `result.http_response`, không thêm cột `http_status`. Nếu `begin()` trả record có `result`, caller không chạy nghiệp vụ hoặc gọi `save()` lần nữa. Request còn chạy mà chưa có cache trả record chứa `REQUEST_IN_PROGRESS/409`; chỉ phản hồi HTTP hoặc ném lỗi sau khi transaction đã commit để giữ alias. Không cache phản hồi 409 tạm thời này thành kết quả cuối.
- `save()` nhận phản hồi album trực tiếp hoặc `ExecutionResult`. Với `ExecutionResult`, trạng thái, resultRef và từng item được giữ theo body, kể cả `PARTIAL`/HTTP 200 hoặc `RUNNING`/HTTP 202. Loại tham chiếu lấy từ request hiện tại hoặc loại thao tác đã biết; thao tác khác có tham chiếu mới phải truyền `result_type="album"|"search"|"message"`, không tự bỏ mã kết quả. DTO miền khác cần được ánh xạ rõ trước khi lưu.
- `core.requests.begin_request/update_request`: dùng cho tiến độ nhiều bước, trong cùng giao dịch với dữ liệu nghiệp vụ. Dùng mã request chính thức trả từ `begin_request` để cập nhật. Danh sách giữ đúng số mục, thứ tự và đối tượng ban đầu; các mục `SUCCEEDED`/`UNAVAILABLE` không được đổi. `input` theo T2 là snake_case, enum thực thi `RUNNING/SUCCEEDED/PARTIAL/FAILED`; item dùng `PENDING/SUCCEEDED/FAILED/UNAVAILABLE`. JSON trả HTTP là camelCase. Lỗi chung có thể ghi `result_patch={"error": {"code": ..., "message": ..., "retryable": ...}}`.
- `resume_request(conn, owner_id, request_id)`: mở lại `FAILED/PARTIAL` sau khi miền nghiệp vụ đã kiểm tra quyền/phạm vi và có phần được phép thử lại. Giữ resultRef và mục đã xong, chỉ đưa mục còn `can_retry=true` về chờ; xóa cache HTTP và lỗi chung của lượt trước. Hai lần retry đồng thời chỉ một lần mở được request. Request `SUCCEEDED` không được mở lại; vẫn có thể bổ sung metadata phản hồi mà không đổi kết quả nghiệp vụ.
- Một phiên bản đề xuất có một request chính thức. Mã mới được giữ trong `processing_request_aliases`, tra bằng mã nào cũng ra request chính thức; mã thay thế không được dùng cho đầu vào khác. Mapping không chứa nội dung hay token.
- SSE dùng `event_version` tăng dưới khóa request, phát snapshot mới nhất với `progress/completed`. Không hứa phát lại mọi sự kiện trung gian; reconnect vẫn GET trạng thái DB. Thu hồi/hết phiên sẽ đóng stream.
- `common.schemas.RequestStatus` là enum theo port của Quân; `RequestResult` là object trả từ GET status/SSE. Các file OpenAPI miền có thể dùng `$ref` tới schema chung. Các ví dụ có thể là Example Object `$ref` hoặc `externalValue`.

Các router miền hiện được ghép qua `api/composition.py` và xuất tại `root.yaml`. Khi thêm module mới, đăng ký prefix `/v1` đúng một lần rồi chạy lại harness. App không có API ghi thử để trình diễn idempotency.

## Những phần cần thảo luận

| Nội dung | Đề xuất / việc cần thống nhất | Người trao đổi |
|---|---|---|
| Tích hợp Storage | Đã ghép thử thư viện với session/DB/Storage thật trong schema riêng: upload tên trùng, byte tải lại, quota và quyền A/B đạt; tệp thử đã dọn. Còn kiểm quota đồng thời sát giới hạn, lỗi tạm thời/cleanup, worker và chạy lại trên máy demo. | Cương, Phúc |
| Idempotency khi cấp token | Đã triển khai: nghiệp vụ dùng requestId; login/refresh không cache token thô. Dùng lại refresh token đã xoay thu hồi cả phiên; kiểm tra HTTP/SSE đã xác nhận. Android chỉ refresh một lần sau 401 và không tự gửi lại refresh khi mất phản hồi. Cần giữ quy tắc này khi thêm cơ chế retry chung. | Cương, Huy, Quân |
| RequestStore và Assistant | Adapter hiện có `pending_turns`, `proposal_lock`, `bind_proposal`, `update_execution` và alias. Đã ghép runtime trong composition; không còn chờ bổ sung port. Còn nghiệm thu trọn U018 trên máy demo, gồm mất kết nối sau khi thêm một phần ảnh và xóa hội thoại khi tác vụ đang chạy. | Cương, Quân |
| API chung và SSE | Đã có schema/ví dụ, cursor bền vững và kiểm thử HTTP thật cho reconnect/phiên. Còn kiểm đường ngrok trên máy demo và hành vi UI khi mạng chập chờn; Android hiện tra trạng thái định kỳ. | Cả nhóm |
| RateLimiter | Đã có `AccountBudget` dùng chung U016/U017 và `SharedTurnLimiter` truyền permit vào tìm nội bộ. Bộ đếm ở RAM, phù hợp cấu hình một API worker; restart xóa bộ đếm. Cần bàn lại nếu chạy nhiều worker hoặc cần hạn mức bền vững. | Cương, Huy, Quân |
| Backend dừng giữa tác vụ | Worker có lease; quy tắc phát hiện request/upload bị bỏ dở, dọn tệp và trả quota sau restart còn cần thống nhất. Không tự chạy lại request RUNNING chỉ vì client gửi lại. | Cương, Phúc, Quân |
| FK liên miền | Migration 007 đã ghép; app tích hợp yêu cầu đủ 001–007 và runner tài khoản đã kiểm checksum. Nếu sửa cấu trúc tiếp, thêm migration mới, không sửa các migration đã áp dụng. | Cương và owner từng migration |
| Email và Google | Đăng ký/gửi lại mã/xác minh và Google/liên kết đã có API và Android. Người dùng xác nhận lượt thử Google thật trên điện thoại không gặp lỗi; liên kết trùng email trên điện thoại còn chờ. Email thật chờ Resend; khôi phục/đổi mật khẩu chưa triển khai. | Cương, Phúc, Huy, Quân |
| Android và giao diện | Đã có bằng chứng HTTP/Supabase trên emulator và kiểm thử điện thoại 09–10/12; xem README feature để phân biệt kết quả tự động/thủ công. Giao diện tài khoản mới có bảng màu riêng; cần Huy thống nhất với theme và app bar chung, rồi thử lại trên máy demo qua HTTPS. | Cương, Huy |

## Thiết lập Supabase khi làm tiếp

1. Dùng project demo đã tạo ở region `ap-northeast-1` (Tokyo), lưu mật khẩu DB ngoài Git. Demo dùng `public`; test dùng cùng DB với schema `test_group10`.
2. Lấy connection string **Direct connection (IPv6)** và CA theo hướng dẫn Connect/Database settings. Điền `.env`; URL-encode mật khẩu DB khi cần. Profile live dùng `verify-full`, không hạ TLS để bỏ lỗi CA. Kiểm tra IPv6 trên từng máy chạy Backend trước khi thử kết nối DB.
3. Vào Project Settings → API Keys, lấy Secret key (`sb_secret_...`) và điền vào biến hiện có `SUPABASE_SERVICE_ROLE_KEY`; adapter cũng hỗ trợ legacy `service_role`. Secret key được gửi trong header `apikey`, legacy key có thêm `Authorization: Bearer`. `STORAGE_BUCKET=photos`, `TEST_STORAGE_BUCKET=photos-test`; cả hai bucket riêng tư. Chỉ lưu server key trong cấu hình Backend local.
4. Dùng quota demo 100 MiB/tài khoản và tối đa 20 MiB/ảnh, đặt mật khẩu A/B trong `.env`, chạy bootstrap test trước. `-EnsureBucket` chọn bucket theo profile. Script chỉ tạo bucket trong project đã chọn, không tạo project hay thay bucket public đang có.
5. Chạy migration/seed trên profile live, thử login → me → refresh → logout, thử A/B và nối lại SSE. Phúc chạy upload vào bucket thật khi module ảnh sẵn sàng. Ghi các giá trị công khai và kết quả đã quan sát, không ghi secret.

Tham khảo: [kết nối PostgreSQL](https://supabase.com/docs/guides/database/connecting-to-postgres), [tạo bucket](https://supabase.com/docs/guides/storage/buckets/creating-buckets), [API keys](https://supabase.com/docs/guides/getting-started/api-keys). Kết nối DB thật đã được xác minh TLS; Storage API đã được kiểm tra có xác thực và có lượt tải/đọc/xóa tệp test.

Kiểm tra kết nối ban đầu: sau khi đổi mạng và áp dụng `networkingMode=mirrored`, WSL đã có địa chỉ và route IPv6. Đã đăng nhập Supabase PostgreSQL 17.12 và chạy `SELECT 1` trong giao dịch chỉ đọc, dùng TLS 1.3 với `sslmode=verify-full` và CA đã cấu hình. Phiên DB dùng `Asia/Ho_Chi_Minh`.

Sau khi chốt profile, đã tạo schema `test_group10` và áp dụng migration `001–002` tại đó. `.env` giữ quota demo 100 MiB/tài khoản và giới hạn ảnh 20 MiB. Ngày 06/12 đã áp dụng cùng hai migration vào `public` và seed A/B; hạn mức demo được lưu trong bảng gói. Schema test và demo tiếp tục tách riêng.

Google OpenID discovery và khóa ký công khai đều trả HTTPS 200. Client ID đã lưu trong `.env`, nhưng đây mới là kiểm tra đường mạng và cấu hình local, chưa xác nhận client bằng một lượt đăng nhập Google thật. Hai handler Google còn thiếu. `.env` đã có `SUPABASE_URL` và khóa máy chủ trong `SUPABASE_SERVICE_ROLE_KEY`; khóa chỉ giữ ở file local bị Git bỏ qua.

Đã đối chiếu `storage.buckets` qua DB và GET có xác thực tới Storage API: `photos` và `photos-test` đều có `public=false`, `file_size_limit=20971520`, `allowed_mime_types=["image/jpeg", "image/png"]`; cả hai API trả HTTP 200. Tiếp đó tải PNG tổng hợp 1×1, 69 byte với tên UUID mới vào `photos-test`: upload và download trả 200, nội dung nhận về khớp từng byte; URL public không kèm khóa trả 400. Xóa đúng tệp test qua API trả 200 và kiểm tra tệp không còn truy cập được. Không sửa tệp demo. Đây là smoke ở lớp Storage, chưa xác nhận luồng upload, quota hoặc quyền sở hữu qua API thư viện/Android.
