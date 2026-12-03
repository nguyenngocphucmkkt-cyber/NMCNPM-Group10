# Backend · phần của Cương

Phạm vi theo [bàn giao Template3](../../docs/TEMPLATE3-HANDOFF.md): tài khoản, cấu hình, DB, request/idempotency và SSE. Mã thư viện, tìm kiếm, album, tác nhân, LLM và Android thuộc các owner khác.

## Bản hiện tại

- Hợp đồng [root.yaml](../../contracts/openapi/root.yaml), [common.yaml](../../contracts/openapi/common.yaml), [auth.yaml](../../contracts/openapi/auth.yaml). Có ví dụ thành công và lỗi trong `contracts/examples/auth/` cho 10 endpoint. Tám endpoint đã có handler: login, refresh, logout, me, tra request, SSE, liveness và readiness. Hai endpoint Google mới có đặc tả, đánh dấu `x-implementation-status: planned`, chờ Quân review.
- Backend giữ phiên của ứng dụng. Mật khẩu Argon2id, access token tối đa 15 phút, refresh token xoay trong phiên tối đa 7 ngày. DB chỉ giữ hash token. Dùng lại refresh token đã xoay sẽ thu hồi cả phiên, kể cả khi API trả lỗi.
- Migration `001` tạo extension và bảng tài khoản; `002` tạo request, cursor SSE và mapping mã yêu cầu thay thế. Runner có khóa, giao dịch riêng cho từng migration và checksum không phụ thuộc LF/CRLF.
- Có seed A/B chạy lại được, không ghi đè mật khẩu cũ; quota và mật khẩu đọc từ cấu hình local. Script kiểm tra/tạo bucket riêng tư chỉ chạy khi có `-EnsureBucket`.

Đăng ký, xác minh email, khôi phục mật khẩu và Google chưa có handler trong lát cắt này. Chúng nằm ở phần bổ sung sau luồng demo chính của bàn giao; không dùng Supabase Auth thay BackendAuthAdapter.

### Hợp đồng Google và liên kết tài khoản

- `POST /v1/auth/google` nhận `idToken`. Backend xác minh bằng chứng Google rồi cấp phiên ứng dụng. Khi email đã có tài khoản nhưng chưa liên kết Google, trả `409 LINK_REQUIRED` kèm `linkChallengeId`, `maskedEmail`, `expiresAt`; chưa tạo liên kết hoặc cấp phiên.
- `POST /v1/auth/google/link` nhận `linkChallengeId` và mật khẩu tài khoản hiện có. Thành công mới liên kết và cấp phiên. Challenge hạn tối đa 5 phút, không vượt hạn ID token, tối đa 5 lần sai và dùng một lần; việc ghi liên kết, tiêu thụ challenge và tạo phiên phải cùng giao dịch.
- Hai API không nhận email, ownerId hoặc Google sub do client tự khai. Hợp đồng có ví dụ token Google sai, mật khẩu sai, challenge hết hạn/không hợp lệ/đủ số lần sai và danh tính đã thuộc tài khoản khác. `LINK_REQUIRED` dùng schema riêng vì có thêm dữ liệu challenge ngoài lỗi chung; không chứa token phiên.

Đây là hợp đồng để Android và Backend cùng triển khai, chưa phải bằng chứng đăng nhập Google chạy được. Khi thêm handler, bỏ dấu `planned` để harness bắt đầu đối chiếu API đó với FastAPI.

## Profile demo đã chốt

| Mục | Cấu hình |
|---|---|
| Region Supabase | `ap-northeast-1` (Tokyo) |
| Demo (`APP_ENV=live`) | Schema `public`, bucket riêng tư `photos` |
| Test (`APP_ENV=test`) | Cùng project/DB, schema `test_group10`, bucket riêng tư `photos-test` |
| Quota mỗi tài khoản demo | 100 MiB = `104857600` byte |
| Giới hạn mỗi ảnh | 20 MiB = `20971520` byte; JPEG/JPG và PNG |
| Kết nối DB | Direct IPv6, TLS `verify-full`, CA tại `secrets/supabase-ca.crt`, múi giờ UTC+7 |

`TEST_DATABASE_URL` trỏ cùng DB với `DATABASE_URL`; profile test bắt buộc chọn schema riêng và không có `public` trong search path. `STORAGE_BUCKET` giữ tên bucket demo; `TEST_STORAGE_BUCKET` giữ tên bucket test. `Settings.storage_bucket` trả tên tương ứng với profile, từ chối cấu hình test trùng bucket demo. Đây là hạn mức phục vụ demo; Backend quản lý quota mỗi tài khoản.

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

`/health/live` chỉ kiểm tiến trình. `/health/ready` kiểm DB và migration 001–002, không đòi model/worker để module tài khoản chạy riêng được.

## Test

```powershell
# Từ gốc repo, cấu hình DB test/CA/schema trong .env hoặc biến môi trường:
.\services\backend\.venv\Scripts\python.exe -m pytest -c services/backend/pyproject.toml -q services/backend/tests tests/contract
.\services\backend\.venv\Scripts\python.exe -m ruff check services/backend/api services/backend/tests tests/contract db/migrate.py
```

