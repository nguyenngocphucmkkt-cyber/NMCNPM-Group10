# TC-U002-03 — Email chưa đăng ký

| Field | Specification |
|---|---|
| Test case | TC-U002-03 |
| Related Use case | U002 |
| Context | Không có tài khoản nào dùng email thử. |
| Input Data | Email lạ, mật khẩu bất kỳ. |
| Expected Output | Cùng mã lỗi và thông báo với ca sai mật khẩu; không tạo người dùng. |
| Actual Output | HTTP 401 INVALID_CREDENTIALS, nội dung giống hệt ca sai mật khẩu; số người dùng không đổi. |
| Result | Passed |
| SHA đã chạy | `da60c4c` và các bản sửa lỗi ngày 11/12/2026 |
| Ngày chạy (UTC+7) | 11/12/2026 19:02 |
| Profile / phụ thuộc | [Môi trường tích hợp](../local-stack/README.md): API, PostgreSQL, worker và PaddleOCR thật; lưu ảnh, LLM và mã hóa ảnh giả lập. |

## Test steps

1. Đăng nhập bằng email lạ.
2. So phản hồi với ca sai mật khẩu.
3. Đếm người dùng.
