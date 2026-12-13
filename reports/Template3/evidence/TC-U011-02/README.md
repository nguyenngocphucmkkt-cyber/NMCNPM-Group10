# TC-U011-02 — Tên chỉ có khoảng trắng

| Field | Specification |
|---|---|
| Test case | TC-U011-02 |
| Related Use case | U011 |
| Context | A đã đăng nhập. |
| Input Data | Tên gồm ba dấu cách. |
| Expected Output | Từ chối tên; không tạo album. |
| Actual Output | HTTP 422 INVALID_ALBUM_NAME: “Tên album phải có 1–255 ký tự sau trim.”; số album không đổi. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:02 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Đếm album.
2. Gửi tên toàn khoảng trắng.
3. Đếm lại.

Kịch bản thiết kế ban đầu: [tc-u011-02.json](../../../../demo/fixtures/conversations/tc-u011-02.json).
