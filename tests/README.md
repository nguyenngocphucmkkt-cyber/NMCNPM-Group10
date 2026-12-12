# Test liên module

Test của từng module nằm trong module đó (`services/*/tests/`, `android/app/src/test`). Thư mục này chỉ chứa test chạm nhiều module.

| Thư mục | Nội dung | Chủ |
|---|---|---|
| `contract/` | Kiểm tra producer FastAPI và consumer Android khớp `contracts/` và ví dụ của từng miền | Cương |
| `e2e/` | Luồng hai tài khoản từ đăng nhập đến tạo album qua tác nhân, chạy cùng `scripts/demo/smoke.ps1` | Huy |

Mỗi lần chạy ghi lại SHA, profile, chế độ của từng phụ thuộc (thật hay fixture) và revision mô hình. Chỉ đánh dấu đạt cho kết nối đã chạy với dịch vụ thật.

## Chạy Backend và hợp đồng cùng nhau

Dùng Python trong môi trường Backend đã cài nhóm phụ thuộc `test`. Từ gốc repository:

```powershell
.\services\backend\.venv\Scripts\python.exe -m pytest -c services/backend/pyproject.toml services/backend/tests tests/contract -q
```

Trên Linux/WSL, thay đường dẫn Python bằng `services/backend/.venv/bin/python`. Khi đã kích hoạt môi trường Backend, có thể dùng `python -m pytest` với cùng tham số. Luôn giữ `-c services/backend/pyproject.toml` để đăng ký đúng marker `integration` và `live_storage`.

Để kiểm tra thu thập mà chưa chạy fixture hoặc kết nối DB:

```bash
python -m pytest -c services/backend/pyproject.toml services/backend/tests tests/contract --collect-only -q
```

Từ thư mục `services/backend`, lệnh tương đương là `python -m pytest -c pyproject.toml tests ../../tests/contract -q`.

Fixture nền đọc DB test/CA từ `.env` qua `Settings`, tạo schema ngẫu nhiên rồi dọn đúng schema đó. Fixture của từng module có thể cần cờ môi trường riêng; thiếu phụ thuộc thì ghi skip, không tính là đạt. Storage thật và LLM thật vẫn cần bật rõ cờ riêng; lệnh chạy chung không tự bật các dịch vụ này.

Riêng sandbox tìm kiếm dùng `TEST_DATABASE_URL` trong môi trường tiến trình và yêu cầu DB `group10_test` trên loopback, theo `services/backend/api/search/README.md`. Thiếu biến này thì các ca sandbox, kể cả ca vector ghi sẵn, được skip. Không dùng URL Supabase để chạy sandbox local; fixture nền/contract vẫn có thể đọc DB test Supabase từ `.env` độc lập.

## Helper và fixture

- `group10_db_fixtures.py` là plugin fixture DB chung cho Backend và contract.
- Helper trợ lý nằm ở `services/backend/tests/assistant/helpers.py`; helper thư viện nằm ở `services/backend/tests/library/helpers.py`. Test import bằng đường dẫn đầy đủ, chẳng hạn `from services.backend.tests.library.helpers import jpeg`.
- Không dùng `from conftest import ...`: tên này có thể trỏ sang một bộ test khác khi đổi thứ tự chạy. `conftest.py` dùng để pytest đăng ký fixture trong phạm vi thư mục; dữ liệu và hàm dùng chung nên đặt trong module có tên và đường dẫn rõ ràng.
- `contract/test_collection.py` kiểm ba thứ tự thu thập: Backend trước, contract trước từ thư mục Backend, và chọn xen kẽ các file. Một ca riêng xác nhận thiếu DB tìm kiếm được ghi skip. Các ca này không gọi DB/Storage/LLM thật.

## Kiểm chứng phiên và SSE qua HTTP thật

```bash
services/backend/.venv/bin/python tests/contract/run_session_sse_acceptance.py
```

Runner đọc DB test/CA từ cấu hình local, yêu cầu TLS `verify-full`, tạo schema ngẫu nhiên và áp dụng migration 001–007. Uvicorn chạy trên cổng loopback tạm; API và DB thật xử lý phiên/SSE, tiến độ request do runner ghi qua các hàm nền. Kiểm heartbeat, reconnect, quyền A/B, refresh/logout/hết hạn, dùng lại refresh token, trạng thái sau khởi động lại và cursor kết thúc. Mỗi lần chạy dọn đúng schema đã tạo, ghi bằng chứng không chứa bí mật vào `reports/Template3/evidence/auth-handoff/session-sse.json`; có thể đổi bằng `--output`.

Đây là runner opt-in, không tự chạy trong pytest. Poll/heartbeat thử là 0,25/1 giây; không đổi mặc định Backend. Không chạy Storage, model, LLM, worker hoặc tác vụ album, và không chứng minh khôi phục tác vụ sau crash. Android với Supabase thật dùng helper riêng theo [README tài khoản](../android/app/src/main/java/vn/group10/photos/feature/auth/README.md).
