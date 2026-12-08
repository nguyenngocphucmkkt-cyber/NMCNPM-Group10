# TC-U002-03 — Email chưa đăng ký

| Field | Specification |
|---|---|
| Test case | TC-U002-03 |
| Related Use case | U002 |
| Context | Không có tài khoản nào dùng email thử. |
| Input Data | Email lạ, mật khẩu bất kỳ. |
| Expected Output | Cùng mã lỗi và thông báo với ca sai mật khẩu; không tạo người dùng. |
| Actual Output | Chưa chạy trên máy demo |
| Result | Chưa chạy trên máy demo |
| SHA đã chạy | Chưa chạy |
| Ngày chạy (UTC+7) | Chưa chạy |
| Profile / phụ thuộc | Dự kiến: Supabase, PE-Core và app Android trên máy demo. |

## Test steps

1. Đăng nhập bằng email lạ.
2. So phản hồi với ca sai mật khẩu.
3. Đếm người dùng.

Kết quả trên stack cục bộ, có thành phần thay thế: [local-stack](../local-stack/README.md).
