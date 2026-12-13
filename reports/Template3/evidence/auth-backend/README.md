# Nghiệm thu local · Tài khoản và nền Backend

## Giai đoạn 2 · Lưu ảnh qua app tích hợp và Storage thật

Commit nền `024a449`; thay đổi của giai đoạn này đang local, chờ review. Runner mới dùng các router mặc định trong `api/composition.py`, Uvicorn/HTTP thật, PostgreSQL Supabase 001–007 và Storage HTTPS thật. Không ghép snapshot nhánh Phúc, không thay router hoặc Storage bằng bản thử. Bucket là `photos-test`, quota tài khoản tổng hợp 100 MiB; dữ liệu chỉ nằm trong schema ngẫu nhiên do runner tạo.

**109/109 kiểm tra đạt.** Chi tiết, timestamp UTC+7, checksum runner/mã nguồn và kết quả dọn dữ liệu: [integrated-storage-live.json](integrated-storage-live.json).

| Phép kiểm | Kết quả |
|---|---|
| JPG/JPEG/PNG, hai ảnh cùng tên | 4 ảnh được lưu; tên là `same.jpg`, `same (1).jpg`, `other.jpeg`, `other.png` |
| Gửi lại request/PUT | Giữ nguyên kết quả; đổi đầu vào hoặc byte trả 409; quota không tính trùng |
| URL ký và nội dung tải lại | 4 bản gốc khớp từng byte, 4 thumbnail JPEG hợp lệ; API URL có no-store, URL public bị chặn |
| Quyền sở hữu | B không ghi vào lô của A, không đọc ảnh/URL/request của A; thiếu phiên bị chặn |
| Quota sau upload | Dùng 1.975 byte, giữ chỗ về 0; B vẫn dùng/giữ chỗ 0 |
| JPG hỏng | PUT trả 422, không tạo ảnh hoàn tất và trả lại giữ chỗ |
| Hai lượt đồng thời xin 60 MiB | Một lượt HTTP 200, một lượt 507; dùng + giữ chỗ không vượt 100 MiB |
| DB và dọn dữ liệu | Có 4 ảnh/12 job PENDING trước khi dọn; đã xóa tệp và schema thử |

Có 8 đối tượng thực sự được lưu. Bảng cleanup còn giữ 2 key dự kiến của lượt JPG hỏng; runner dọn/xác minh đủ 10 key rồi mới xóa schema. Phần giữ chỗ 60 MiB của ca đồng thời cũng mất cùng schema tạm. Không dùng việc dọn schema cuối lượt để suy ra luồng cleanup sau restart của ứng dụng đã đạt.

Chạy lại từ gốc repo, sau khi cấu hình DB/CA và khóa Storage trong `.env` local:

```bash
services/backend/.venv/bin/python tests/contract/run_integrated_storage_acceptance.py --live-storage
```

Runner từ chối bucket test trùng demo, bucket không riêng tư hoặc kết nối DB không có TLS verify-full. Không ghi token, mật khẩu, khóa Storage hoặc URL ký vào bằng chứng. Worker/model/LLM và Android chưa được nghiệm thu trong lượt này; 12 job chỉ được kiểm là đã tạo và đang chờ.

## Giai đoạn 1 sau tích hợp · 08/12

Commit nền `8eb7f7c`; thay đổi kiểm thử đang local, chờ review. Chạy trên nhánh `feature/supabase-auth-verification`, app tích hợp đủ các module, Uvicorn/HTTP thật và Supabase PostgreSQL qua TLS `verify-full` (UTC+7). Chưa nghiệm thu Storage, worker/model, LLM hoặc Android trong lượt này.

