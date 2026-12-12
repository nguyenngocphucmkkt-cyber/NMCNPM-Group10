# TC-U002-02 — Sai mật khẩu

| Field | Specification |
|---|---|
| Test case | TC-U002-02 |
| Related Use case | U002 |
| Context | Tài khoản A tồn tại. |
| Input Data | Email đúng của A, mật khẩu sai. |
| Expected Output | Báo “Email hoặc mật khẩu không đúng”; không cấp phiên. |
| Actual Output | HTTP 401 INVALID_CREDENTIALS: “Email hoặc mật khẩu không đúng.”; số phiên không đổi. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:02 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Đếm phiên trong CSDL.
2. Đăng nhập với mật khẩu sai.
3. Đếm lại.
