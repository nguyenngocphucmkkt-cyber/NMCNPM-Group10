# Module thư viện ảnh · Ngọc Phúc

U006 (tải ảnh), U007 (xem thư viện/chi tiết), U015 (dung lượng). Hợp đồng: [`contracts/openapi/library.yaml`](../../../../contracts/openapi/library.yaml). Bảng: [`db/migrations/003_library.sql`](../../../../db/migrations/003_library.sql).

> Bản do AI agent hỗ trợ viết ngày 04/12/2026, **chưa được Quân review**, chưa chạy với Supabase Storage thật, xác thực thật trên `dev` hay Android.

## Thành phần

| File | Vai trò |
|---|---|
| `router.py` | `create_router(LibraryDeps(service, current_owner))`: 6 operation. Không tự xác thực; `current_owner` là dependency trả `owner_id` từ phiên. |
| `service.py` | `LibraryService` (giữ chỗ, nhận tệp, đọc, ký URL), `PostgresPhotoAccess` (port đọc ảnh cho Album/Tác nhân). |
| `repository.py` | SQL trên `photos`, `upload_items`, `image_jobs`, quota từ `users` + `storage_plans`. |
| `storage.py` | `SupabaseStorageGateway` (REST, khóa máy chủ), `InMemoryStorageGateway` (**FAKE** cho test). |
| `cleanup.py` | `CleanupReaper` + `CleanupScheduler`: dọn Storage bền vững theo bảng `upload_cleanup_tasks` (lease, backoff, rào lượt chết); chạy nền qua lifespan của router. |
| `images.py` | Kiểm JPEG/PNG bằng giải mã thật, giới hạn pixel, thumbnail 512 px. |
| `requests_port.py` | Ghi `processing_requests`: dùng `api.core.requests` của Cương nếu có, nếu chưa thì bản local tối giản. |

Luồng một mục (sửa theo review 04/12): giao dịch ngắn cấp `attempt_id` mới, đặt `UPLOADING`, gài việc dọn `ARMED` cho key riêng của lượt `<owner>/<photo>/<attempt_id>/original.<ext>` và `.../thumb.jpg` → ngoài giao dịch kiểm byte/giải mã, ghi bản gốc + thumbnail → giao dịch ngắn khóa `users` rồi mục, chỉ commit nếu mục vẫn `UPLOADING` với đúng `attempt_id`; cấp tên `bien (1).jpg` nếu trùng, ghi `photos` + 3 `image_jobs` + `used_bytes`, `STORED`, việc dọn của lượt thắng chuyển `DONE` trong cùng giao dịch. Lượt bị tiếp quản ghi vào namespace của chính nó nên không thể ghi đè byte của lượt thắng; khi commit bị từ chối, nó chỉ dọn key của mình. DB lỗi quanh lúc commit: đọc lại; nếu mục đã `STORED` với đúng lượt thì trả thành công (mất phản hồi), nếu chưa thì dọn và trả 503. Lỗi sau khi đã (hoặc có thể đã) ghi Storage: `CLEANUP_PENDING` + việc dọn đến hạn ngay, chạy inline; chưa xóa được thì việc ở lại DB với backoff 30/60/120/300/600 s và được luồng nền, lần gửi lại của người dùng hoặc tiến trình khởi động lại xử lý tiếp. Giữ chỗ chỉ trả bằng UPDATE có điều kiện (`CLEANUP_PENDING` + đúng `attempt_id`). Không xóa key đang được `photos` tham chiếu. Gửi lại mục `STORED` cùng SHA-256 trả cùng `photoId`; khác byte trả 409.

## Việc cần owner khác ráp (không sửa giùm)

**Cương** – `api/main.py` và `pyproject.toml`:

```python
# api/main.py, trong create_app() sau khi có settings/pool:
import os
from typing import Annotated
from fastapi import Depends
from api.core.dependencies import current_identity
from api.core.uow import PostgresUnitOfWork
from api.library.router import LibraryDeps, create_router as library_router
from api.library.service import LibraryConfig, LibraryService
from api.library.storage import SupabaseStorageGateway


def current_owner(identity: Annotated[object, Depends(current_identity)]):
    return identity.owner_id


library = LibraryService(
    PostgresUnitOfWork(pool),  # pool đã open trong lifespan; có thể khởi tạo service trong lifespan.
    SupabaseStorageGateway(
        settings.supabase_url, settings.supabase_service_role_key.get_secret_value(), settings.storage_bucket
    ),
    LibraryConfig.from_env(os.environ),
)
app.include_router(library_router(LibraryDeps(library, current_owner)), prefix="/v1")
```

