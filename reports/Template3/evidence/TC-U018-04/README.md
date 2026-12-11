# TC-U018-04 — Lỗi tạm thời ở một ảnh sau khi tạo album

| Field | Specification |
|---|---|
| Test case | TC-U018-04 |
| Related Use case | U018 |
| Context | Cơ sở dữ liệu được cấu hình lỗi khi thêm ảnh thứ hai. |
| Input Data | Đề xuất hai ảnh; sau đó thử lại bằng mã yêu cầu gốc. |
| Expected Output | Trả PARTIAL và giữ ảnh đã thêm; thử lại thêm ảnh còn thiếu vào đúng album đó. |
| Actual Output | PARTIAL: ảnh 1 xong, ảnh 2 lỗi. Thử lại: SUCCEEDED, cùng album, đủ 2 ảnh; số album tăng đúng 1. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:04 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Gắn lỗi.
2. Xác nhận.
3. Gỡ lỗi.
4. Thử lại.
5. Đếm album và ảnh.

Kịch bản thiết kế ban đầu: [tc-u018-04.json](../../../../demo/fixtures/conversations/tc-u018-04.json).
