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

Trên RTX 2050, chạy lại qua luồng tải ảnh → worker → tìm “biển” trên Android. Ghi ID hai ảnh, câu tiếng Anh thực tế sau dịch, ngưỡng và hạng hoặc trạng thái bị lọc để Quân đối chiếu với PDF.