- Thêm `pillow==13.0.0` vào dependencies Backend (thumbnail/kiểm ảnh). Bản đã kiểm: Pillow 13.0.0.
- `/health/ready` có thể kiểm thêm migration `003` khi router thư viện được bật.
- Gộp `paths`/`components` Library* vào `root.yaml`, thay `LibraryBearerAuth` bằng `bearerAuth` chung.

**Quân** – truyền `PostgresPhotoAccess(error_factory=lambda: AlbumError("PHOTO_UNAVAILABLE", "Ảnh không khả dụng.", 404), service=library)` làm `PhotoReadPort/PhotoAccessPort`; `sign(owner_id, photo_id, variant)` thay cho `PhotoUrlSigner`.

**Huy** – OCR lưu `ocr_normalized` theo `image_worker.ocr.normalize_text` (bỏ dấu, `đ→d`, chữ thường); chuẩn hóa từ khóa tìm kiếm cùng quy tắc. Tìm kiếm chỉ lấy ảnh `ACTIVE` có ba trạng thái `SUCCEEDED`.

## Test

```powershell
# Từ services\backend, .venv của Backend (cần fastapi, psycopg, pillow, pytest, PyYAML, jsonschema):
$env:LIBRARY_TEST_DATABASE_URL = "<DSN PostgreSQL test riêng có vector+postgis>"
.\.venv\Scripts\python.exe -m pytest tests\library -q
# Storage thật, chỉ bucket test:
$env:LIBRARY_LIVE_STORAGE = "1"; .\.venv\Scripts\python.exe -m pytest tests\library\test_storage_live.py -q
```

Không có DSN thì ca DB bị skip. `test_core_wiring.py` chỉ chạy khi `api/core` của Cương đã có trong working tree. Kết quả lượt chạy của AI agent ghi ở [`docs/demo-runbook-phuc.md`](../../../../docs/demo-runbook-phuc.md).

## Còn mở

- Enum `PENDING/UPLOADING/STORED/FAILED`, mã lỗi và ngưỡng (100 mục/lô, giữ chỗ cả lô, 10 phút coi luồng truyền là chết) chờ Quân duyệt.
- Luồng nền dọn chạy trong mỗi tiến trình API có router (mặc định 30 s/lần, `LibraryDeps(run_cleanup=True)`), dựa vào lifespan router mà FastAPI gộp khi `include_router`; đã kiểm với FastAPI 0.165, chưa kiểm trong `create_app()` thật của Cương ngoài bản sao test. Key của lượt chết mà vẫn ghi tới Storage SAU khi đã bị dọn (ghi quá chậm, vượt timeout) có thể thành tệp mồ côi trong namespace riêng: không sai dữ liệu, không tính quota, chưa có tác vụ quét định kỳ.
- `expiresAt` tính bằng giờ máy API trước khi ký, nên sớm hơn hạn thật của Storage vài mili giây.
- Chưa có API đổi tên/xóa/yêu thích (luồng phụ sau mốc chính).

## Ghép với nhánh tìm kiếm e625945 (04/12/2026)

Đã đối chiếu contracts/model.yaml của Huy: worker gửi POST /encode/image với byte JPEG/PNG, nhận vector/model/revision, đúng 1024 chiều; model/checkpoint PE-Core-L14-336, revision được Huy chốt bafb0f76541d399057e980a25947f67acec76575. Chưa ghi revision thật vào .env.example nhóm của Huy hoặc khẳng định đã chạy GPU.

Search đọc port SQL library_search_photos. Migration 003 đã bổ sung view 15 cột theo services/backend/api/search/README.md của Huy, không đưa storage_key/thumbnail_key ra port. View security_invoker, không tự updatable, không cấp quyền cho anon/authenticated/PUBLIC; service_role chỉ SELECT nếu role tồn tại, Backend owner giữ quyền đọc nội bộ. View không thay owner filter của Search; Huy vẫn lọc owner/lifecycle và ba trạng thái phân tích trước xếp hạng.

Thay đổi này mới được kiểm cú pháp SQL/PLpgSQL với pglast 8.9, **chưa áp dụng hoặc chạy hai test DB mới** ở test_search_projection.py vì người dùng chọn giữ lượt test DB bị chặn. Các kết quả 87/50 trong runbook là lượt trước khi thêm view, với SHA-256 migration 003 bb4651b5364aae44efc279496f53eb347a3d5d2fbc051c3f8237c0b25479125b.

Test test_model_handoff.py dùng server thật của Huy với encoder FAKE, không cần DB/GPU/Storage; nó chỉ kiểm wire format và việc worker không retry OOM, không phải bằng chứng embedding thật.
