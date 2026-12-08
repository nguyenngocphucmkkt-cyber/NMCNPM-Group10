# TC-U016-03 — Lọc ngày chụp với ảnh thiếu EXIF

| Field | Specification |
|---|---|
| Test case | TC-U016-03 |
| Related Use case | U016 |
| Context | A có ảnh không có EXIF, vừa tải hôm nay. |
| Input Data | Ngày hôm nay, lần lượt theo ngày tải lên và theo ngày chụp. |
| Expected Output | Có trong kết quả theo ngày tải lên; bị loại khi lọc theo ngày chụp. |
| Actual Output | Chưa chạy trên máy demo |
| Result | Chưa chạy trên máy demo |
| SHA đã chạy | Chưa chạy |
| Ngày chạy (UTC+7) | Chưa chạy |
| Profile / phụ thuộc | Dự kiến: Supabase, PE-Core và app Android trên máy demo. |

## Test steps

1. Tải ảnh thiếu EXIF.
2. Chờ worker.
3. Tìm theo hai loại ngày.

Kết quả trên stack cục bộ, có thành phần thay thế: [local-stack](../local-stack/README.md).
