# TC-U011-05 — Mất phản hồi sau khi đã tạo, gửi lại cùng mã

| Field | Specification |
|---|---|
| Test case | TC-U011-05 |
| Related Use case | U011 |
| Context | A đã đăng nhập; phản hồi lần đầu bị bỏ. |
| Input Data | Cùng mã yêu cầu và cùng nội dung, gửi hai lần. |
| Expected Output | Cùng một album; không có album thứ hai. |
| Actual Output | Hai lần trả cùng một album; số album tăng đúng 1. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:02 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Gửi yêu cầu, bỏ phản hồi.
2. Gửi lại nguyên yêu cầu.
3. Đếm album.

Kịch bản thiết kế ban đầu: [tc-u011-05.json](../../../../demo/fixtures/conversations/tc-u011-05.json).
