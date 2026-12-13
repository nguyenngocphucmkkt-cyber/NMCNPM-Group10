# TC-U018-02 — Hủy đề xuất

| Field | Specification |
|---|---|
| Test case | TC-U018-02 |
| Related Use case | U018 |
| Context | A có đề xuất đang chờ. |
| Input Data | Hủy đúng phiên bản; sau đó thử xác nhận. |
| Expected Output | Không có album mới; đề xuất đã hủy không xác nhận được nữa. |
| Actual Output | Đề xuất CANCELLED; xác nhận sau đó bị từ chối (HTTP 409 PROPOSAL_NOT_PENDING); không có album mới. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:03 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Lập đề xuất.
2. Hủy.
3. Thử xác nhận.
4. Đếm album.

Kịch bản thiết kế ban đầu: [tc-u018-02.json](../../../../demo/fixtures/conversations/tc-u018-02.json).
