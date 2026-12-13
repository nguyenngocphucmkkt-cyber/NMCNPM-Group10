# TC-U011-01 — Tạo album với ảnh của mình

| Field | Specification |
|---|---|
| Test case | TC-U011-01 |
| Related Use case | U011 |
| Context | A có hai ảnh. |
| Input Data | Tên chưa dùng và hai mã ảnh của A. |
| Expected Output | Một album đúng tên, đúng hai ảnh đã chọn; dung lượng không đổi. |
| Actual Output | HTTP 201; album đúng tên, đúng 2 ảnh đã chọn; dung lượng không đổi. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:02 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Tải hai ảnh.
2. Ghi dung lượng.
3. Tạo album.
4. Mở album.

Kịch bản thiết kế ban đầu: [tc-u011-01.json](../../../../demo/fixtures/conversations/tc-u011-01.json).
