# TC-U016-02 — Chữ tiếng Việt kết hợp tỉnh và ngày

| Field | Specification |
|---|---|
| Test case | TC-U016-02 |
| Related Use case | U016 |
| Context | A có ảnh chữ “ĐÀ LẠT 2026” không GPS và ảnh biển có GPS ở Khánh Hòa, chụp ngày 27/01/2024. |
| Input Data | Từ khóa “Đà Lạt”; rồi tỉnh Khánh Hòa với ngày chụp 27/01/2024; rồi cả hai. |
| Expected Output | Mỗi bộ lọc chỉ trả ảnh thỏa điều kiện; khi kết hợp không tự bỏ điều kiện nào. |
| Actual Output | Từ khóa: có ảnh chữ, không có ảnh biển. Tỉnh và ngày: có ảnh biển, không có ảnh chữ. Kết hợp: 0 ảnh. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:03 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Tải hai ảnh.
2. Chờ OCR và tra tỉnh từ GPS.
3. Tìm ba lượt.
