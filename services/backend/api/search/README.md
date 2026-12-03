# Tìm kiếm U016

Router của Huy nhận owner UUID từ phiên. Cương đăng ký `app.include_router(create_router(service, authenticated_owner), prefix="/v1")` và ánh xạ Failure, lỗi validation về bộ ba code/message/retryable cùng header Retry-After cho 429. Hàm install_handlers chỉ cần ở app chạy riêng khi chưa có handler chung.

- **Cương** truyền connect (context manager psycopg, cursor trả tuple, timestamp có múi giờ, session UTC) và requests.run(owner, requestId, canonicalPayload, execute). Guard của core kiểm cùng mã/đầu vào trước khi tính lượt, gọi execute(db) một lần và lưu kết quả trong cùng giao dịch. Lưu cả lỗi đã kết thúc của lượt đã nhận để phát lại đúng lỗi; 429 xảy ra trước khi nhận lượt. Dùng cùng guard với chat. Migration 007 bổ sung FK owner_id → users.user_id và photo_id → photos.photo_id ON DELETE SET NULL.
- **Phúc** cung cấp giao diện đọc SQL library_search_photos, mỗi dòng một ảnh. Cần photo_id, owner_id, lifecycle, metadata_status, ocr_status, embedding_status, uploaded_at/captured_at (timestamptz), province_code, latitude, longitude, ocr_normalized (chữ thường, bỏ dấu tiếng Việt và đổi đ thành d), embedding vector(1024), model_name, model_version. Projection nằm trong kết nối nội bộ, chỉ cấp quyền đọc. Bộ lọc owner áp dụng cả lúc xếp hạng và mở lại. Tên projection là điểm ghép đề xuất cần Phúc xác nhận.
- **Quân** cung cấp translateDescription qua callable đồng bộ translate(text) chỉ dịch mô tả. Khi gateway lỗi, adapter phát Failure với mã và retryable của gateway. Tạo một AccountBudget chung cho lượt trực tiếp và lượt hội thoại. Turn ngoài của chat giữ budget.turn(owner), gọi for_agent(db, owner, criteria, allow_partial) và tự lưu photoIds vào hội thoại. Backend sử dụng một worker theo thiết kế. ModelServiceClient nhận httpx.Client(base_url=MODEL_SERVICE_URL, timeout=...) và MODEL_REVISION.
- **Android** gửi requestId mới cho việc đổi điều kiện hoặc đồng ý tìm thiếu, giữ mã cũ khi mất phản hồi. Trạng thái EMPTY hiển thị kết quả rỗng, PARTIAL hiển thị phần thiếu. Mở tiếp qua nextOffset. Ảnh lịch sử có available=false vẫn giữ vị trí.

## Chạy riêng từ thư mục gốc

Dùng Python 3.11. Tạo venv, cài `fastapi uvicorn httpx pytest psycopg[binary] pyyaml openapi-spec-validator jsonschema pillow numpy`. Dùng PostgreSQL có extension vector trong database **group10_test** trên loopback. Ví dụ tạo máy chủ thử:

~~~powershell
docker run --rm -d --name t3-search-test -e POSTGRES_PASSWORD=test_only -e POSTGRES_DB=group10_test -p 127.0.0.1:55432:5432 pgvector/pgvector:pg16
$env:TEST_DATABASE_URL='postgresql://postgres:test_only@127.0.0.1:55432/group10_test'
python -m pytest services/backend/tests/search services/model/tests tests/e2e -q
python -m services.backend.tests.search.sandbox --port 8016
~~~

Mỗi lần chạy tạo schema riêng và dọn schema khi kết thúc. API fixture trên 127.0.0.1:8016/v1 nhận Bearer fixture-a hoặc fixture-b, dùng DB/pgvector thật, identity, guard, dữ liệu thư viện và bản dịch thử. Ví dụ tại contracts/openapi/search.yaml. Ảnh nguồn, API auth và LLM thật sẽ nối ở app chính của Cương. Không dùng app sandbox làm backend demo chung.