| Phạm vi | Kết quả | Bằng chứng |
|---|---|---|
| Schema test tạm, migration 001–007 | 36/36 kiểm tra đạt; migration chạy lại không trùng, seed giữ mật khẩu; schema đã dọn | [integrated-auth-test.json](integrated-auth-test.json) |
| A/B demo trên `public` | 36/36 kiểm tra đạt; readiness, đăng nhập, `/me`, refresh, logout và ca lỗi | [integrated-auth-live.json](integrated-auth-live.json) |
| Schema demo/test sau cập nhật | Cả hai ở 007; RLS bật trên các bảng ứng dụng; A/B vẫn dùng 0 byte và quota 100 MiB; không còn phiên demo hoạt động | [integrated-auth-migrations.json](integrated-auth-migrations.json) |
| Hồi quy tài khoản/nền Backend | 66 ca đạt, không skip, trong 176,70 giây; dùng schema Supabase tạm | [integrated-auth-regression.json](integrated-auth-regression.json) |

Hai lượt HTTP kiểm cả token cũ sau refresh, access/refresh sau logout và việc dùng lại refresh token thu hồi phiên đã xoay. Các ca sai mật khẩu/email chưa đăng ký trả cùng lỗi 401; thiếu mật khẩu trả 422. Không ghi token, mật khẩu hoặc chuỗi kết nối vào bằng chứng.

Chạy lại bằng venv Backend đã cài `requirements.lock`, từ gốc repo:

```bash
services/backend/.venv/bin/python tests/contract/run_integrated_auth_acceptance.py
services/backend/.venv/bin/python tests/contract/run_demo_smoke.py
```

Runner thứ nhất chỉ migrate/seed schema tạm do chính nó tạo. Runner thứ hai yêu cầu `public` đã đủ 001–007 và mật khẩu A/B trong `.env` local, không tự migrate/seed hoặc thay mật khẩu. Chỉ thu hồi các phiên do từng lượt chạy tạo. Các phần ngày 06/12 bên dưới giữ nguyên làm lịch sử của bản trước tích hợp.

Ruff lint/format, kiểm tra phụ thuộc và `git diff --check` đạt; không tìm thấy giá trị secret từ cấu hình local trong các file thay đổi. Để chạy lại hồi quy: `services/backend/.venv/bin/python -m pytest -c services/backend/pyproject.toml -q services/backend/tests/auth services/backend/tests/core --tb=short`.

## Phạm vi và nguồn chạy

- Thời điểm: `2026-12-06T02:28:56.490051+07:00` (UTC+7).
- Commit nền: `d5996c8dc1bd4c2eb37e8f03e3e0c2084570a472`. Lượt chạy có thay đổi local chưa commit (`workingTreeDirty=true`); checksum runner/app nằm trong JSON. Cần người khác chạy lại sau khi thay đổi được review và commit.
- Backend: Uvicorn thật trên loopback, HTTP thật, PostgreSQL Supabase thật qua TLS. Schema mới được tạo cho từng lượt, seed A/B tổng hợp, không ghi bảng demo trong `public`.
- Quota nghiệm thu tài khoản: 100 MiB. Mật khẩu chỉ tạo trong bộ nhớ, không đưa vào bằng chứng.

## Kết quả

| Phép kiểm | Mong đợi | Thực tế |
|---|---|---|
| Bootstrap | Migration 001/002 và A/B trên schema sạch | Đạt |
| TC-U002-01 · đăng nhập và `/me` A/B | HTTP 200, đúng tài khoản | Đạt phần Backend; chưa kiểm UI |
| TC-U002-02 · sai mật khẩu | HTTP 401, không tạo phiên | Đạt phần Backend |
| TC-U002-03 · email chưa đăng ký | Cùng lỗi 401 với sai mật khẩu | Đạt phần Backend |
| TC-U002-04 · thiếu mật khẩu | HTTP 422 | Đạt phần Backend; chưa kiểm UI |
| TC-U002-05 · mất mạng trên điện thoại | UI không mở thư viện khi chưa có phiên hợp lệ | Chưa chạy; cần Android/thiết bị |
| Refresh và thu hồi | Token cũ bị từ chối; dùng lại refresh thu hồi phiên | Đạt qua HTTP thật |
| Logout | Access và refresh sau logout đều bị từ chối | Đạt qua HTTP thật |
| Idempotency nền | Cùng mã/đầu vào giữ một request; đổi đầu vào trả 409 | Đạt qua primitives/giao dịch DB |
| Request status/SSE | Chủ sở hữu đọc được; tài khoản khác bị chặn | Đạt qua HTTP thật |
| Dọn dữ liệu | Xóa đúng schema tạm của lượt chạy | Đạt |

