# TC-U002-01 — Đăng nhập đúng tài khoản A

| Field | Specification |
|---|---|
| Test case | TC-U002-01 |
| Related Use case | U002 |
| Context | Tài khoản A và B đã được tạo; B vừa tải một ảnh. |
| Input Data | Email và mật khẩu đúng của A. |
| Expected Output | Cấp phiên mới; thư viện mở ra là của A, không có ảnh của B. |
| Actual Output | HTTP 200; /me là Demo A; thư viện có 0 ảnh, không có ảnh của B. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:02 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. B tải một ảnh.
2. Đăng nhập A.
3. Đọc /me.
4. Mở toàn bộ thư viện và đối chiếu.
