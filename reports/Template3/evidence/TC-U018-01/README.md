# TC-U018-01 — Xác nhận phiên bản hiện hành

| Field | Specification |
|---|---|
| Test case | TC-U018-01 |
| Related Use case | U018 |
| Context | A có hai ảnh và một đề xuất đang chờ. |
| Input Data | Câu “Tạo album … từ các ảnh đã chọn” cùng hai ảnh đã chọn. |
| Expected Output | Trước xác nhận không có album; sau xác nhận có đúng album và danh sách đã duyệt. |
| Actual Output | Trước xác nhận: không có album mới. Sau xác nhận: SUCCEEDED, đúng tên và 2 ảnh đã duyệt. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:03 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Nhắn trợ lý.
2. Đếm album.
3. Xác nhận.
4. Mở album.

Kịch bản thiết kế ban đầu: [tc-u018-01.json](../../../../demo/fixtures/conversations/tc-u018-01.json).