Tổng cộng **18 kiểm tra Backend đạt**. Chi tiết đã lược token/mật khẩu: [acceptance.json](acceptance.json). Đây chưa phải nghiệm thu toàn bộ U002 trên Android hoặc idempotency của toàn bộ nghiệp vụ album.

## Hợp đồng các miền

Đọc snapshot vào thư mục tạm; không merge hoặc sửa file owner khác. Root API tạm có **35 operation** và **120 ví dụ**, cùng **3 operation model** kiểm riêng. Các tài liệu/refs/schema/ví dụ đều đạt; không suy ra handler hoặc nghiệp vụ đã chạy.

| Miền snapshot | Commit |
|---|---|
| library | `f842576c6ea43aac4cbe4fbe3f72c5460274565e` |
| search | `e62594588f497ced496fc3cba9db87c27ac5b7ed` |
| assistant | `320c3a40635184a7b95a4ad75c1a9616c77bd8c2` |

Chi tiết: [contracts.json](contracts.json).

## Ghép thử thư viện

- Snapshot thư viện: `f842576c6ea43aac4cbe4fbe3f72c5460274565e`.
- Dùng app factory/auth của Cương, PostgreSQL thật và migration 003. Storage dùng **InMemoryStorageGateway (FAKE)**, quota fixture 10 MiB; không dùng khóa Storage hoặc tệp demo.
- Kiểm đăng nhập A/B, router có `/v1` một lần, truy cập thiếu phiên, giữ hai ảnh trùng tên với hậu tố `(1)`, quota theo byte gốc, chặn tài khoản khác đọc ảnh, và requestId cùng/khác đầu vào.
- **1 ca tích hợp đạt**. Chi tiết: [library-preview.json](library-preview.json).
- Chưa chạy upload lên Storage thật qua module thư viện, worker/OCR/model, luồng nền cleanup hoặc Android.

## Hồi quy nền Backend

Bộ hồi quy đạt **108 ca**, 2 skip Google và 1 cảnh báo deprecation test adapter, trong 259,63 giây. Kết quả này là tóm tắt từ output thực tế của lượt chạy; xem [regression.json](regression.json).

Rà soát sau kiểm thử: Ruff lint/format, kiểm tra phụ thuộc và `git diff --check` đều đạt. DB không còn schema tạm của các runner; schema `test_group10` vẫn còn, `public` chưa có bảng ứng dụng. Không tìm thấy giá trị mật khẩu/khóa máy chủ trong các file Git có thể theo dõi.

## Chạy lại

Từ gốc repo, dùng venv Backend và `.env` đã cấu hình DB test/CA:

```bash
services/backend/.venv/bin/python tests/contract/run_auth_acceptance.py
services/backend/.venv/bin/python tests/contract/check_contracts.py --snapshot library=f842576c6ea43aac4cbe4fbe3f72c5460274565e --snapshot search=e62594588f497ced496fc3cba9db87c27ac5b7ed --snapshot assistant=320c3a40635184a7b95a4ad75c1a9616c77bd8c2 --output reports/Template3/evidence/auth-backend/contracts.json
services/backend/.venv/bin/python tests/contract/check_library_integration.py --ref f842576c6ea43aac4cbe4fbe3f72c5460274565e
```

Các commit snapshot phải có trong Git local (fetch các nhánh tương ứng trước). Windows dùng Python trong `.venv/Scripts/python.exe`. Chưa chạy trọn các runner trên Windows.

## Khởi tạo demo và kiểm tra HTTP thật ngày 06/12

Đã chạy `db/migrate.py --profile live --through 002` trên schema `public` đang trống và seed A/B bằng module `api.auth.seed --profile live`. Tài khoản là `demo.a@example.com` và `demo.b@example.com`, mỗi tài khoản 100 MiB. Mật khẩu lưu trong `.env` local; không đưa vào bằng chứng hoặc Git.

