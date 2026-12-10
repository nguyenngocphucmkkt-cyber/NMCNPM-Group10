# TC-U016-01 — Tìm bằng mô tả tiếng Việt

| Field | Specification |
|---|---|
| Test case | TC-U016-01 |
| Related Use case | U016 |
| Context | A có ảnh biển Nha Trang và ảnh thác Datanla đã phân tích xong. |
| Input Data | Mô tả “biển”. |
| Expected Output | Ảnh biển đứng trước ảnh thác. |
| Actual Output | Chưa chạy trên máy demo |
| Result | Chưa chạy trên máy demo |
| SHA đã chạy | Chưa chạy |
| Ngày chạy (UTC+7) | Chưa chạy |
| Profile / phụ thuộc | Dự kiến: Supabase, PE-Core và app Android trên máy demo. |

## Test steps

1. Tải hai ảnh thật.
2. Chờ worker.
3. Tìm.
4. Ghi hạng từng ảnh.

Kết quả trên stack cục bộ, có thành phần thay thế: [local-stack](../local-stack/README.md).

### Đối chiếu của Huy trên RTX 3050, 08/12/2026

Đã thử mã tìm kiếm tại `ceaa222` lúc 22:45 (UTC+7) với PostgreSQL/pgvector và PE-Core-L14-336 qua HTTP trên RTX 3050 Laptop 6 GB. Mô hình dùng checkpoint `bafb0f76541d399057e980a25947f67acec76575`. Ca này đưa hai ảnh gốc vào encoder, nạp vector vào bảng thử rồi gọi `POST /v1/searches` với mô tả “biển”. Bản dịch được cố định thành “beach”. Danh tính và dữ liệu thư viện dùng bộ thử; bước tải ảnh, worker, OpenAI và Android còn chờ kiểm tra trên máy demo.

| Ảnh | Điểm cosine | Hạng với ngưỡng 0,20 | Hạng khi thử 0,19 |
|---|---:|---|---|
| bien_nha_trang.jpg | 0,195866 | Bị lọc | 1 |
| thac_datanla.jpg | 0,124538 | Bị lọc | Bị lọc |

Với ngưỡng mặc định 0,20, API trả HTTP 200, `EMPTY`, 0 ảnh. Đổi riêng ngưỡng của tiến trình thử thành 0,19 trả 1 ảnh. Hai ảnh chỉ đủ để xác định nguyên nhân của lượt này. Trước khi đổi ngưỡng dự án, cần đo thêm trên bộ truy vấn có nhãn, gồm cả truy vấn phải trả rỗng.

Để lặp lại phép thử thành phần, khởi động model và chuẩn bị `group10_test` theo [README dịch vụ model](../../../../services/model/README.md) và [README tìm kiếm](../../../../services/backend/api/search/README.md). Từ gốc repo, dùng môi trường Backend và chạy `python -m services.backend.tests.search.verify_u016`. Lệnh in cả hai kết quả, trả mã 1 nếu có tiêu chí chưa đạt.

### Kết quả của Phúc trên RTX 2050, 08/12/2026

Phúc chạy cùng mã `ceaa222` và cùng checkpoint lúc 14:47 (UTC+7). PE-Core chạy trên GPU; PostgreSQL 17.6 mới, worker và PaddleOCR là thật. Storage dùng thư mục local, API gọi qua FastAPI TestClient, bản dịch được cố định thành “a beach”. Hai ảnh qua đủ METADATA, OCR và EMBEDDING. Ảnh biển đứng hạng 1, ảnh thác bị lọc, tổng 1 ảnh. Bản ghi không lưu điểm cosine và ngưỡng; cấu hình mặc định là 0,20. Xem [bản ghi lượt đạt](../pe-core/20261208T074738Z_274ec308.json). Lượt trước lúc 14:29 dừng vì tải ảnh trả HTTP 500: [bản ghi](../pe-core/20261208T072932Z_dced7bbb.json).

### Kết luận hiện tại

Hai lượt dùng cùng mã và cùng checkpoint. Kết quả khác nhau vì câu dịch cố định khác nhau: với “a beach”, ảnh biển được trả về; với “beach”, ảnh biển chỉ đạt 0,195866 nên bị lọc. Điểm của ảnh biển sát ngưỡng, nên kết quả phụ thuộc cách dịch. Ca này chưa kết luận.

Cần chạy lại trên máy Phúc với bản dịch OpenAI thật, qua luồng tải ảnh → worker → tìm “biển” trên Android. Ghi ID hai ảnh, câu tiếng Anh sau dịch, điểm cosine từng ảnh, ngưỡng và hạng hoặc trạng thái bị lọc. Nếu đổi ngưỡng, đo trước trên bộ truy vấn có nhãn, gồm cả truy vấn phải trả rỗng.
