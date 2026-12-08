# TC-U016-02 — Chữ tiếng Việt kết hợp tỉnh và ngày

| Field | Specification |
|---|---|
| Test case | TC-U016-02 |
| Related Use case | U016 |
| Context | A có ảnh chữ “ĐÀ LẠT 2026” không GPS và ảnh biển có GPS ở Khánh Hòa, chụp ngày 27/01/2024. |
| Input Data | Từ khóa “Đà Lạt”; rồi tỉnh Khánh Hòa với ngày chụp 27/01/2024; rồi cả hai. |
| Expected Output | Mỗi bộ lọc chỉ trả ảnh thỏa điều kiện; khi kết hợp không tự bỏ điều kiện nào. |
| Actual Output | Chưa chạy trên máy demo |
| Result | Chưa chạy trên máy demo |
| SHA đã chạy | Chưa chạy |
| Ngày chạy (UTC+7) | Chưa chạy |
| Profile / phụ thuộc | Dự kiến: Supabase, PE-Core và app Android trên máy demo. |

## Test steps

1. Tải hai ảnh.
2. Chờ OCR và tra tỉnh từ GPS.
3. Tìm ba lượt.

Kết quả trên stack cục bộ, có thành phần thay thế: [local-stack](../local-stack/README.md).
