# TC-U011-04 — Chọn lẫn ảnh của tài khoản khác

| Field | Specification |
|---|---|
| Test case | TC-U011-04 |
| Related Use case | U011 |
| Context | A và B mỗi người có một ảnh. |
| Input Data | Danh sách gồm ảnh của A và ảnh của B. |
| Expected Output | Từ chối; không có album hay liên kết dở dang; không lộ ảnh thuộc ai. |
| Actual Output | HTTP 404 PHOTO_UNAVAILABLE, giống hệt phản hồi với mã ảnh không tồn tại; không thêm album hay liên kết. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:02 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Tải ảnh cho A và B.
2. A tạo album với cả hai mã.
3. So với mã không tồn tại.
4. Đếm.

Kịch bản thiết kế ban đầu: [tc-u011-04.json](../../../../demo/fixtures/conversations/tc-u011-04.json).
