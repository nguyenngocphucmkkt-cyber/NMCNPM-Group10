# Album trực tiếp U011–U014

**Đã chạy pytest 02/12/2026, bổ sung U012 đổi tên, U013, U014 ngày 03/12/2026** (memory và PostgreSQL 17 qua `TEST_DATABASE_URL`); chưa ráp với adapter thật của Cương/Phúc. Router độc lập được gắn bằng
`app.include_router(create_router(AlbumDependencies(service, current_user)), prefix="/v1")`.
`current_user` là dependency do Cương cung cấp, trả `CurrentUser(owner_id)` từ phiên đã xác minh.
Test của module tự dựng FastAPI, không nhập `api/main.py`.

- `domain.py`: Album/AlbumPhoto, quy tắc tên, danh sách ảnh và lỗi nghiệp vụ.
- `service.py`: tạo, đổi tên, xóa album, thêm/gỡ ảnh; danh sách/mở album, trang 30, trả DTO theo OpenAPI.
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

## Thao tác bổ sung

| UC | Endpoint | Body | Thành công |
|---|---|---|---|
| U012 luồng 2 | `PATCH /albums/{albumId}` (`renameAlbum`) | `requestId,name` | 200 `requestId,album` |
| U014 | `DELETE /albums/{albumId}` (`deleteAlbum`) | `requestId` | 200 `requestId,albumId` |
| U013 luồng 1 | `POST /albums/{albumId}/photos` (`addAlbumPhotos`) | `requestId,photoIds[]` | 200 `requestId,addedPhotoIds,skippedPhotoIds,album` |
| U013 luồng 2 | `DELETE /albums/{albumId}/photos` (`removeAlbumPhotos`) | `requestId,photoIds[]` | 200 `requestId,removedPhotoIds,skippedPhotoIds,album` |

Cả bốn dùng chung `_execute` với tạo album: một savepoint cho nghiệp vụ dưới khóa
`(owner, requestId)`. Thành công và lỗi nghiệp vụ được lưu, gửi lại cùng đầu vào trả
snapshot cũ, khác đầu vào hoặc khác thao tác trả `IDEMPOTENCY_CONFLICT`/409. Hash
gồm `action_type` (`RENAME_ALBUM`, `DELETE_ALBUM`, `ADD_PHOTOS`, `REMOVE_PHOTOS` như
migration 006), tham số (`new_name` hoặc `album_id`) và targets theo thứ tự gửi. Album
của owner khác và album không tồn tại cùng trả `ALBUM_NOT_FOUND`/404.

- Đổi tên: cùng quy tắc với tạo album. Đổi về chính tên hiện tại là thành công. Hai
  lần đổi tên đồng thời về cùng một tên dựa vào `albums_owner_name_unique`; lần sau
  nhận 409. Chỉ cột `name` thay đổi.
- Xóa: xóa dòng `albums`, `album_photos` theo `ON DELETE CASCADE`. Không gọi
  PhotoReadPort, không chạm ảnh gốc hay quota. Gửi lại cùng mã sau khi xóa trả kết
  quả đã lưu; mã mới trên album đã xóa trả 404.
- Thêm ảnh: cần 1 ảnh trở lên, không lặp (`INVALID_PHOTO_SELECTION`/422). Khóa album
  (`FOR NO KEY UPDATE`) rồi kiểm mọi ảnh qua PhotoReadPort trong cùng giao dịch. Một
  ảnh không khả dụng làm từ chối cả lô (`PHOTO_UNAVAILABLE`/404). Ảnh đã có được đưa
  vào `skippedPhotoIds` và giữ `added_at` cũ. Thêm chạy song song với xóa album sẽ chờ
  thao tác xóa commit rồi trả 404, không thành lỗi FK.
- Gỡ ảnh: chỉ xóa liên kết. Ảnh không có trong album, kể cả mã của tài khoản khác, được
  đưa vào `skippedPhotoIds`. Không gọi PhotoReadPort.
- Tên chứa NUL bị từ chối 422 trước khi giữ requestId vì PostgreSQL text/jsonb không
  lưu được NUL. Áp dụng cho cả tạo album.

**Khác T2:** T2 §3.3.3 mô tả `addPhotos/removePhotos/delete` trả ExecutionResult
từng mục, cho PARTIAL và `resumeIncomplete`, và `delete` nhận nhiều album. Bản này
dùng một giao dịch cho mỗi yêu cầu. Kết quả chỉ là thành công toàn bộ hoặc lỗi
toàn bộ, nên không có PARTIAL hay phần cần thử lại. Mỗi yêu cầu xóa một album.
Hai endpoint DELETE nhận body JSON có `requestId`; Retrofit cần
`@HTTP(method = "DELETE", hasBody = true)`.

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

