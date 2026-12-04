# Runbook máy demo và trạng thái phần Ngọc Phúc

Chủ: Ngọc Phúc. Cập nhật 04/12/2026 ~01:50 (UTC+7) sau phiên AI agent làm việc qua đêm theo [`services/worker/AGENT-FULL-SCOPE.md`](../services/worker/AGENT-FULL-SCOPE.md). **Toàn bộ mã dưới đây chưa commit, chưa được Quân review.** Agent review cần đọc trực tiếp working tree.

## 1. Trạng thái theo chặng

| Chặng | Trạng thái | Đã có | Còn thiếu / điểm chặn |
|---|---|---|---|
| A. Hợp đồng thư viện | **PARTIAL** | Rà 6 operation; đổi 401 → `INVALID_SESSION`, 409 trùng requestId → `IDEMPOTENCY_CONFLICT` (khớp nền Cương), thêm 507 cho PUT. OpenAPI 3.1 hợp lệ, 12 ví dụ khớp schema; FastAPI sinh đúng path/method/operationId. | Quân chưa duyệt enum/mã lỗi. Chưa gộp vào `root.yaml` (Cương). DTO ảnh chưa có width/height/tọa độ cho màn chi tiết (đề xuất, chưa đổi). |
| B. Migration 003, seed tỉnh, hàng đợi | **PARTIAL** | `db/migrations/003_library.sql`; áp dụng được sau 001/002 thật của Cương bằng runner `db/migrate.py` của Cương (lần 2 không áp lại). Queue claim/heartbeat/complete/fail/recover/requeue kiểm trên PostgreSQL thật. Importer + validator tỉnh, test bằng hình học tổng hợp. | 001/002 chưa có trên `dev`. **Chưa có dữ liệu ranh giới tỉnh thật** (nguồn ứng viên ghi ở `db/seed/phuc_provinces/README.md`, chưa xác minh giấy phép). Chưa chạy trên Supabase (PG 17.12). |
| C. Backend thư viện/upload | **PARTIAL** | `services/backend/api/library/`: giữ chỗ nguyên tử, PUT stream (spool 1 MiB), kiểm ảnh bằng giải mã, thumbnail 512 px, tên `(1)`, replay theo SHA-256, bù trừ Storage/DB, cấp URL theo owner/ACTIVE, `PostgresPhotoAccess` cho Quân. Ghép thử vào `create_app()` + xác thực phiên của Cương trong bản sao: đạt. | Chưa đăng ký router vào `api/main.py` (Cương). Backend cần thêm `pillow==13.0.0`. Chưa chạy với Supabase Storage thật (có test opt-in). Chưa có lịch gọi `retry_cleanup` cho mục `CLEANUP_PENDING` sau khi khởi động lại. |
| D. Worker | **PARTIAL** | EXIF/GPS/orientation, adapter PaddleOCR (khởi tạo một lần), client `/encode/image` (kiểm 1024 chiều/NaN/revision, OOM không retry), vòng lặp heartbeat + mất lease bỏ kết quả, `preflight`, `requeue`, tệp trạng thái. | **OCR thật NOT RUN**: môi trường agent không tải được mô hình PaddleOCR (máy chủ mô hình bị chặn). **Encoder thật NOT RUN**: chưa có dịch vụ/`model.yaml` của Huy. Chưa chạy `run` với Supabase. |
| E. Android feature/library | **PARTIAL** | MVVM: `UploadCoordinator` (requestId/itemId cố định, chỉ gửi lại mục lỗi), `ApiLibraryRepository` (OkHttp stream), Fake có nhãn, 3 màn Compose, `LibraryFeature` điểm ráp. | **Cập nhật 04/12 tối:** Gradle shell Huy đã có (e625945); `compileDebugKotlin` đạt trên Windows, unit test/APK chưa có kết quả do lỗi môi trường (mục 15–16). Lịch sử: Mới biên dịch phần Kotlin thuần bằng kotlinc và chạy 8 test với shim JUnit; `ApiLibraryRepositoryTest`, ViewModel, Compose chưa biên dịch. |
| F. start.ps1 và runbook | **PARTIAL** | `scripts/demo/start.ps1` (`-Profile test\|live`, `-DryRun`, `-Status`, `-Stop`, `-OpenTunnel`, quản lý PID + thời điểm start, không chạy trùng, không in bí mật). Runbook này. | **NOT RUN**: môi trường agent không có PowerShell (tải bản PowerShell bị từ chối), chưa chạy cả parser. Entrypoint model nay là `server:app` (Huy e625945, mặc định của script); parser PS 5.1 đạt ở mục 14, chưa chạy script. Chưa kiểm GPU/RAM máy demo (không có shell trên máy: thiếu dung lượng đĩa để khởi động môi trường). |
| G. Kiểm thử và bằng chứng | **PARTIAL** | `reports/Template3/evidence/TC-U006-01..05/README.md`: tiền kiểm API + PostgreSQL thật, Storage/xác thực giả, có Expected/Actual. | Nghiệm thu hệ thống thật cả 5 ca: **NOT RUN**. |

## 2. Lệnh kiểm và kết quả thật của lượt này

Chạy ngày 04/12/2026 trên môi trường Linux của AI agent (không phải máy demo), Python 3.13.18, PostgreSQL 16.15 cục bộ + pgvector 0.6.0 + PostGIS 3.4.2. Supabase dùng PostgreSQL 17.12/pgvector 0.8.2/PostGIS 3.3.7 nên vẫn cần chạy lại trên schema test của Supabase.

| # | Lệnh (từ thư mục ghi chú) | Phụ thuộc | Kết quả |
|---|---|---|---|
| 1 | `services/worker`: `python -m pytest tests -q` | Không DB; Paddle/HTTP/Storage **giả** | 68 passed, 21 skipped (ca DB/live) |
| 2 | Như 1 + `WORKER_TEST_DATABASE_URL=<PG test>` | PG thật; 001/002 rút gọn cho test | 87 passed, 2 skipped (live OCR/model) |
| 3 | Như 2 + `WORKER_PREREQ_MIGRATIONS_DIR=<001/002 của Cương>` | PG thật; 001/002 thật | 87 passed, 2 skipped |
| 4 | gốc repo: `python -m pytest db/seed/phuc_provinces -q` + DSN | PostGIS thật; hình học tổng hợp | 10 passed |
| 5 | `services/backend`: `LIBRARY_TEST_DATABASE_URL=<PG test> python -m pytest tests/library -q` | PG thật; Storage + danh tính **giả** | 26 passed, 2 skipped (wiring Cương, Storage thật) |
| 6 | Như 5 trong bản sao có `api/core` + 001/002 của Cương, `LIBRARY_TEST_USE_CORE_REQUESTS=1` | PG thật; `begin_request/update_request`, `create_app`, xác thực phiên thật của Cương; Storage giả | 27 passed, 1 skipped (Storage thật) |
| 7 | Runner `db/migrate.py` của Cương trên schema tạm với 001–003 | PG thật | Lần 1 áp `001, 002, 003`; lần 2 `[]` |
| 8 | Kiểm OpenAPI + 12 ví dụ + so path/method/operationId với FastAPI | Không | Hợp lệ, khớp |
| 9 | kotlinc 2.0.21: `model/`, `domain/`, `LibraryRepository`, `FakeLibraryRepository`, `UploadCoordinatorTest` | Shim JUnit/coroutines-test **tạm ngoài repo** (không tải được Maven Central) | 8/8 PASS |
| 10 | `WORKER_LIVE_OCR=1 pytest tests/test_live.py` | PaddleOCR 3.8.0 + PaddlePaddle 3.3.1 cài thật | **FAILED/BLOCKED**: `OCR_UNAVAILABLE` – không tải được mô hình (HuggingFace/BOS/ModelScope/AIStudio đều bị chặn mạng) |
| 11 | ruff (E, F, I, UP, B) cho worker, library, tests | Không | All checks passed |

Schema test tạm đã được dọn sau mỗi lượt. Không chạm DB/bucket demo, không dùng secret.

## 3. Chạy trên máy demo từ checkout sạch (Windows)

Điều kiện từ owner khác: nền Backend + `bootstrap.ps1` (Cương), dịch vụ mô hình + entrypoint (Huy), `.env` đã điền, CA Supabase ở `secrets/`.

