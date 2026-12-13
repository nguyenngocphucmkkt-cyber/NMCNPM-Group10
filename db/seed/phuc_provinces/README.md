# Seed tỉnh/thành cho migration 003 · Ngọc Phúc

Bản seed chứa ranh giới của 34 tỉnh/thành trong danh mục tìm kiếm. Worker dùng tọa độ EXIF và PostGIS để xác định tỉnh cho ảnh.

## Nguồn, giấy phép và mã tỉnh

- Bản mặc định dùng dữ liệu của cơ quan đo đạc, bản đồ và thông tin địa lý Việt Nam do HDX phân phối. Giấy phép CC BY-IGO 3.0, thông tin ghi công, mã tài nguyên và SHA-256 của ZIP và lớp ADM1 nằm trong `hdx-vnm-adm1-2026.source.json`. [Danh mục chính thức trên HDX](https://data.humdata.org/dataset/cod-ab-vnm)
- Lớp ADM1 có 36 đối tượng. Công cụ đối chiếu mã và tên của 34 tỉnh/thành với `provinces.catalog.json`, giữ nguyên hình học và mã quốc gia hai chữ số. Hai đối tượng XPI và XSI nằm ngoài danh mục của ứng dụng. Mã lạ, mã lặp, sai tên hoặc thiếu một đối tượng đều làm bước chuẩn bị thất bại.
- Bản v02 năm 2025 dùng mã dạng VN48. Để tái lập từ ZIP đã lưu, thêm `--source db/seed/phuc_provinces/hdx-vnm-adm1-v02.source.json --archive <zip-v02>`. Tệp GeoJSON lớn nằm trong `demo/private/provinces`.

## Chuẩn bị lại không cần DB

Từ gốc repo, Python 3.11+ và thư viện chuẩn đủ cho hai lệnh này:

```powershell
python db/seed/phuc_provinces/prepare_hdx.py
python db/seed/phuc_provinces/import_provinces.py --geojson demo/private/provinces/vnm_admin1.geojson --manifest demo/private/provinces/vnm_admin1.manifest.json
```

Lệnh đầu tải ZIP ghim từ HDX qua HTTPS, kiểm kích thước/SHA-256, kiểm SHA-256 lớp ADM1 rồi chuẩn bị GeoJSON + manifest. Có ZIP đã tải thì thêm `--archive <đường-dẫn-ZIP>` để không tải lại. File đích đã có và khác nội dung bị từ chối; chọn --output-dir khác để giữ nguyên dữ liệu cũ.

Lệnh thứ hai mặc định **chỉ kiểm tra**. Với dữ liệu nguồn đã ghim, kết quả là `Đạt kiểm tra: 34 tỉnh/thành.` Chế độ này không đọc DSN hoặc kết nối DB.

## Nạp DB

Dùng môi trường có psycopg và `PROVINCES_DATABASE_URL` trỏ đúng DB/schema test hoặc demo cần nạp. Cấu hình kết nối nằm trong môi trường local, không đưa vào Git:

```powershell
python db/seed/phuc_provinces/import_provinces.py --geojson demo/private/provinces/vnm_admin1.geojson --manifest demo/private/provinces/vnm_admin1.manifest.json --apply
```

Importer upsert trong một giao dịch. DB kiểm hình học qua CHECK ST_IsValid của migration 003; kết quả kiểm Python không thay thế kiểm đó. Cần đối chiếu nhận diện tỉnh từ GPS thật và bộ lọc Android khi tích hợp.

## Kiểm thử

`pytest db/seed/phuc_provinces -q` chạy kiểm thử offline; ca PostGIS chỉ chạy khi có WORKER_TEST_DATABASE_URL. Hình vuông trong test là dữ liệu tổng hợp. Các test kiểm quy tắc chuyển mã 48/01, từ chối mã không biết và chặn ZIP sai checksum trước khi ghi file. Không nạp dữ liệu tổng hợp thay dữ liệu nguồn thật.

## Danh mục trong Android

`provinces.catalog.json` tại đây là bản nguồn của danh mục mã/tên. Bản trong `android/app/src/main/assets/` được đóng gói vào APK để bộ lọc hoạt động mà không đọc thư mục seed. Khi cập nhật nguồn, người sửa seed cần đồng bộ bản assets trong cùng thay đổi; test so sánh hai bản sẽ phát hiện sai lệch. Trường `source` ghi xuất xứ dữ liệu, không phải đường dẫn mà app cần mở.
