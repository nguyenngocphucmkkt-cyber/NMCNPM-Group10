# Chạy demo và kiểm tra phần thư viện của Phúc

Áp dụng cho bản ghép `integration/template3`. Phúc phụ trách chạy hai ca tìm kiếm với model thật và bàn giao kết quả để kiểm tra chéo.

## Trạng thái ngày 08/12/2026

| Thành phần | Đã xác nhận | Phần còn phải kiểm |
|---|---|---|
| PE-Core trên máy Phúc | Python 3.11.9, PyTorch 2.8.0+cu128, RTX 2050 4 GB. Dịch vụ tại `127.0.0.1:8002`; kiểm ảnh/văn bản trả vector 1024 chiều. Hai ca tìm kiếm với model thật đạt khi bản dịch cố định là “a beach”. | Huy đối chiếu trên RTX 3050: với “beach”, ảnh biển đạt 0,195866, dưới ngưỡng 0,20. Chạy lại TC-U016-01 với bản dịch OpenAI thật trước khi chốt. |
| PostgreSQL local | PostgreSQL 17.6 trong `group10-phuc-test-db`, TCP `127.0.0.1:55432`. Đã áp migration 001–007 trên DB mới; DB thử đã dọn sau lượt chạy. | Kiểm môi trường Supabase theo phân công. |
| Backend | Python 3.13.17; đăng nhập, tải ảnh và tìm kiếm qua FastAPI TestClient đạt với DB/worker/model thật. | Kiểm luồng HTTP/Android trên bản demo đầy đủ. |
| Worker/OCR | Hai ảnh mẫu đã qua METADATA/OCR/EMBEDDING. PaddleOCR CPU dùng PP-OCRv6_small_det, PP-OCRv6_medium_rec; thu ảnh về cạnh dài 1280. | Chạy cùng Supabase Storage thật trong buổi diễn tập. |

Phúc chạy tại máy demo ngày 08/12/2026, lúc 14:47 (UTC+7). [Bằng chứng hai ca đạt](../reports/Template3/evidence/pe-core/20261208T074738Z_274ec308.json): `TC-U016-01` trả ảnh biển hạng 1 trong 1 kết quả, không trả ảnh thác; đủ ba bước worker thành công. `TC-U016-04` đếm đúng 32/33 token, API lần lượt trả HTTP 200 và HTTP 422 `QUERY_TOO_LONG`. Bản dịch cố định và Storage local; không suy ra Supabase/OpenAI đã được kiểm. Huy chưa chạy chéo.

## 1. Giữ một dịch vụ PE-Core chạy

Thực hiện từ gốc repository. Không mở thêm model nếu cửa sổ cũ vẫn đang chạy.
Mã upstream và trọng số nằm ngoài Git. Đặt `PE_CORE_SOURCE` trỏ tới checkout upstream trên máy chạy; có thể đặt `HF_HOME` nếu cần dùng cache trọng số riêng.

```powershell
$Root = (Get-Location).Path
$env:PYTHONPATH = $env:PE_CORE_SOURCE
$env:MODEL_REVISION = 'bafb0f76541d399057e980a25947f67acec76575'
$env:MODEL_CHECKPOINT = 'PE-Core-L14-336'
$env:MODEL_DEVICE = 'cuda'
$env:MODEL_SERVICE_HOST = '127.0.0.1'
$env:MODEL_SERVICE_PORT = '8002'
Set-Location (Join-Path $Root 'services\model')
.\.venv\Scripts\python.exe server.py
```

Upstream phải ở commit `3e352cca660658d4b5c90f42a7808b11469e4c66`. Chờ `Application startup complete` rồi giữ cửa sổ mở. Hướng dẫn cài phụ thuộc: [model README](../services/model/README.md).

Trong PowerShell thứ hai, tại gốc repository:

```powershell
$env:MODEL_REVISION = 'bafb0f76541d399057e980a25947f67acec76575'
$env:MODEL_SERVICE_URL = 'http://127.0.0.1:8002'
.\services\model\.venv\Scripts\python.exe .\services\model\verify_http.py
```

Kết quả mong đợi: `tokens: [32, 33]`, `overLimitCode: QUERY_TOO_LONG`, `imageDims: 1024`, `textDims: 1024`, đúng revision. Phép thử này chưa kiểm tìm kiếm qua Backend.

## 2. Hai ca tìm kiếm với model thật

Mở Docker Desktop. Kiểm cơ sở dữ liệu bằng TCP, vì socket Unix trong container có thể không trả lời:

```powershell
docker exec group10-phuc-test-db pg_isready -h 127.0.0.1 -p 5432 -U supabase_admin -d group10_test
```

Nếu container đang tắt, chạy `docker start group10-phuc-test-db` trước. Giữ nguyên container cũ có hậu tố `init-failed`.

Lệnh kiểm dưới đây dùng môi trường Backend và môi trường worker đã cài OCR. Chạy từ gốc repository:

```powershell
.\services\backend\.venv\Scripts\python.exe .\scripts\demo\check_search_model.py --check-local
.\services\backend\.venv\Scripts\python.exe .\scripts\demo\check_search_model.py
```

- `--check-local` chỉ kiểm file và phụ thuộc; không kết nối DB/model, không kết luận test case đạt.
- Lượt thật tạo DB tên ngẫu nhiên `group10_pe_*` trong container test, áp migration 001–007 và tạo tài khoản thử mới. Không áp migration hoặc thay tài khoản trong DB cũ. Kết thúc sẽ đóng worker do chính lệnh này mở và dọn đúng DB mới vừa tạo.
- API chạy qua FastAPI TestClient; worker, PaddleOCR, PostgreSQL và PE-Core là thật. Storage dùng thư mục local. Bản dịch cố định: `biển` → `a beach`; hai mô tả biên → 30/31 lần `cat`, được tokenizer thật kiểm thành 32/33 token. Không kết luận OpenAI hay Supabase đã được kiểm.
- Storage local ánh xạ object key sang tên tệp SHA-256 ngắn, worker dùng cùng ánh xạ. Cách này tránh giới hạn đường dẫn Windows khi checkout nằm trong nhiều thư mục; object key trong DB giữ nguyên.
- `TC-U016-01`: tải ảnh biển Nha Trang và thác Datanla, chờ đủ ba bước worker, kiểm ảnh biển có trong kết quả và đứng trước ảnh thác nếu cả hai cùng xuất hiện.
- `TC-U016-04`: kiểm tokenizer thật rồi gửi tìm kiếm qua API; 32 token nhận HTTP 200, 33 token nhận HTTP 422 `QUERY_TOO_LONG`.
- Kết quả ca đã chạy ở `reports/Template3/evidence/pe-core/*.json`; log worker ở `demo/private/pe-core-check/`. Nếu bị chặn kết nối trước khi chạy ca nào, chẩn đoán chỉ lưu trong `demo/private/pe-core-check/`, không thêm vào hồ sơ nộp. Không đổi `Failed`/`Blocked` thành đạt khi chưa chạy lại. Huy chạy chéo trước khi nhóm cập nhật báo cáo chung.

Mặc định đọc thông tin container từ `demo/private/local-db/connection.json`, dùng Python tại `services/worker/.venv` và lưu cache OCR vào `demo/private/paddle-cache/official_models`. Có thể chỉ định `--config` và `--worker-python` khi chạy. Nếu cần giữ cấu hình riêng của máy, tạo `demo/private/pe-core-check.local.json` với các khóa `databaseConfig`, `workerPython`, `ocrModels`; đường dẫn tương đối được tính từ gốc repo. Không in hoặc commit file kết nối. Model OCR chưa có trong cache sẽ được Paddle tải lần đầu.

## 3. Demo đầy đủ với dịch vụ thật

Sau khi Cương bàn giao cấu hình Supabase và Quân/Huy ráp các dịch vụ, dùng `.env` local theo `.env.example`, cài môi trường worker tại `services/worker/.venv` và chạy từ gốc repo:

```powershell
.\scripts\demo\start.ps1 -Profile test -DryRun
.\scripts\demo\start.ps1 -Profile live -OpenTunnel
.\scripts\demo\start.ps1 -Profile live -Status
.\scripts\demo\start.ps1 -Profile live -Stop
```

`start.ps1` kiểm điều kiện trước khi mở tiến trình; chỉ quản lý PID do chính script tạo. Model đang mở tay phải được dừng ở cửa sổ của nó. Không đưa trọng số, `.env`, môi trường Python, APK hay ảnh cá nhân vào commit.

Smoke đầy đủ và 25 ca của nhóm: [tests/e2e/README.md](../tests/e2e/README.md). Bộ `local_stack.py` hiện dùng encoder màu; chỉ chạy lại bộ đó không thay cho hai ca PE-Core ở mục 2. Báo cáo chung do Huy ráp; các kết quả cũ giữ trong evidence và Git history, không lặp nhật ký từng lượt trong runbook.