```powershell
# 1) Môi trường worker (chỉ một lần; KHÔNG chạy trong start.ps1)
cd services\worker
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test,ocr]"
.\.venv\Scripts\python.exe -m pytest tests -q
.\.venv\Scripts\python.exe -m image_worker analyze ..\..\demo\private\anh-mau.jpg --show-text   # OCR thật lần đầu tải mô hình
cd ..\..

# 2) Backend: Cương chạy bootstrap (cài phụ thuộc, migration 001–003, seed). Thêm pillow vào Backend.
.\scripts\demo\bootstrap.ps1 -Profile test

# 3) Kiểm tra trước, không khởi động gì
.\scripts\demo\start.ps1 -Profile test -DryRun
.\services\worker\.venv\Scripts\python.exe -m image_worker preflight

# 4) Khởi động (test: không mở tunnel). Huy cung cấp module app của dịch vụ mô hình.
.\scripts\demo\start.ps1 -Profile test -ModelApp "server:app"
.\scripts\demo\start.ps1 -Profile test -Status
# Demo thật, chỉ khi đã có xác thực thật và NGROK_DOMAIN:
.\scripts\demo\start.ps1 -Profile live -ModelApp "server:app" -OpenTunnel

# 5) Dừng đúng các tiến trình script đã mở
.\scripts\demo\start.ps1 -Profile live -Stop
```

