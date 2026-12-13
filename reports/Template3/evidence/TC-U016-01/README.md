# TC-U016-01 — Tìm bằng mô tả tiếng Việt

| Field | Specification |
|---|---|
| Test case | TC-U016-01 |
| Related Use case | U016 |
| Context | A đã đăng nhập; thư viện có năm ảnh đã phân tích xong, trong đó có một ảnh biển và một ảnh thác nước. |
| Input Data | Mô tả “biển”. |
| Expected Output | Ảnh biển đứng trước ảnh thác. |
| Actual Output | Kết quả có một ảnh là ảnh biển, đứng hạng 1. Ảnh thác không xuất hiện. |
| Result | Passed |
| SHA đã chạy | Ứng dụng `0d9b942`; phiên bản Backend trên máy demo không ghi lại |
| Ngày chạy (UTC+7) | 10/12/2026 21:36 |
| Profile / phụ thuộc | Điện thoại OPPO CPH2743 (Android 16), máy demo, Supabase, OpenAI và PE-Core thật. |

## Test steps

1. Mở màn hình Tìm kiếm.
2. Nhập mô tả “biển”.
3. Bấm Tìm.
4. Đọc thứ tự ảnh.

Ảnh màn hình: [phone-search-bien-20261210.png](phone-search-bien-20261210.png).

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

### So sánh hai lượt ngày 08/12

Hai lượt dùng cùng mã và cùng checkpoint. Kết quả khác nhau vì câu dịch cố định khác nhau: với “a beach”, ảnh biển được trả về; với “beach”, ảnh biển chỉ đạt 0,195866 nên bị lọc. Điểm của ảnh biển sát ngưỡng, nên kết quả phụ thuộc cách dịch. Ca được chạy lại trên máy demo ngày 10/12 và ngưỡng được hiệu chỉnh ngày 11/12, xem hai mục dưới.

### Chạy trên máy demo với điện thoại thật, 10/12/2026

Ứng dụng debug build từ mã `0d9b942`, chạy trên điện thoại OPPO (Android 16), gọi Backend trên laptop Phúc qua ngrok; Supabase, bản dịch OpenAI và PE-Core trên RTX 2050 đều là thật; phiên bản mã của Backend trên máy Phúc không ghi lại được. Thư viện tài khoản A có một ảnh biển và một ảnh thác nước tải từ mạng, khác ảnh Nha Trang và Datanla trong kịch bản, cùng ba ảnh khác; cả năm ảnh đã phân tích xong. Tìm “biển” lúc 21:36 trả 1 ảnh: ảnh biển hạng 1, ảnh thác bị lọc. API không trả câu dịch và điểm cosine nên không ghi được hai giá trị này. Kết quả: **Passed**. Xem [bản ghi](phone-search-bien-20261210.json) và [ảnh màn hình](phone-search-bien-20261210.png).

### Hiệu chỉnh ngưỡng tương đồng, 11/12/2026

Lượt tìm “biển” qua API máy demo ngày 11/12 có tám lần ra ảnh biển và một lần không ra ảnh. Nguyên nhân khả năng cao là ngưỡng 0,20 đặt quá cao: cùng ảnh `bien_nha_trang.jpg`, điểm thay đổi theo câu dịch, từ 0,1723 (“sea”) đến 0,2015 (“a beach”). Ảnh `thac_datanla.jpg` cao nhất chỉ 0,1289.

Đo trên 911 ảnh COCO val2017 với 25 truy vấn một từ:

| Ngưỡng | Ảnh đúng tìm được | Ảnh sai lọt vào |
|---|---:|---:|
| 0,20 | 202/775 (26%) | 0/21631 |
| 0,18 | 400/775 (52%) | 8/21631 |
| 0,17 | 483/775 (62%) | 20/21631 |
| 0,16 | 572/775 (74%) | 57/21631 |

Chọn 0,16 làm giá trị mặc định mới của `SEARCH_MIN_COSINE`. Máy đã có `.env` ghi 0.20 phải sửa tay rồi khởi động lại API. Số liệu: [nguong-cosine-20261211.json](nguong-cosine-20261211.json); mã đo: [do-nguong-cosine.py](do-nguong-cosine.py). Chưa chạy lại trên máy demo với ngưỡng mới.

### Kiểm tra lại mô tả tiếng Anh trên RTX 3050

Chạy PE-Core với cùng trọng số và ngưỡng 0,16 trên hai bộ ảnh độc lập theo SHA-256. Bộ đầu dùng lại bản dịch của 10 câu tiếng Việt do nhóm đã lưu. Bộ thứ hai dùng 7 ảnh đóng gói trong scikit-image 0.25.2 và 10 mô tả tiếng Anh, trong đó 3 mô tả có đáp án rỗng. Mỗi ảnh được đối chiếu với từng câu.

| Bộ dữ liệu | Cặp ảnh và câu | Tìm đúng | Bỏ sót | Trả sai |
|---|---:|---:|---:|---:|
| 18 ảnh nhóm đã dùng để chọn ngưỡng | 180 | 14 | 1 | 0 |
| 7 ảnh kiểm tra độc lập | 70 | 7 | 0 | 0 |

Thêm cụm “a photo of” cho cùng số kết quả đúng và sai trên cả hai bộ. Giữ cách mã hóa bản dịch trực tiếp. Một ảnh biển của bộ đầu vẫn dưới ngưỡng. Điểm từng ảnh và thứ hạng nằm trong [kết quả đo](pe-prompt-comparison.json). [Chương trình so sánh](../../../../services/backend/tests/search/compare_prompts.py) nhận gói ảnh và bản dịch của nhóm, wheel scikit-image cùng đường dẫn xuất JSON. Khi chạy lại phép đo COCO, truyền đường dẫn chú thích và ảnh val2017 cho `do-nguong-cosine.py`; tham số `--project-only` chỉ chạy hai ảnh trong kho mã.