Runner `tests/contract/run_demo_smoke.py` đạt **23/23 kiểm tra** qua Uvicorn/HTTP thật và Supabase PostgreSQL với TLS. Hai tài khoản đều đi qua login → `/me` → refresh → `/me` → logout. Token cũ sau refresh và access/refresh sau logout bị từ chối. Runner đã dừng server và thu hồi đúng các phiên thử của nó; tài khoản demo được giữ để tích hợp. Chi tiết: [demo-smoke.json](demo-smoke.json).

Chạy lại từ gốc repo: `services/backend/.venv/bin/python tests/contract/run_demo_smoke.py`. Runner này dùng `live/public`, không seed hoặc migrate và không thay mật khẩu. Chưa chạy trên laptop demo của Phúc hoặc Android; chưa kiểm upload qua thư viện với Storage thật.

## Còn cần bàn giao

- Review/commit các thay đổi local và có một thành viên khác chạy lại theo SHA đã duyệt.
- Chuyển cấu hình demo qua kênh riêng của nhóm và chạy lại trên máy demo của Phúc; DB `public` và A/B đã sẵn sàng.
- Huy/Cương kiểm TC-U002-05 trên điện thoại; Phúc/Cương chạy tiếp các ca upload đồng thời vượt quota, lỗi tạm thời/retry và worker trên máy demo. Lượt upload cơ bản với Storage thật đã đạt bên dưới.
- Hợp đồng Assistant mới ở `320c3a4` còn cần adapter bền vững cho các port `pending_turns`, `proposal_lock`, `bind_proposal`, `update_execution` và thống nhất ánh xạ alias. Lượt này chỉ kiểm schema/ví dụ của Assistant, chưa ghép runtime hoặc nghiệm thu restart U018.

## Upload qua Storage thật ngày 06/12

Ghép nguyên bản thư viện Phúc tại `f842576c6ea43aac4cbe4fbe3f72c5460274565e` với nền Backend hiện tại trong thư mục tạm. API gọi qua FastAPI TestClient trong tiến trình; xác thực và PostgreSQL thật, Storage gọi HTTPS thật vào bucket riêng tư `photos-test`. Migration 003 chỉ áp dụng trên schema ngẫu nhiên của lượt thử; `public` vẫn ở 001–002. Quota fixture là 10 MiB.

**1 ca tích hợp đạt, gồm 44 phép kiểm**, thời gian pytest 39,62 giây; còn 1 cảnh báo deprecation TestClient đã biết. Kết quả chi tiết: [library-storage-live.json](library-storage-live.json).

- Hai PNG 8×8 khác nội dung, mỗi ảnh 77 byte, cùng tên `same.png`; giữ cả hai với tên `same.png` và `same (1).png`.
- Lưu thật 4 đối tượng: 2 bản gốc và 2 thumbnail JPEG. URL ký tải được cả 4; hai bản gốc khớp từng byte, URL public không truy cập được.
- Cùng request/đầu vào trả lại kết quả; khác đầu vào trả 409. PUT lại cùng byte giữ kết quả và không tăng quota lần nữa.
- Quota giữ chỗ 154 byte trước upload; sau upload dùng 154 byte, giữ chỗ về 0. DB có 2 ảnh và 6 job chờ, chưa chạy worker.
- B không xem được ảnh, lấy URL hoặc đọc request của A; thiếu phiên không được cấp URL.
- Đã xóa đủ 4 đối tượng và schema tạm. Kiểm tra sau lượt chạy: bucket test không còn đối tượng, A/B demo vẫn có quota đã chốt và dùng 0 byte; schema test gốc giữ nguyên.

Chạy lại:

```bash
services/backend/.venv/bin/python tests/contract/check_library_integration.py --ref f842576c6ea43aac4cbe4fbe3f72c5460274565e --live-storage
```

Cờ `--live-storage` bật ghi/xóa dữ liệu tổng hợp trên bucket test; runner kiểm bucket tồn tại, riêng tư và khác demo trước khi chạy. Không có cờ này vẫn dùng Storage giả như lượt preview trước. Chưa kiểm quota đồng thời sát giới hạn, lỗi Storage/cleanup qua restart, worker/model, Android hoặc máy demo của Phúc; kết quả này chưa đóng toàn bộ TC-U006.
