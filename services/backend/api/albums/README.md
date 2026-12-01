# Album trực tiếp U011/U012

**Đã chạy pytest 02/12/2026** (memory và PostgreSQL 17 qua `TEST_DATABASE_URL`); chưa ráp với adapter thật của Cương/Phúc. Router độc lập được gắn bằng
`app.include_router(create_router(AlbumDependencies(service, current_user)), prefix="/v1")`.
`current_user` là dependency do Cương cung cấp, trả `CurrentUser(owner_id)` từ phiên đã xác minh.
Test của module tự dựng FastAPI, không nhập `api/main.py`.

- `domain.py`: Album/AlbumPhoto, quy tắc tên và lỗi nghiệp vụ.
- `service.py`: tạo album nguyên tử, danh sách/mở album, trang 30, trả DTO theo OpenAPI.
- `ports.py`: hợp đồng repository, PhotoReadPort, RequestStore và UnitOfWork.
- `memory.py`: fake giao dịch bằng snapshot/khóa, chỉ phục vụ test biệt lập.
- `postgres.py`: repository cho migration 004 và UoW với connection được tiêm.

UoW ghi dùng READ COMMITTED; request adapter phải khóa cả khóa chưa tồn tại rồi đọc
bản đã commit của người giữ khóa trước. UoW đọc dùng REPEATABLE READ để số ảnh và
trang nội dung cùng snapshot. Một savepoint bao album và mọi liên kết U011; lỗi
nghiệp vụ rollback toàn bộ phần này nhưng vẫn lưu lỗi vào yêu cầu ở giao dịch ngoài.
Lỗi lưu request rollback cả album và các liên kết. Gửi lại trả snapshot thành công/lỗi
đã lưu, không tự thực hiện lại. Tên trim, đầu vào chuẩn hóa theo T2 §4.2.18; thứ tự
ảnh đầu vào được giữ trong hash. Nội dung album sắp `added_at,photo_id` theo hợp đồng.

Ảnh chỉ được đọc qua port để kiểm ACTIVE/chủ sở hữu; không kiểm điều kiện thành công
của OCR/embedding. Repository PostgreSQL không tự đọc bảng ảnh của Phúc. RequestStore
bền vững và PhotoReadPort thật chưa có; không dùng MemoryUnitOfWork để ráp với PostgreSQL
hoặc vận hành nhiều tiến trình. Chữ ký và yêu cầu tích hợp ở
[`../assistant/INTEGRATION.md`](../assistant/INTEGRATION.md).

Từ `services/backend` chạy:

```powershell
.venv\Scripts\python -m pytest tests/albums tests/assistant -q
```

Test PostgreSQL tạo/dọn schema ngẫu nhiên riêng, chỉ chạy khi có TEST_DATABASE_URL;
không kiểm được FK 007 hoặc adapter request/ảnh thật bằng các test repository này.
Test fake/concurrency chưa chứng minh khóa đa tiến trình hay restart PostgreSQL.

