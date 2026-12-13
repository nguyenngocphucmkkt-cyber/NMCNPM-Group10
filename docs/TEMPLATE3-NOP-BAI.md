# Template3 · Các bước còn lại để nộp bài

Hạn nộp: **00:00 Chủ nhật 13/12/2026 (UTC+7)**. Báo cáo kiểm thử đã xong trong PR #36. Làm lần lượt các bước dưới đây trên máy Windows.

## 1. Merge PR #36 vào `dev`

PR #36 gồm báo cáo Template3, bằng chứng 25 ca và hai bản sửa lỗi:

- tải được ảnh .jpg có nhúng ảnh phụ;
- hạ ngưỡng tìm kiếm `SEARCH_MIN_COSINE` từ 0,20 xuống 0,16.

Đọc nhanh [báo cáo PDF](../reports/Template3/Template3-KiemThu.pdf) trên nhánh `docs/template3-final` rồi merge.

## 2. Cập nhật máy demo

1. `git switch dev`, rồi `git pull`.
2. Trong `.env`, sửa `SEARCH_MIN_COSINE=0.16`. Mã mới mặc định 0,16, nhưng `.env` cũ ghi 0.20 sẽ ghi đè.
3. Khởi động lại API, worker và dịch vụ mô hình.
4. Trên điện thoại, tìm “biển” vài lần. Kết quả mong đợi: lần nào cũng ra ảnh biển.

Nếu tìm “biển” vẫn có lần không ra ảnh, báo Quân trước khi nộp.

## 3. Merge `dev` vào `main`

Mở PR từ `dev` vào `main` rồi merge. `main` là bản nộp.

Nếu dùng AI trong lúc làm các bước trên, ghi log vào `docs/ai-usage/AI-Usage-T03.md` và merge vào `main` **trước** bước 4. Gói nộp đọc log từ repo.

## 4. Dựng gói nộp

Cần:

- `gh` đã đăng nhập (`gh auth status`);
- Python có `matplotlib`, `reportlab`, `pymupdf`, `pillow`;
- file APK demo Quân gửi (`group10-demo-ngrok-0d9b942.apk`).

Mã Android không đổi từ commit `0d9b942`, nên dùng lại được APK này. App gọi tới địa chỉ ngrok hiện tại của máy demo.

Chạy từ gốc repo:

```powershell
git fetch origin
git switch main
git pull
python -X utf8 tools/submission/build_t03.py --apk <đường dẫn APK>
```

Script ghi gói vào thư mục `Group10-Nop-T03`, nằm cạnh thư mục repo. `10.zip` có 7 file:

- `AI-Usage-T03`, `.md` và `.pdf`;
- `Commit-History-T03`, `.md` và `.pdf`;
- `Template3-KiemThu`, `.md` và `.pdf`;
- `Group10-Demo.apk`.

Mở thử ba file PDF. Commit-History phải có các commit của PR #36.

## 5. Kiểm tra trước khi nộp

- **Moodle:** xem Template3 có yêu cầu video demo hoặc mã nguồn không. Nếu có, thêm vào cùng `10.zip`.
- **Bảng đóng góp:** cả nhóm xác nhận 25% mỗi người.
- **Máy demo:** nếu giảng viên chạy thử APK, máy demo phải bật đúng lúc đó và có tài khoản demo đưa cho giảng viên. Không ghi mật khẩu vào gói nộp.

Nộp `10.zip` lên Moodle, không nộp link Drive.
