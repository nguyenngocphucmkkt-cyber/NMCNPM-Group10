# TC-U018-05 — Mất phản hồi xác nhận, gửi lại và bấm hai lần

| Field | Specification |
|---|---|
| Test case | TC-U018-05 |
| Related Use case | U018 |
| Context | A có đề xuất đang chờ; phản hồi đầu tiên bị bỏ. |
| Input Data | Hai xác nhận đồng thời khác mã yêu cầu, rồi gửi lại mã đầu tiên. |
| Expected Output | Mọi mã đều trỏ về một yêu cầu chính thức; chỉ có một album. |
| Actual Output | Hai mã tra ra cùng yêu cầu và cùng album, SUCCEEDED; gửi lại không đổi; số album tăng đúng 1. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:04 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Hai luồng xác nhận cùng lúc.
2. Tra từng mã.
3. Gửi lại.
4. Đếm album.

Kịch bản thiết kế ban đầu: [tc-u018-05.json](../../../../demo/fixtures/conversations/tc-u018-05.json).
