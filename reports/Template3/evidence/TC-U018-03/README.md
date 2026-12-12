# TC-U018-03 — Sửa danh sách rồi xác nhận phiên bản cũ

| Field | Specification |
|---|---|
| Test case | TC-U018-03 |
| Related Use case | U018 |
| Context | A có đề xuất phiên bản 1 gồm hai ảnh. |
| Input Data | Sửa còn một ảnh; xác nhận phiên bản 1 rồi phiên bản 2. |
| Expected Output | Phiên bản 1 bị từ chối; phiên bản 2 tạo album chỉ có ảnh đã giữ. |
| Actual Output | Phiên bản 1 bị từ chối (HTTP 409 PROPOSAL_VERSION_CONFLICT), chưa có album. Phiên bản 2: album có đúng 1 ảnh đã giữ. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:04 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Lập đề xuất.
2. Sửa.
3. Xác nhận bản cũ.
4. Xác nhận bản mới.
5. Mở album.

Kịch bản thiết kế ban đầu: [tc-u018-03.json](../../../../demo/fixtures/conversations/tc-u018-03.json).
