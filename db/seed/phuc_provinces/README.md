# Seed tỉnh/thành cho migration 003 · Ngọc Phúc

Đã chuẩn bị **34 ranh giới tỉnh/thành thật** từ GSO/OCHA/HDX, COD-AB v02, valid_on 2025-09-25. Đã kiểm checksum, số tỉnh, mã duy nhất, cấu trúc Polygon/MultiPolygon, vòng khép kín và tọa độ WGS 84 bằng importer. Ngày 08/12/2026 đã nạp đủ 34 tỉnh vào PostgreSQL 17/PostGIS 3.3.7 cục bộ; riêng An Giang có một vòng tự chạm nên importer sửa bằng `ST_MakeValid` (diện tích không đổi). Chưa nạp vào Supabase. Khi bảng provinces còn rỗng, worker vẫn ghi GPS nhưng province_code = NULL.

## Nguồn, giấy phép và mã tỉnh

- [Nguồn chính thức](https://data.humdata.org/dataset/cod-ab-vnm): General Statistics Office of Vietnam (GSO); OCHA ROAP/OCHA FIS; Humanitarian Data Exchange (HDX).
- Metadata HDX trả giấy phép **CC BY-IGO 3.0**. URL giấy phép, attribution, phiên bản, thời điểm lấy, resource ID và SHA-256 được ghim trong `hdx-vnm-adm1-v02.source.json`; giữ attribution khi dùng/chia sẻ dữ liệu.
- Chỉ dùng lớp vnm_admin1.geojson, giữ nguyên hình học và tên tiếng Việt. Không dùng lớp điểm/đường hoặc suy đa giác từ tọa độ trung tâm.
- P-code nguồn VN48 được chuyển thành chuỗi `48`, khớp fixture tìm kiếm Huy; VN01 thành `01`, giữ số 0 đầu. Chỉ chấp nhận mẫu VN + hai chữ số, không suy mã theo tên. Danh mục 34 mã/tên ở `provinces.catalog.json`.
- GeoJSON đầy đủ khoảng 42 MB được chuẩn bị tại demo/private/provinces, đã gitignore. Git chỉ lưu công cụ, danh mục và thông tin nguồn/checksum.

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