- `start.ps1` chạy theo thứ tự preflight (DB + migration 003, bucket riêng tư, model qua POST `/tokenize` khớp `MODEL_REVISION`, Paddle) → model `127.0.0.1:8002` → API `127.0.0.1:8000` → worker → ngrok chỉ tới 8000. Thiếu điều kiện thì liệt kê và thoát mã 2, không mở tiến trình.
- PID và log: `demo\private\run\` (đã nằm trong `.gitignore`). Trạng thái worker: `services\worker\.run\worker-status.json`.
- Cổng đã có tiến trình không do script mở: báo và dừng, không kill. `-Stop` chỉ dừng PID có thời điểm start khớp tệp đã ghi.
- ngrok dùng cờ `--url` (ngrok v3 mới); nếu bản cài cũ chỉ có `--domain` thì cần cập nhật ngrok hoặc sửa dòng lệnh, chưa kiểm.
- Tình trạng máy (đã ghi trong T2/T3, chưa đo lại ở phiên này): i5-12450HX, 15,7 GiB RAM, RTX 2050 4 GiB, driver 581.86. Đo lại bằng `nvidia-smi` và Task Manager trước diễn tập; lịch GPU do Huy và Phúc thống nhất, AI agent không tự lập. Máy hiện **thiếu dung lượng đĩa** (môi trường shell cục bộ của ứng dụng AI agent không khởi động được vì cần tới 17 GB trống); nên dọn ổ trước khi cài PaddleOCR và checkpoint.

## 4. Ba việc ưu tiên tiếp theo

1. **Chạy thật trên máy demo:** cài `[ocr]`, chạy `image_worker analyze` với một ảnh mẫu có chữ, chạy `pytest` worker/library với `TEST_DATABASE_URL` schema test Supabase và `LIBRARY_LIVE_STORAGE=1` trên `photos-test`; ghi số liệu vào bảng trên.
2. **Ghép với Cương và Huy:** Cương đăng ký router + thêm Pillow + đưa 001/002 lên `dev`; Huy công bố `model.yaml`/entrypoint, xác nhận OOM và orientation; chạy `WORKER_LIVE_MODEL=1`. Sau đó chạy `start.ps1 -DryRun` rồi profile test đầy đủ.
3. **Android + dữ liệu:** Huy ráp `LibraryFeature` vào shell, chạy `testDebugUnitTest assembleDebug`; nhóm chọn nguồn ranh giới tỉnh và nạp bằng importer; chạy lại 5 ca TC-U006 trên hệ thống thật để thay NOT RUN.

## 5. Điểm agent review cần kiểm sáng mai

- **Phạm vi file:** chỉ các đường dẫn ở mục 6; `AGENT-HANDOFF.md`/`AGENT-FULL-SCOPE.md` giữ nguyên; `.env.example` chỉ thêm 3 biến trong nhóm Phúc. Không có `api/__init__.py`, `main.py`, `pyproject.toml` Backend hay file Gradle mới.
- **Quota/idempotency:** `service.py` – mọi lỗi sau khi đặt `UPLOADING` phải ra `FAILED` (trả giữ chỗ) hoặc `CLEANUP_PENDING` (giữ chỗ tới khi dọn xong); lỗi chỉ được ném sau khi giao dịch commit (đã sửa một lỗi rollback trong phiên này). Xem kỹ "token" `updated_at` dùng để chống ghi của luồng cũ và ngưỡng 10 phút coi luồng truyền là chết.
- **Hàng đợi:** `queue.py` – khóa `photos` rồi `image_jobs`, `clock_timestamp()` một lần cho `heartbeat_at`/`lease_until`, `SKIP LOCKED` khi claim, phục hồi lease cùng ngân sách lượt. So với T2 §3.3.24/§4.2.20.
- **Lệch T2 cần quyết định:** cột bổ sung `upload_items.content_sha256`; enum DB tiếng Anh; giữ chỗ theo cả lô (một mục vượt quota thì cả lô 507); `ON DELETE SET NULL (photo_id)` cần PostgreSQL ≥ 15; ngày chụp thiếu offset hiểu là UTC+7 theo T2 §4.2.
- **An toàn:** không log byte ảnh/OCR/tọa độ/vector/URL ký/DSN; `describe()`/preflight che bí mật; URL ký có `Cache-Control: no-store`; worker chỉ gọi model loopback.
- **Fake vs thật:** mọi kết quả "đạt" ở mục 2 dùng PostgreSQL cục bộ; Storage, xác thực (trừ lượt 6), Paddle, encoder, Android là giả hoặc chưa chạy. Không đánh dấu U006 hay worker tích hợp hoàn tất.
- **start.ps1:** chưa từng chạy; cần đọc kỹ `Start-Process -WindowStyle Hidden` kèm redirect trên Windows PowerShell 5.1 và mã hóa UTF-8 BOM của tệp.

## 6. File đã thêm/sửa (chưa commit)

- Sửa: `contracts/openapi/library.yaml`, `contracts/examples/library/libraryReserveUpload.error.json`, `contracts/examples/library/README.md`, `.env.example` (nhóm Phúc), `docs/ai-usage/AI-Usage-T03.md`.
- Thêm: `db/migrations/003_library.sql`; `db/seed/phuc_provinces/{README.md,import_provinces.py,test_import_provinces.py,conftest.py}`; `services/worker/{pyproject.toml,README.md,.gitignore}`, `services/worker/image_worker/*.py`, `services/worker/tests/**`; `services/backend/api/library/*`, `services/backend/tests/library/*`; `android/app/src/main/java/vn/group10/photos/feature/library/**`, `android/app/src/test/java/vn/group10/photos/feature/library/*`; `scripts/demo/start.ps1`; `docs/demo-runbook-phuc.md`; `reports/Template3/evidence/TC-U006-0{1..5}/README.md`.

## 7. Ví dụ để giải thích khi vấn đáp

- **Thành công:** ảnh `bien.jpg` 654 byte → `POST /uploads` giữ 654 byte → `PUT` lưu bản gốc + thumbnail, ghi `photos`, 3 `image_jobs` PENDING, `usedBytes` 654, `reservedBytes` 0. Worker nhận METADATA với token mới, đọc EXIF không có ngày chụp → `captured_at = null`, `metadata_status = SUCCEEDED` (không lấy ngày tải lên).
- **Lỗi:** worker A giữ job OCR nhưng chạy quá lease; hệ thống ghi `WORKER_LEASE_EXPIRED`, worker B nhận lại với token mới và hoàn tất. Khi A báo kết quả muộn, `complete(t1)` trả false vì token không còn khớp, nên chữ OCR của B được giữ (test `test_stale_lease_cannot_write_after_recovery_and_reclaim`). Dịch vụ mô hình trả `MODEL_OUT_OF_MEMORY` → job FAILED ngay, không thử lại; vận hành viên xử lý VRAM rồi chạy `image_worker requeue`.

## 8. Review trên máy demo ngày 04/12/2026

Xem [review-phuc-20261204.md](review-phuc-20261204.md). Có ba vấn đề ưu tiên cao ở upload tiếp quản, retry Android và phục hồi CLEANUP_PENDING; chưa sửa logic các phần này. Đã sửa cách đếm biến .env trong start.ps1 cho PowerShell 5.1. Kiểm cú pháp Python/PowerShell và 12 ví dụ hợp đồng đạt; pytest và các dịch vụ thật chưa xác minh lại tại máy demo. Quan sát dung lượng: D còn 115,5 GiB, C/Temp còn 8,4 GiB; không suy ra toàn máy thiếu đĩa.

## 9. Sửa ba vấn đề P1 của review (04/12/2026, ~08:10, AI agent)

Trạng thái: **đã sửa trong mã và có kiểm thử hồi quy đạt trên môi trường Linux của AI agent**; chưa chạy lại tại máy demo (lý do ở mục "Còn bị chặn"). Chưa commit.

| Vấn đề | Cách sửa | File |
|---|---|---|
| P1-1 Upload cũ ghi đè lượt tiếp quản | Mỗi lượt PUT có `attempt_id` mới; key Storage riêng `<owner>/<photo>/<attempt_id>/original.<ext>` và `.../thumb.jpg`. Commit chỉ thành công khi mục còn `UPLOADING` với đúng `attempt_id`; lượt thua chỉ dọn key của chính nó. Không xóa key đang được `photos` tham chiếu. DB lỗi quanh lúc commit: đọc lại, nếu đã `STORED` với đúng lượt thì trả thành công (mất phản hồi), chưa commit thì dọn và trả 503. | `db/migrations/003_library.sql` (`upload_items.attempt_id`, `storage_key` theo lượt), `services/backend/api/library/{service.py,repository.py}` |
| P1-2 Android retry bỏ sót mục PENDING | "Thử lại" luôn đối chiếu lô với server bằng cùng requestId rồi gửi mọi mục server còn `PENDING`/`FAILED`; giữ chỗ mất phản hồi vẫn giữ session và hiện các mục để thử lại; không gửi lại `STORED`, không tranh `UPLOADING` (server tự rào lượt chết thành `FAILED`). | `android/.../feature/library/{domain/UploadCoordinator.kt, model/UploadSession.kt, ui/LibraryScreens.kt, data/FakeLibraryRepository.kt}` |
| P1-3 CLEANUP_PENDING giữ quota vô hạn | Bảng `upload_cleanup_tasks` (một dòng mỗi lượt, `ARMED/PENDING/RUNNING/DONE`, lease 120 s, backoff 30/60/120/300/600 s). `CleanupReaper` nhận việc bằng `FOR UPDATE SKIP LOCKED` + lease, rào lượt chết trong DB trước khi xóa, trả giữ chỗ bằng UPDATE có điều kiện (đúng một lần). Chạy ở ba nơi: luồng nền qua lifespan của router (FastAPI gộp khi `include_router`, không cần sửa `api/main.py`), inline khi người dùng gửi lại mục, và mỗi tiến trình khởi động lại tiếp tục việc còn trong DB. | `services/backend/api/library/{cleanup.py,router.py,service.py}`, `003_library.sql` |

### Kiểm thử đã chạy thật (môi trường Linux của AI agent, PostgreSQL 16.15 + pgvector 0.6.0 + PostGIS 3.4.2 cục bộ; Storage là FAKE trong bộ nhớ)

| Lệnh | Kết quả |
|---|---|
| `services/backend`: `LIBRARY_TEST_DATABASE_URL=<PG test> python -m pytest tests/library -q` | 35 passed, 2 skipped (wiring nền Cương; Storage thật) |
| Như trên trong bản sao có `api/core` + 001/002 của Cương, `LIBRARY_TEST_USE_CORE_REQUESTS=1` | 36 passed, 1 skipped (Storage thật) |
| `services/worker`: `pytest tests -q` với DB + 001/002 thật của Cương | 87 passed, 2 skipped (live OCR/model) — xác nhận 003 mới không làm hỏng hàng đợi |
| Hồi quy P1-1/P1-3: `tests/library/test_p1_regressions.py` | 9 passed: hai luồng tiếp quản (A ghi sau khi B commit → byte/hash/thumbnail của B đúng, quota một lần, 3 job, key của A bị dọn); mất phản hồi commit (không dọn, quota một lần, replay cùng photoId); lỗi DB trước commit; tiến trình chết sau khi ghi Storage → reaper ở tiến trình mới rào + dọn, lượt cũ commit muộn bị từ chối; không xóa key đang dùng; Storage xóa lỗi → 503 giữ quota → hồi phục → service mới `run_once` trả quota đúng một lần, chạy lại 0 việc, mục retry được; hai reaper song song chỉ một lần xóa mỗi key; việc dọn lượt cũ không chạm lượt mới; luồng nền qua lifespan tự dọn. |
| Kiểm đột biến: cho mọi lượt dùng chung key như mã cũ | 2 ca P1-1 thất bại như mong đợi (test bắt được lỗi) |
| Android: kotlinc 2.0.21, `UploadCoordinatorTest` + `UploadRetryRegressionTest` (shim JUnit tạm ngoài repo) | 14/14 PASS. Cùng bộ hồi quy chạy trên mã cũ: 3 ca thất bại đúng như review mô tả (PUT mất mạng trước server, giữ chỗ mất phản hồi, giữ chỗ không tới server). |
| ruff (E, F, I, UP, B) cho `api/library`, `tests/library` | All checks passed |

### Còn bị chặn

- **Chạy trên máy demo:** shell Linux của ứng dụng trên máy này đã khởi động được (Python 3.10.12, 2 CPU, 3 GiB RAM, không sudo, không PostgreSQL). FastAPI 0.165 yêu cầu Python ≥ 3.11 (dự án yêu cầu ≥ 3.12) nên không cài được bộ phụ thuộc đã ghim. Tải Python 3.12/PostgreSQL+PostGIS bằng micromamba từ GitHub/conda-forge bị bộ kiểm quyền từ chối; AI agent không lách. Cần người dùng cho phép hoặc tự cài Python 3.12 và một PostgreSQL test có `vector` + `postgis` (ví dụ trên ổ D), rồi chạy hai lệnh pytest ở trên.
- Thư mục `D:\...\Code context\.ai-agent-env\` (ngoài repo) còn lại từ lần thử: một venv Python 3.10 rỗng, thư mục `logs`, symlink `b` và `x.sh` dùng để kiểm FUSE. AI agent không có quyền xóa; người dùng có thể xóa cả thư mục.
- Storage thật, nền Cương trong `create_app()` thật trên nhánh `dev`, Android build: vẫn như mục 1.
- Tệp mồ côi: lượt chết ghi tới Storage SAU khi việc dọn của nó đã chạy (ghi chậm hơn ~12 phút) có thể để lại tệp trong namespace riêng của lượt đó; không sai dữ liệu, không tính quota, chưa có tác vụ quét định kỳ.

### Điểm agent review cần kiểm lại

1. `service.py` `_claim_item`/`_commit_item`/`_resolve_commit_error`/`_fail_item`: lỗi chỉ ném sau khi giao dịch commit; `attempt_id` là token duy nhất; nhánh `lost` dọn đúng namespace của lượt thua.
2. `cleanup.py` `_claim`: thứ tự khóa users → upload_items → upload_cleanup_tasks, rào `UPLOADING` chết thành `CLEANUP_PENDING` trước khi xóa; `_finish` trả giữ chỗ chỉ khi `status='CLEANUP_PENDING' AND attempt_id = <task>`.
3. Lifespan router: kiểm thử dựa trên FastAPI 0.165 gộp lifespan khi `include_router`; xác nhận lại khi Cương ráp vào `create_app()`.
4. `UploadCoordinator.retryFailed()` / `UploadPlanner.itemsToSend()`: quyết định theo trạng thái server sau khi đối chiếu, không theo lỗi cục bộ.
5. 003 đổi lược đồ `upload_items` (thêm `attempt_id`, `storage_key` nullable) và thêm bảng `upload_cleanup_tasks`; chưa áp dụng ở DB nào ngoài schema test tạm, nên sửa trực tiếp 003 thay vì thêm migration mới.


## 10. Review và pytest tại Windows (04/12/2026 08:15:44 UTC+7)

Đã kiểm tra trực tiếp bản sửa P1. Phần key theo attempt, xử lý commit mất phản hồi, đối chiếu Android retry và queue dọn tệp đã hiện diện. Chưa xác nhận lại các ca SQL/cạnh tranh bằng DB thật trên Windows. Không sửa code nghiệp vụ trong lượt review này; thêm hai test vòng đời router.

| Kiểm tra thực chạy tại Windows | Kết quả | Giới hạn |
|---|---|---|
| Worker `tests` | **68 passed, 21 skipped** | DB/live OCR/model chưa cấu hình |
| Backend `tests/library` | **6 passed, 33 skipped** | Gồm 2 test vòng đời router mới; các ca cần DB/Storage thật chưa chạy |
| FastAPI parent + router lifespan | **PASS** | FastAPI thật; service/scheduler fake, không kiểm SQL |

Môi trường thực chạy: Python 3.11.9, FastAPI 0.136.3, Starlette 1.2.0, Pillow 12.2.0, httpx 0.28.1; pytest 9.2.0/psycopg 3.3.9 đặt riêng trong `Code context/agent-review-env/deps` ở ngoài repo trên ổ D. Không đổi Python hệ thống. Đây là kiểm tra chẩn đoán với thư viện đang có, **chưa thay cho môi trường Python >=3.12 và bộ phiên bản ghim của dự án**. Có warning deprecation và marker do thiếu pyproject Backend trên nhánh, không có test failed.

Lệnh đã chạy từ `Code context` (thư mục cha của `Đồ án SE` bên ngoài):

```powershell
python -X utf8 -c "import sys; from pathlib import Path; sys.path.insert(0,str(Path('agent-review-env/deps').resolve())); import pytest; raise SystemExit(pytest.main(['Đồ án SE/Đồ án SE/services/worker/tests','-q','-p','no:cacheprovider']))"
python -X utf8 -c "import sys; from pathlib import Path; sys.path.insert(0,str(Path('agent-review-env/deps').resolve())); import pytest; raise SystemExit(pytest.main(['Đồ án SE/Đồ án SE/services/backend/tests/library','-q','-p','no:cacheprovider']))"
```

Các mô tả "pytest chưa chạy được" ở mục trước là trạng thái lịch sử, nay đã có kết quả local ở bảng này. Mô tả Python 3.10/Linux ở mục 9 thuộc shell ứng dụng mà agent trước mở; Windows của máy demo có Python 3.11.9. Không yêu cầu người dùng cài lại chỉ dựa trên shell Linux đó.

Còn thiếu: PostgreSQL test có pgvector/PostGIS để chạy lại hồi quy P1 và worker DB; cấu hình bucket test, OCR thật, encoder fixture và Android shell để nghiệm thu module riêng trước 06/12. Các điểm này không yêu cầu toàn bộ hệ thống album/search/assistant hoàn thiện.

Nhật ký: giữ ID 013 của phiên sửa lỗi, bổ sung ID 015 cho prompt giải thích module độc lập bị thay mất; không bịa timestamp gốc. Kết quả review mã chi tiết xem mục Review lần hai trong `docs/review-phuc-20261204.md`.


## 11. Bộ ảnh và lệnh DB test đã chuẩn bị (04/12/2026)

### Ảnh mẫu

`demo/fixtures/images/` hiện có 20 ảnh hợp lệ và 2 tệp lỗi, gồm 18 thẻ kiểm thử tổng hợp + 2 ảnh natural từ Wikimedia Commons. `sources.json` ghi nguồn/tác giả/giấy phép cho 8 nguồn đã chọn; mới 2 nguồn tải thành công, 6 nguồn còn thiếu do HTTP 429 và script không tiếp tục gửi request sau rate limit. Không coi nguồn đã chọn là tệp đã tải. Không dùng bộ tổng hợp này thay bộ ảnh đa dạng để đo chất lượng retrieval của Huy.

`manifest.json` ghi byte/SHA-256 và expected độc lập; metadata tổng hợp được gán để kiểm phần mềm, không giả nơi/ngày chụp thật. Đã chạy `prepare_samples.py` rồi `verify_samples.py`: integrity + 18 bộ ngày/GPS/orientation tổng hợp PASS; cùng tên khác byte và cùng byte khác owner fixture PASS. OCR/API thật vẫn NOT_RUN. Hai ảnh natural đã được xem trực tiếp; không thấy mặt có thể nhận diện ở ảnh thác.

### Lệnh dựng DB và chạy test từ PowerShell của người dùng

Từ gốc repo:

```powershell
python services/backend/tests/library/local_checks.py start-and-test
```

Helper mới thuộc bộ test library của Phúc, không sửa bootstrap.ps1 của Cương. Nó dự kiến tạo container riêng `group10-phuc-test-db`, image ghim `supabase/postgres:17.6.1.136` theo compose chính thức của Supabase (đã đối chiếu 04/12/2026), cổng chỉ `127.0.0.1:55432`, DB `group10_test`. Password/data trong `demo/private/local-db/` đã được gitignore; không in password/DSN, không nhận DATABASE_URL cloud. Không xóa container/volume khác, giữ dữ liệu khi stop.

Sau khi DB sẵn sàng, helper kiểm extension vector/PostGIS rồi chạy worker và Backend với hai biến WORKER_TEST_DATABASE_URL/LIBRARY_TEST_DATABASE_URL trỏ DB local này. Từng bộ test tạo schema ngẫu nhiên của riêng nó, dùng prerequisite subset khi 001/002 chưa có và ghi rõ, sau đó tự dọn schema. Không coi subset là kiểm nền Cương thật.

**Chưa thực chạy khởi tạo DB:** sau khi người dùng mở Docker Desktop, phiên tự động nhận lỗi `permission denied ... dockerDesktopLinuxEngine`. Không đổi ACL, không mở Docker TCP và không lách quyền. Cần người dùng chạy lệnh trên trong terminal Windows của họ; script có thể tải image lần đầu. Đã kiểm cú pháp helper và ba regression bảo vệ (permission error không bị báo nhầm "không có container", từ chối label khác, từ chối port public). Chưa xác nhận thực tế image khởi tạo/DB migration trong lượt này.

Chạy lại Backend sau thêm regression helper: **9 passed, 33 skipped** trên Windows/Python 3.11.9 và môi trường review đã nêu; ba test mới dùng Docker mock nên không chứng minh DB thật.

Dừng riêng container test và giữ dữ liệu:

```powershell
python services/backend/tests/library/local_checks.py stop
```

### Bàn giao agent tiếp tục

Đã tạo `services/worker/AGENT-ACCEPTANCE-NEXT.md`: tiến hành DB/P1 → OCR thật với ảnh đã có → Storage test → encoder fixture/Android/bằng chứng. Đọc trạng thái hiện tại trước khi sửa, không ghi đè code hoặc log có sẵn, chỉ sửa file Phúc. Thiếu quyền/secret thì ghi blocker và tiếp tục phần độc lập; không giả bằng chứng đạt. Nhánh chưa commit/push.

### Sửa helper sau lần người dùng chạy đầu tiên

Docker trả `error: no such object: group10-phuc-test-db` khi container chưa tồn tại. Helper cũ nhận dạng phân biệt hoa/thường nên thoát trước bước tạo. Đã sửa bằng casefold và bổ sung 4 biến thể thông báo. Bộ test helper: 7 passed (Docker mock), không thay cho chạy Docker thật. Người dùng chạy lại cùng lệnh start-and-test; không cần tự tạo container hoặc xóa dữ liệu.

### Phục hồi lỗi init role supabase_admin

Log người dùng xác nhận container đã Exited(2) ở migrate.sh với role supabase_admin không tồn tại. Nguyên nhân helper ghi POSTGRES_USER=postgres, trái mặc định image Supabase (supabase_admin). Đã đổi tài khoản init/PGUSER/lệnh psql/DSN local sang supabase_admin và đồng bộ PGDATABASE. Đối chiếu nguồn Supabase Dockerfile-17 và migrations/db/migrate.sh trên GitHub; migrate.sh kết nối hard-coded -U supabase_admin.

Chỉ cho container đã dừng, đúng label/image/port và có cấu hình init cũ:

```powershell
python services/backend/tests/library/local_checks.py repair-init-and-test
```

Lệnh đổi tên container lỗi thành ...-init-failed-<timestamp>, giữ bind data cũ nguyên vẹn, sao cấu hình cũ ở demo/private, chọn thư mục data-repair mới rồi dựng DB/test. Không rm container, không xóa hoặc di chuyển thư mục data cũ. Các lần sau dùng start-and-test bình thường. Nếu container chạy hoặc không có cấu hình lỗi đã biết thì từ chối phục hồi tự động.

Bộ helper hiện 12 test đạt (Docker mock), trong đó kiểm giữ dữ liệu qua phục hồi, từ chối container đang chạy, chặn đường dẫn thoát thư mục và báo container thoát sớm. Test chạy với --basetemp trong agent-review-env vì đường dẫn Temp sandbox Windows quá dài gây FileNotFoundError ở tên backup; không thay kết quả đó thành lỗi của Docker. Chưa kiểm được thực tế Docker tại phiên agent do quyền API; cần kết quả terminal người dùng.

### Sửa quyền thư mục tạm pytest sau khi DB đã ready

Log terminal người dùng xác nhận DB group10_test sẵn sàng, vector 0.8.2 và PostGIS 3.3.7. Worker đạt 85 passed, 2 skipped, 2 errors tại setup tmp_path vì WinError 5 ở Temp/pytest-of-Nguyen Ngoc Phuc; log Backend chưa có tổng kết. Đây không phải lỗi khởi tạo DB nữa.

Helper đã chuyển --basetemp sang thư mục mới ngẫu nhiên cho từng suite/lần chạy trong Code context/agent-review-env/t, tránh thư mục Temp cũ và giữ đường dẫn Windows ngắn. Không thay ACL, không xóa thư mục Temp có sẵn. Kiểm hồi quy xác nhận mỗi suite/lần chạy dùng thư mục riêng, giữ tệp đã có và không kế thừa cờ ghép core ngoài ý muốn. Kiểm Backend không DSN tại phiên agent: 19 passed, 33 skipped.

Phiên agent sau đó kết nối trực tiếp PostgreSQL local thành công và khởi chạy hai bộ qua helper mới (không gọi Docker API). Worker đã chạy qua phần lớn ca nhưng chưa có tổng kết: bộ duyệt tự động từ chối lượt chạy do phát hiện kết nối telemetry tới dc.services.visualstudio.com, chưa xác minh payload. Không chạy lại hoặc lách chặn; chưa xác định thành phần phát sinh kết nối. Tìm tĩnh trong worker/tests library và dependencies review không thấy endpoint hay thư viện telemetry liên quan. Không coi lượt này là test DB đạt; cần giải quyết chặn trước khi chạy tiếp.

## 12. Kiểm thử DB thật trên máy Windows (04/12/2026 15:05:18 UTC+7)

Người dùng cho phép tiếp tục sau chặn kết nối chẩn đoán. Phiên AI agent kết nối trực tiếp DB local group10_test qua 127.0.0.1:55432 (không gọi Docker API bị chặn) và chạy local_checks.tests với --basetemp mới. Không in thông tin xác thực.

| Bộ test | Kết quả thực chạy | Giới hạn |
|---|---|---|
| Worker toàn bộ tests | **87 passed, 2 skipped**, 45,06 s | Bỏ qua OCR thật và model thật |
| Backend tests/library | **50 passed, 2 skipped**, 73,66 s | Bỏ qua core wiring và Storage thật |

PostgreSQL 17.6, vector 0.8.2, PostGIS 3.3.7; Python 3.11.9 và môi trường review ở mục 10. Migration 003 thật, prerequisite 001/002 dùng fixture subset vì chưa có trên nhánh. Storage, danh tính và adapter OCR/model trong các ca tích hợp là bản giả. Bao gồm ca hồi quy P1 ở test_p1_regressions.py và lease ở test_queue_pg.py. Không coi kết quả này là Android/Supabase/OCR/model E2E, cũng chưa phải môi trường Python và toàn bộ phiên bản ghim của dự án.

Lỗi quyền Temp đã được giải quyết bằng --basetemp riêng; không cần dọn hoặc đổi ACL Temp Windows. Còn warning deprecation/marker, không có lỗi test.

### Máy demo và môi trường OCR đang chuẩn bị

Đọc trực tiếp nvidia-smi: NVIDIA GeForce RTX 2050, driver 581.86, 4096 MiB VRAM, bộ nhớ dùng tại thời điểm kiểm tra 0 MiB. Đây chỉ là nhận diện phần cứng/driver, chưa phải số đo suy luận model. Java có trên PATH (JDK 17); ngrok/adb chưa tìm thấy trên PATH, chưa kết luận chưa cài ở nơi khác. Không cài/đổi driver, không chiếm GPU cho OCR (OCR dùng CPU).

Đã chuẩn bị Python 3.13.17 riêng từ gói NuGet Python (nguồn và SHA-256 lưu trong agent-review-env/python-runtime-source.json ngoài repo), tạo môi trường agent-review-env/worker313. Không đổi PATH, registry hoặc Python 3.11 hệ thống. Đang cài đúng extra [ocr,test] của worker; chưa coi là OCR đã chạy.

## 13. Môi trường ghim và kiểm tra tiếp ngày 04/12

Đã cài thành công Python 3.13.17 riêng, môi trường worker313 với extra [ocr,test]: Pillow 13.0.0, httpx 0.29.0, PaddleOCR 3.8.0, PaddlePaddle 3.3.1, PaddleX 3.8.0. Thư mục môi trường/cache nằm ngoài repo trong Code context/agent-review-env. Cài editable ban đầu lỗi WinError 206 do Temp sandbox dài; đã dùng thư mục tạm ngắn Code context/pt-_8xw6dh7 và cache pip riêng. Không đổi PATH, registry, driver hay Python hệ thống.

Kiểm worker trên môi trường mới không có DSN/live flags: **68 passed, 21 skipped** (7,76 giây). Chạy helper mới services/worker/tests/windows_ocr_check.py --metadata-only: **18/18 nhãn EXIF/GPS/orientation kiểm soát PASS**; bằng chứng mới windows-ocr-20261204T083347356708Z.json tại TC-U006-05. Đây không phải kết quả nhận dạng chữ.

### OCR thật: đã thử, còn bị chặn khởi tạo

Lượt pytest live đầu thất bại vì PaddleX kiểm host với timeout một giây. Kiểm HEAD riêng với timeout tám giây tới HuggingFace và BOS đều HTTP 200, không tắt xác minh TLS. Lượt tiếp theo dùng tùy chọn chính thức bỏ riêng probe host, vẫn kiểm TLS khi tải; đã tải và giải nén PP-OCRv6_medium_det vào cache ổ D qua nguồn BOS chính thức. HuggingFace thiếu socksio cho proxy của môi trường, ModelScope không có quyền ghi cache mặc định.

Sau khi tải detector, khởi tạo Paddle thất bại PermissionError: paddle.dataset.common tự tạo C:/Users/Nguyen Ngoc Phuc/.cache/paddle/dataset ở bước import; sandbox không có quyền ghi. Đã đọc traceback và mã thư viện để xác nhận, không đổi ACL hoặc sửa thư viện vendor. Chưa nạp xong recognizer, chưa có actual OCR. Hai lượt pytest live đều FAILED ở khởi tạo; không đổi thành Passed/Skipped.

Helper windows_ocr_check.py không đọc DB, Storage hay thông tin tài khoản; tự chọn worker env, chạy 18 ca metadata và ba ảnh chữ Anh/chữ Việt/trắng, ghi JSON bằng chứng mới mỗi lượt và chỉ báo OCR PASS khi cả ba so expected đạt. Chạy từ gốc repo trong terminal Windows của người dùng (cần quyền ghi cache Paddle của chính người dùng):

    python services/worker/tests/windows_ocr_check.py

Chỉ kiểm metadata, không tải/nạp model:

    python services/worker/tests/windows_ocr_check.py --metadata-only

### Git và bản kiểm tra ghép nền Cương

Working tree gốc và nhánh feature/phuc-library-contract giữ nguyên; không commit/push/switch/merge. Git fetch trong phiên agent không dùng được Git Credential Manager; thử chỉ đọc không có credential và thử native credential manager không lấy được đăng nhập, không hiển thị/lưu token. Kết nối GitHub đã xác thực nhưng API chưa truy cập được repo được chỉ định. Cần người dùng chạy đủ git -C <repo> fetch origin hoặc cấp kết nối quyền repo phù hợp. Không coi remote refs trong cache là bản push mới nhất.

Đã tạo bản kiểm tra ngoài repo gốc trong agent-review-env/integration-d5996c8: nền Cương d5996c8 từ cache + file thuộc Phúc, migration 001–003 và harness nguyên bản. Môi trường backend313 cài direct dependencies theo pyproject Cương, thêm Pillow 13.0.0; idna thực cài 3.21 (lock Cương 3.20), chưa nói khớp toàn bộ lock. Lượt test ghép dùng request core và DB local bị bộ duyệt tự động từ chối vì tiến trình chứa mật khẩu DB test đồng thời phát sinh telemetry chưa xác minh. Chưa nhận tổng kết, **không khẳng định test ghép đạt**. Không chạy lại/lách chặn. Quyền chẩn đoán trước đó không được coi là quyền tiết lộ thông tin đăng nhập; đã nêu lựa chọn giữ phần này bị chặn để tiếp tục việc khác.

Người dùng xác nhận chưa được Cương bàn giao cấu hình Storage. Bucket test theo README nền Cương là photos-test; vẫn cần đúng URL/khóa máy chủ local qua kênh riêng. Storage thật, Android và model service vẫn chưa nghiệm thu.

## 14. Đối chiếu các nhánh đã push và sửa điểm ghép (04/12)

Đã có refs local origin/feature/auth-session d5996c8, origin/feature/assistant-albums 320c3a4, origin/feature/template3-search e625945. Dùng git show/archive để đọc và dựng bản kiểm tra riêng; không merge/switch/stash/commit/push hoặc ghi đè file đồng đội trong working tree gốc. Kết nối GitHub đã xác thực nhưng API chưa có quyền truy cập repo được chỉ định; không coi cache là bằng chứng mọi remote head mới nhất.

### Những thay đổi ở phần Phúc

- Migration 003: thêm library_search_photos theo port SQL Huy yêu cầu, 15 cột, một dòng mỗi ảnh; view security_invoker, chỉ đọc (OFFSET 0), không chứa key Storage, thu hồi quyền client/Public; service_role chỉ SELECT nếu có. pglast 8.9 kiểm cú pháp toàn bộ 23 câu SQL và một khối PL/pgSQL đạt. Hai ca test_search_projection.py đã viết nhưng chưa thực chạy DB theo lựa chọn người dùng. Không áp dụng migration này trong phiên. Kết quả 87/50 trước đó là trên bản 003 SHA-256 bb4651b5364aae44efc279496f53eb347a3d5d2fbc051c3f8237c0b25479125b, không dùng chúng để khẳng định view mới đã qua DB.
- Worker và start.ps1: Huy công bố server:app và POST /tokenize, không có /health/ready cho model. Probe mới dùng văn bản kiểm tra a, đối chiếu tokenCount nguyên/model/revision. Health của Backend vẫn dùng /health/ready. Worker dùng tên model logic PE-Core-L14-336 theo hợp đồng ngay cả khi MODEL_CHECKPOINT là đường dẫn tệp; cấu hình tệp không còn làm expected model và model_name ghi DB thành đường dẫn. Không thêm biến vào nhóm Huy trong .env.example.
- Regression bỏ qua đúng ca DB preflight khi thiếu DSN, thay cho return im lặng. Worker môi trường Python 3.13.17 sau sửa: **74 passed, 22 skipped**, 6,56 giây; DB/live OCR/model không chạy lại.
- test_model_handoff.py: chạy với server.py/encoder.py nguyên bản của Huy và client/preflight hiện tại của Phúc, encoder FAKE được tiêm rõ ràng, HTTP qua TestClient/MockTransport. **2 passed**, 0,15 giây: tokenize readiness đúng model/revision và checkpoint filepath, vector 1024 đúng protocol, OOM không retry. Không đọc mật khẩu hay kết nối DB/GPU/Storage.
- start.ps1 đã qua parser **Windows PowerShell 5.1.26100.9818** sau sửa; không thực thi script hoặc vượt ExecutionPolicy.

### Android đang kiểm tra

Nhánh Huy đã có Gradle shell. Đã dựng snapshot Android e625945 + feature/library của Phúc ở ngoài working tree gốc. Cài SDK tools 24.0/19.0 từ metadata dl.google.com, xác minh checksum/size; dùng 19.0 Java CLI để cài platforms android-35, build-tools 36.0.0, platform-tools vào cache ổ D. Gradle 9.6.0 đã tải qua wrapper có SHA-256 ghim và chạy được trên JDK 17.0.20.1.

Đường dẫn tiếng Việt làm Java launcher truyền sai đường dẫn javaagent; đã dựng bản kiểm tra tạm có đường dẫn ASCII, giữ instrumentation Gradle, dùng proxy quản lý sẵn có và Kotlin compiler in-process. Bản SDK tạm dùng file nền tảng cần để build, build-tools/platform-tools/licenses; nguồn/caches gốc trên ổ D. Gradle đã khởi động và đang phân giải phụ thuộc/biên dịch. Chưa báo APK/Android Passed; kết quả cuối sẽ bổ sung sau. Log đầy đủ ở agent-review-env/android-build-*.log.

### Quyết định của người dùng

Tiếp tục đọc/ghép code, giữ lượt test ghép DB bị bộ duyệt chặn; không chạy lại DB có mật khẩu trong môi trường hiện tại. Storage thật còn chờ cấu hình từ Cương qua kênh riêng. Các ca nghiệm thu hệ thống thật vẫn giữ NOT RUN đến khi chạy đủ.

## 15. Chốt trạng thái và bàn giao hoàn tất trước khi push

Kiểm tra sau gián đoạn: không còn tiến trình Java/Python build hoạt động. Báo cáo android-build-last.json ghi compileDebugKotlin exit 0 và testDebugUnitTest exit 1; lượt retry android-ascii-092842.log kết thúc giữa bước build, chưa có tổng kết hoặc APK được xác nhận. Thay cho trạng thái đang chạy ở mục 14, giữ Android unit test/APK chưa hoàn tất.

Đã chuẩn bị services/worker/AGENT-FINISH-AND-PR.md để AI agent tiếp tục OCR, Android và hoàn thiện hồ sơ thay đổi. Helper OCR đã thêm profile cache riêng cho tiến trình chẩn đoán con nhưng chưa xác minh OCR thành công. Người dùng vẫn giữ chặn test ghép DB; Storage thật chờ Cương. Không commit/push/merge hoặc đổi nhánh.

## 16. Bàn giao hoàn tất trước khi push (04/12/2026 22:02–, AI agent)

Phiên này làm theo `services/worker/AGENT-FINISH-AND-PR.md`. Không commit/push/merge, không đổi nhánh, không chạy test DB (giữ quyết định của người dùng), không dùng cấu hình Storage nào.

### Kết quả thực chạy (không DB, Storage/model/xác thực giả)

Môi trường: Linux của AI agent, Python 3.13.18; mã lấy từ working tree hiện tại lúc 22:09. Nền Cương `d5996c8` và Huy `e625945` lấy bằng `git archive` từ refs local, dựng ở thư mục kiểm riêng, không ghi vào working tree.

| Bộ kiểm | Kết quả | Ghi chú |
|---|---|---|
| Worker `pytest services/worker/tests` | **74 passed, 22 skipped** | Skip: 19 ca PostgreSQL, OCR live, model live, preflight DB. |
| Backend `pytest services/backend/tests` (nền Cương + thư viện Phúc + model server Huy) | **37 passed, 85 skipped** | Skip đều do thiếu `TEST_DATABASE_URL`/`LIBRARY_TEST_DATABASE_URL`, và Storage live. Gồm `test_model_handoff` 2 passed (encoder giả), `test_cleanup_lifecycle` 2, `test_units` 4, `test_local_checks` 13. |
| Contract test của Cương `pytest tests/contract` kèm `library.yaml` | **37 passed, 5 skipped** | Skip là ca integration DB. |
| Seed tỉnh `pytest db/seed/phuc_provinces` | **9 passed, 1 skipped** | Hình học tổng hợp, chưa có dữ liệu tỉnh thật. |
| Kotlin thuần (kotlinc 2.0.21, shim JUnit ngoài repo) | **14/14 PASS** | `UploadCoordinatorTest` 8, `UploadRetryRegressionTest` 6. Không phải Gradle/Android; `ApiLibraryRepositoryTest`, ViewModel, Compose không chạy ở đây. |
| ruff (cấu hình Backend của Cương, `api` + `tests`) | **đạt** sau sửa | Worker theo cấu hình worker: đạt. |

### Sửa trong phạm vi Phúc

- `services/backend/tests/library/{local_checks.py,test_local_checks.py,test_core_wiring.py}`: sửa 4 lỗi ruff (thứ tự import, `datetime.UTC`); không đổi hành vi, chạy lại bộ trên vẫn đạt.
- `services/worker/README.md`: mục giao thức model theo `contracts/model.yaml` của Huy — `model` là tên logic `PE-Core-L14-336`, probe POST `/tokenize`, OOM 503, 413/415/422 thành `MODEL_REJECTED_INPUT`.
- Runbook (mục 1, 3 trên) và README `feature/library`: bỏ ghi chú cũ "chưa có Gradle/entrypoint model", thay bằng trạng thái hiện tại.

### Blocker còn lại (ghi đúng, không giả kết quả)

- **OCR thật: NOT RUN.** Helper `windows_ocr_check.py` cần Python Windows `agent-review-env/worker313`; shell của AI agent là Linux, không chạy được tệp `.exe`. Cache `agent-review-env/pdx` mới có `PP-OCRv6_medium_det`, **thiếu mô hình nhận dạng** (`*_rec`). Shell Linux chỉ ra được PyPI; máy chủ mô hình Paddle (BOS/Hugging Face/ModelScope) không truy cập được. Hai JSON `windows-ocr-*.json` trong `TC-U006-05` đều ghi `ocr: NOT_RUN`, metadata PASS. Người dùng chạy trên Windows: `python services/worker/tests/windows_ocr_check.py` (helper tự chọn worker313, tải rec qua BOS lần đầu). OCR chỉ PASS khi cả ba ảnh có actual khớp expected.
- **Android unit test/APK: chưa có kết quả.** Log `android-build-091217.log` cho thấy lỗi dừng ở `:app:compileDebugJavaWithJavac` → `JdkImageTransform` (javac JDK 17 nhận đường dẫn cache có dấu tiếng Việt), chưa tới bước biên dịch test. Shell Linux có JDK 11, không tới được Maven/Google nên không build lại được. Ngoài ra Gradle của Huy chưa khai báo `kotlinx-coroutines-test`, `mockwebserver`, `org.json` cho `src/test`; AI agent đã thêm 3 dòng này **chỉ vào bản sao kiểm tra** `agent-review-env/android-e625945/android/app/build.gradle.kts` (có chú thích), repo thật cần Huy quyết định. Feature/library trong bản sao trùng 100% với working tree.
- **DB:** test có PostgreSQL vẫn NOT RUN theo lựa chọn người dùng; `test_search_projection.py` (view `library_search_photos`) chưa chạy DB. Số 87/50 lịch sử là trên bản migration 003 cũ.
- **Storage thật:** chưa có URL/key bucket test từ Cương; `test_storage_live.py` skip. Không dùng dự án Supabase khác.
- **Model/GPU, dữ liệu tỉnh, ngrok/email, chạy `start.ps1`:** không đổi so với mục 13–15.

### Lệnh thử Android trên Windows (PowerShell, chưa xác minh toàn bộ)

```powershell
if ((Get-PSDrive -Name G -ErrorAction SilentlyContinue) -or
    (subst | Select-String '^G:\\')) {
    throw 'Ổ G: đang được dùng; dừng để giữ nguyên ánh xạ có sẵn.'
}
$previousLocation = Get-Location
$previousJavaHome = $env:JAVA_HOME
$previousGradleHome = $env:GRADLE_USER_HOME
$mappedByThisRun = $false
try {
    subst G: 'D:\Học Kì I năm 3\Nhập môn công nghệ phần mềm\Code context\agent-review-env'
    if ($LASTEXITCODE -ne 0) { throw 'Không tạo được ổ G:.' }
    $mappedByThisRun = $true
    $env:JAVA_HOME = 'C:\Program Files\Eclipse Adoptium\jdk-17.0.20.101-hotspot'
    $env:GRADLE_USER_HOME = 'G:\gradle-cache'
    Set-Location G:\android-e625945\android
    (Get-Content local.properties) -replace '^sdk\.dir=.*', 'sdk.dir=G\:\\android-sdk' |
        Set-Content local.properties -Encoding ascii
    .\gradlew.bat --no-daemon :app:testDebugUnitTest :app:assembleDebug
    if ($LASTEXITCODE -ne 0) { throw 'Gradle chưa đạt; xem log, không báo APK PASS.' }
    # Báo cáo và APK ở app\build; không commit APK.
} finally {
    Set-Location $previousLocation
    $env:JAVA_HOME = $previousJavaHome
    $env:GRADLE_USER_HOME = $previousGradleHome
    if ($mappedByThisRun) { subst G: /D }
}
```

Kết quả này chỉ chứng minh shell Huy + thư viện Phúc biên dịch/test JVM được; APK shell chưa ráp navigation/auth/ảnh nên chưa là nghiệm thu chọn–tải–mở ảnh.

Lưu ý sau review hướng dẫn: subst tạo ánh xạ ổ đĩa tồn tại đến khi gỡ, không tự giới hạn theo vòng đời PowerShell. Khối trên kiểm ổ G: trước và chỉ gỡ ánh xạ chính nó đã tạo trong finally, đồng thời phục hồi thư mục/biến môi trường. Chưa thực chạy để chứng minh cách ánh xạ này giải quyết được JdkImageTransform; bản sao còn có dependency test bổ sung riêng, không coi đó là build nguyên bản nhánh Huy.


## 17. Hoàn tất OCR độc lập và chuẩn bị dữ liệu tỉnh (04/12/2026)

Phiên AI agent chạy trực tiếp trên Windows, không DB/Storage/model service và không dùng thông tin tài khoản. Các trạng thái OCR/seed chưa có ở mục trước là lịch sử; kết quả mới dưới đây chỉ thay cho phần kiểm độc lập tương ứng.

### OCR thật

- Python 3.13.17, PaddleOCR 3.8.0/PaddlePaddle 3.3.1/PaddleX 3.8.0/Pillow 13.0.0; model PP-OCRv6_medium_det và rec chính thức, CPU.
- Lỗi nạp JSON với đường dẫn cache tiếng Việt đã hết khi dùng cache ASCII. Sau khi tải xong recognizer, gặp lỗi oneDNN/PIR ConvertPirAttribute2RuntimeAttribute; adapter tắt riêng enable_mkldnn theo tùy chọn chính thức. Không sửa vendor, không đổi trọng số hoặc driver. Tham khảo upstream: https://github.com/PaddlePaddle/PaddleOCR/issues/18162 và tài liệu tham số PaddleOCR.
- Lệnh thực chạy: `python services/worker/tests/windows_ocr_check.py`. Metadata **18/18 PASS**, OCR **3/3 PASS theo chuỗi chuẩn hóa không dấu**. Bằng chứng: `reports/Template3/evidence/TC-U006-05/windows-ocr-20261204T154557856750Z.json`. Khởi tạo 7,762 s; ảnh Anh 7,208 s, Việt 6,600 s, trắng 6,119 s.
- Actual tiếng Anh: HELLO PHOTO LIBRARY; tiếng Việt: BIÉN NHA TRANG (expected BIỂN NHA TRANG; cùng chuẩn hóa bien nha trang); ảnh trắng rỗng. Đây là kiểm khả năng pipeline/chuẩn hóa, không phải benchmark chất lượng OCR hoặc kiểm E2E Storage/DB.
- Helper có timeout 180 giây, cache/profile riêng cho tiến trình chẩn đoán, hiện traceback lỗi thật và không đọc .env. Model tải về giữ ngoài repo; file tạm chỉ do lượt chạy tạo được dọn sau khi kết thúc.

### Dữ liệu tỉnh thật, chưa ghi DB

Đã lấy metadata/resource từ HDX chính thức: https://data.humdata.org/dataset/cod-ab-vnm, COD-AB v02, GSO/OCHA, 34 feature ADM1, license_id cc-by-igo (CC BY-IGO 3.0). Nguồn/attribution/URL giấy phép/resource ID/SHA-256 ở `db/seed/phuc_provinces/hdx-vnm-adm1-v02.source.json`. Công cụ prepare_hdx.py kiểm checksum ZIP/lớp ADM1, giữ nguyên hình học/tên nguồn; mã VN48 -> chuỗi 48, VN01 -> 01 để khớp Search, không suy mã theo tên. Danh mục ở provinces.catalog.json.

Đã chuẩn bị GeoJSON 42.094.239 byte tại demo/private/provinces (gitignore) và manifest; importer mặc định xác nhận **34 tỉnh/thành đạt kiểm cấu trúc/tọa độ/mã**, không --apply, không DSN. Chưa kiểm ST_IsValid trên PostGIS hoặc ghi bảng provinces. Tái lập bằng `python db/seed/phuc_provinces/prepare_hdx.py`, rồi dry-run theo README.

Kiểm worker + seed không DB sau thay đổi: **86 passed, 23 skipped**, 6,73 s. Skip là DB/live OCR/model trong pytest thông thường; OCR thật chạy riêng bằng helper như trên. Android/APK, upload Storage thật, view SQL mới trên DB, model/GPU và start.ps1 vẫn chưa nghiệm thu.

Kiểm lại helper sau bổ sung dọn thư mục cache tạm: exit 0, metadata PASS/OCR PASS; bằng chứng `windows-ocr-20261204T155059432319Z.json`. Lint cho các file Python vừa sửa/thêm và kiểm cú pháp đạt. Không có file mới lớn hơn 5 MiB trong danh sách Git chưa theo dõi; GeoJSON đầy đủ ở demo/private vẫn bị gitignore.

## 18. Review toàn bộ phần Phúc trước commit/push (04/12/2026 23:00–, AI agent)

Người dùng cấp quyền commit/push nhánh `feature/phuc-library-contract` sau review; không merge `dev`, không force-push. Review đọc mã của hợp đồng/ví dụ, migration 003 + view Search, seed tỉnh, Backend thư viện, worker, Android `feature/library`, `start.ps1`, cấu hình mẫu và bằng chứng. Kiểm thử chạy trên Linux của AI agent, **không DB** (giữ quyết định chặn lượt DB ghép), Storage/model/xác thực giả. Bằng chứng Windows ở mục 17 giữ nguyên: đã đọc `windows-ocr-20261204T155059432319Z.json` (metadata 18/18 `passed`, OCR 3/3 `passed`, tiếng Việt actual `BIÉN NHA TRANG`) — lượt review này không chạy lại được OCR Windows.

### Lỗi đã sửa

| Mức | Vị trí | Lỗi | Sửa và kiểm |
|---|---|---|---|
| Cao (khả năng chạy) | Android `domain/UploadCoordinator.kt` | Tệp không phải .jpg/.jpeg/.png (HEIC/WebP rất phổ biến từ Photo Picker) vẫn được đưa vào `POST /uploads`; Backend từ chối **cả lô** 422 nên không ảnh nào lưu được, nút "Thử lại" lặp lại đúng lỗi đó. Lô >100 mục cũng bị 422 cả lô. | Loại mục không hỗ trợ trước khi giữ chỗ, hiện lỗi `UNSUPPORTED_MEDIA_TYPE` tại máy, các mục JPEG/PNG vẫn tải; lô >100 báo lỗi trước khi gọi server. `FakeLibraryRepository` nay mô phỏng đúng 422 của `validate_items`. 3 test mới trong `UnsupportedSelectionRegressionTest.kt`: chạy trên mã cũ **3 FAIL**, mã mới đạt. |
| Trung bình | Android `data/ApiLibraryRepository.kt` | Giá trị enum lạ từ server (`valueOf`) ném `IllegalArgumentException` ra ngoài `call`, làm sập coroutine ViewModel. | Bắt và trả `BAD_RESPONSE`. Thêm ca MockWebServer trong `ApiLibraryRepositoryTest.kt` — **chưa chạy** (cần Gradle + dependency test của Huy). |
| Thấp (dữ liệu) | Worker `image_worker/ocr.py` | Ký tự NUL trong chữ OCR làm PostgreSQL TEXT từ chối, job lặp lỗi tới FAILED. | Bỏ NUL trong `build_result`; thêm test. |
| Vệ sinh | `services/worker/tests/test_ocr.py`, `db/seed/phuc_provinces/test_prepare_hdx.py`, docstring `import_provinces.py` | Thứ tự import theo cấu hình ruff của worker; docstring còn ghi "chưa có dữ liệu thật". | Sửa, không đổi hành vi. |

### Đã review, không thấy lỗi cần sửa trong lượt này

- Backend: mọi truy vấn lọc `owner_id`; giữ chỗ khóa `users` trước khi kiểm quota; replay cùng `requestId` trả lô cũ, khác đầu vào 409; key Storage theo `attempt_id` (lượt cũ không ghi đè lượt mới); commit chỉ khi đúng `attempt_id` đang `UPLOADING`; cleanup bền vững có lease, trả giữ chỗ bằng UPDATE có điều kiện (một lần); lifespan router chạy/dừng scheduler. Đối chiếu `update_request`/`resume_request` của Cương `d5996c8`: chuyển trạng thái RUNNING/PARTIAL/FAILED và retry hợp lệ.
- Worker: claim `SKIP LOCKED`, token mới mỗi lần nhận, heartbeat/complete/fail kiểm token + lease + ảnh ACTIVE bằng giờ DB, lịch 5/15 s, tối đa 3 lần (khớp CHECK), embedding kiểm model/revision; probe model POST `/tokenize`.
- Migration 003: ràng buộc trạng thái/quota/attempt, RLS bật, view `library_search_photos` không lộ key Storage, thu hồi quyền client.

### Ghi nhận còn lại (không sửa trong lượt này)

- `SupabaseStorageGateway.put` đọc cả tệp (≤ 20 MiB) vào RAM khi gửi Storage; cân nhắc stream sau khi có Storage thật để đo.
- ViewModel thư viện chưa gắn phạm vi theo phiên đăng nhập; Huy cần tạo `LibraryFeature`/ViewModel theo phiên để tránh hiện dữ liệu tài khoản trước sau khi đổi tài khoản (README feature đã nêu).
- `.env.example` là file dùng chung do Cương ráp; thay đổi chỉ thêm 3 biến trong nhóm Phúc, cần Cương duyệt trong PR.

### Kiểm thử thực chạy lượt này (Linux, Python 3.13.18, không DB)

| Bộ | Kết quả |
|---|---|
| Worker | 75 passed, 22 skipped |
| Seed tỉnh | 12 passed, 1 skipped (worker + seed: **87 passed, 23 skipped**) |
| Backend ghép nền Cương `d5996c8` + model server Huy `e625945` | 37 passed, 85 skipped (DB/Storage live) |
| Contract test của Cương kèm `library.yaml` | 37 passed, 5 skipped |
| Kotlin thuần (kotlinc 2.0.21 + shim JUnit ngoài repo) | 17/17: `UploadCoordinatorTest` 8, `UploadRetryRegressionTest` 6, `UnsupportedSelectionRegressionTest` 3 |
| ruff worker/seed/Backend `api`+`tests` | đạt |

### Chưa nghiệm thu

Test DB của migration/view hiện tại, Storage thật (chờ cấu hình Cương), Android Gradle unit test/APK (cần dependency test của Huy và chạy theo mục 16), model/GPU thật, ghi `provinces` vào DB và `ST_IsValid` trên PostGIS, chạy `start.ps1`, 5 ca TC-U006 trên hệ thống thật.