Harness đọc cấu hình test từ `.env` hoặc biến môi trường. Mỗi lượt tạo schema `test_group10_<mã ngẫu nhiên>` rồi dọn đúng schema đó; search path không chứa `public`. Quota fixture dùng 10 MiB để kiểm tra biên, độc lập với quota demo 100 MiB. Thiếu DSN thì các ca DB được đánh dấu skip, không thay bằng SQLite và không suy ra Passed. Kiểm tra schema và ví dụ chạy cho cả 10 endpoint; riêng đối chiếu handler của hai API Google được skip rõ lý do. Các API đã triển khai vẫn phải khớp FastAPI. Bucket adapter dùng HTTP mock trong unit test; kết quả đó không chứng minh kết nối Supabase thật. Test dùng tài khoản tổng hợp A/B, không in mật khẩu hoặc chuỗi kết nối.

Lượt rà soát cuối ngày 03/12/2026: **104 ca đạt, 2 ca skip** trên Supabase PostgreSQL 17.12, PostGIS 3.3.7 và pgvector 0.8.2 qua Direct IPv6 và TLS `verify-full`, thời gian 233,19 giây. Hai ca skip là đối chiếu handler Google chưa triển khai. Đã kiểm tra chọn bucket theo profile, từ chối bucket test trùng demo và chạy các ca auth/request/migration trên schema tạm. Kiểm tra sau test xác nhận schema tạm đã được dọn, schema `test_group10` còn nguyên và `public` chưa có bảng ứng dụng demo. Đã bổ sung kiểm tra lỗi cấu hình không in dữ liệu đầu vào. Ruff lint/format và kiểm tra tương thích bộ phụ thuộc đạt; còn cảnh báo deprecation của Starlette về test adapter httpx. Kết quả này chưa bao gồm đọc/ghi tệp qua Storage API.

RequestStore và ví dụ hợp đồng đã đối chiếu với Album/Tác nhân tại `origin/feature/assistant-albums` (`1611125`). Router của các module khác được ghép khi PR của owner tương ứng được duyệt.

Đối chiếu bộ ca U002 trong bàn giao; các trạng thái dưới đây nói riêng phần Backend, không thay kết quả chạy UI:

| Ca | Bằng chứng local | Phần còn cần chạy |
|---|---|---|
| TC-U002-01 · đúng tài khoản A | `test_login_me_and_owner`, smoke HTTP login/me A/B | Android mở đúng thư viện A |
| TC-U002-02 · sai mật khẩu | `test_bad_login_is_generic_and_creates_no_session` với A | Thông báo trên Android |
| TC-U002-03 · email chưa đăng ký | Cùng test trên với email chưa có | Thông báo trên Android |
| TC-U002-04 · thiếu trường bắt buộc | `test_required_login_fields_are_rejected` trả 422 | UI chỉ đúng trường cần nhập |
| TC-U002-05 · mất mạng khi đăng nhập | Chưa chạy trên điện thoại | Huy/Cương thử ngắt mạng, nhận lại kết quả và trạng thái phiên |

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

Khi module khác được merge, Cương ghép `create_router(deps)` vào `api/main.py` với prefix `/v1` đúng một lần, thêm path vào `root.yaml` và chạy lại harness. Hiện chưa đăng ký router chưa có trong `dev`. Không có API ghi thử chỉ để trình diễn idempotency.

## Những phần cần thảo luận

| Nội dung | Đề xuất / việc cần thống nhất | Người trao đổi |
|---|---|---|
| Tích hợp Storage | Region, quota và cách tách demo/test đã chốt. Đã xác thực cả hai bucket và thử tải/đọc/xóa ảnh nhỏ trong `photos-test` qua Storage API. Còn ghép với module thư viện để kiểm tra quyền sở hữu, quota và luồng upload của ứng dụng. | Cương, Phúc |
| Idempotency khi cấp token | Giữ replay cho nghiệp vụ; login/refresh không cache token thô. Gửi lại refresh token đã dùng phải thu hồi phiên theo T2, không trả lại token cũ. Cần chốt ngoại lệ này trước khi Android tự retry. | Cương, Huy, Quân |
| RequestStore | Duyệt projection `result.http_response`, cursor `event_version`, `request_context` và bảng alias trong 002. Mã lỗi xung đột dùng `IDEMPOTENCY_CONFLICT` để khớp nhánh Quân. Cache lỗi sau savepoint phải được commit; khi xóa hội thoại phải dọn cả cache có nội dung hội thoại, giữ kết quả nghiệp vụ. | Cương, Quân |
| API chung và SSE | Chốt enum/schema, UUID I/P/R1/R2/A1 trong fixture, format ví dụ, SSE snapshot thay vì lịch sử mọi event, và cách Android tra mã chính thức. | Cả nhóm |
| RateLimiter | Cần chốt permit dùng chung U016/U017: acquire một lần sau idempotency, truyền sang tìm nội bộ, release mọi nhánh; chưa có limiter/429 thực thi trong bản này. | Cương, Huy, Quân |
| Backend dừng giữa tác vụ | Worker có lease; quy tắc phát hiện request/upload bị bỏ dở, dọn tệp và trả quota sau restart còn cần thống nhất. Không tự chạy lại request RUNNING chỉ vì client gửi lại. | Cương, Phúc, Quân |
| FK liên miền | Duyệt migration 007 sau khi 003–006 được ghép. Hiện 002 chưa gắn FK conversation/proposal để không chặn các owner làm riêng. | Cương và owner từng migration |
| Email, Google và Android | Quân duyệt hợp đồng hai API Google và các mã lỗi/challenge. Huy đối chiếu hộp thoại liên kết và cách xử lý khi người dùng hủy. Triển khai sau core, cần domain gửi, client ID và Android shell. Chưa có bằng chứng email/Google/Android chạy thật. | Cương, Phúc, Huy, Quân |

