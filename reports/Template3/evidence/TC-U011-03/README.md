# TC-U011-03 — Trùng tên sau khi bỏ khoảng trắng

| Field | Specification |
|---|---|
| Test case | TC-U011-03 |
| Related Use case | U011 |
| Context | A có sẵn một album. |
| Input Data | Cùng tên, thêm dấu cách ở đầu và cuối. |
| Expected Output | Báo trùng tên; không tạo album thứ hai. |
| Actual Output | HTTP 409 ALBUM_NAME_EXISTS: “Tên album đã tồn tại.”; số album không đổi. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:02 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Tạo album.
2. Gửi tên có khoảng trắng thừa bằng mã yêu cầu mới.
3. Đếm album.

Kịch bản thiết kế ban đầu: [tc-u011-03.json](../../../../demo/fixtures/conversations/tc-u011-03.json).