## Thiết lập Supabase khi làm tiếp

1. Dùng project demo đã tạo ở region `ap-northeast-1` (Tokyo), lưu mật khẩu DB ngoài Git. Demo dùng `public`; test dùng cùng DB với schema `test_group10`.
2. Lấy connection string **Direct connection (IPv6)** và CA theo hướng dẫn Connect/Database settings. Điền `.env`; URL-encode mật khẩu DB khi cần. Profile live dùng `verify-full`, không hạ TLS để bỏ lỗi CA. Kiểm tra IPv6 trên từng máy chạy Backend trước khi thử kết nối DB.
3. Vào Project Settings → API Keys, lấy Secret key (`sb_secret_...`) và điền vào biến hiện có `SUPABASE_SERVICE_ROLE_KEY`; adapter cũng hỗ trợ legacy `service_role`. Secret key được gửi trong header `apikey`, legacy key có thêm `Authorization: Bearer`. `STORAGE_BUCKET=photos`, `TEST_STORAGE_BUCKET=photos-test`; cả hai bucket riêng tư. Chỉ lưu server key trong cấu hình Backend local.
4. Dùng quota demo 100 MiB/tài khoản và tối đa 20 MiB/ảnh, đặt mật khẩu A/B trong `.env`, chạy bootstrap test trước. `-EnsureBucket` chọn bucket theo profile. Script chỉ tạo bucket trong project đã chọn, không tạo project hay thay bucket public đang có.
5. Chạy migration/seed trên profile live, thử login → me → refresh → logout, thử A/B và nối lại SSE. Phúc chạy upload vào bucket thật khi module ảnh sẵn sàng. Ghi các giá trị công khai và kết quả đã quan sát, không ghi secret.

Tham khảo: [kết nối PostgreSQL](https://supabase.com/docs/guides/database/connecting-to-postgres), [tạo bucket](https://supabase.com/docs/guides/storage/buckets/creating-buckets), [API keys](https://supabase.com/docs/guides/getting-started/api-keys). Kết nối DB thật đã được xác minh TLS; Storage API đã được kiểm tra có xác thực và có lượt tải/đọc/xóa tệp test.

Kiểm tra kết nối ban đầu: sau khi đổi mạng và áp dụng `networkingMode=mirrored`, WSL đã có địa chỉ và route IPv6. Đã đăng nhập Supabase PostgreSQL 17.12 và chạy `SELECT 1` trong giao dịch chỉ đọc, dùng TLS 1.3 với `sslmode=verify-full` và CA đã cấu hình. Phiên DB dùng `Asia/Ho_Chi_Minh`.

Sau khi chốt profile, đã tạo schema `test_group10` và áp dụng migration `001–002` tại đó. `.env` giữ quota demo 100 MiB/tài khoản và giới hạn ảnh 20 MiB. Chưa chạy migration hoặc seed tài khoản demo trong `public`; hạn mức demo sẽ được lưu vào bảng gói khi seed.

Google OpenID discovery và khóa ký công khai đều trả HTTPS 200. Client ID đã lưu trong `.env`, nhưng đây mới là kiểm tra đường mạng và cấu hình local, chưa xác nhận client bằng một lượt đăng nhập Google thật. Hai handler Google còn thiếu. `.env` đã có `SUPABASE_URL` và khóa máy chủ trong `SUPABASE_SERVICE_ROLE_KEY`; khóa chỉ giữ ở file local bị Git bỏ qua.

Đã đối chiếu `storage.buckets` qua DB và GET có xác thực tới Storage API: `photos` và `photos-test` đều có `public=false`, `file_size_limit=20971520`, `allowed_mime_types=["image/jpeg", "image/png"]`; cả hai API trả HTTP 200. Tiếp đó tải PNG tổng hợp 1×1, 69 byte với tên UUID mới vào `photos-test`: upload và download trả 200, nội dung nhận về khớp từng byte; URL public không kèm khóa trả 400. Xóa đúng tệp test qua API trả 200 và kiểm tra tệp không còn truy cập được. Không sửa tệp demo. Đây là smoke ở lớp Storage, chưa xác nhận luồng upload, quota hoặc quyền sở hữu qua API thư viện/Android.
