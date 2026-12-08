# TC-U002-01 — Đăng nhập đúng tài khoản A

| Field | Specification |
|---|---|
| Test case | TC-U002-01 |
| Related Use case | U002 |
| Context | Tài khoản A và B đã được tạo; B vừa tải một ảnh. |
| Input Data | Email và mật khẩu đúng của A. |
| Expected Output | Cấp phiên mới; thư viện mở ra là của A, không có ảnh của B. |
| Actual Output | Chưa chạy trên máy demo |
| Result | Chưa chạy trên máy demo |
| SHA đã chạy | Chưa chạy |
| Ngày chạy (UTC+7) | Chưa chạy |
| Profile / phụ thuộc | Dự kiến: Supabase, PE-Core và app Android trên máy demo. |

## Test steps

1. B tải một ảnh.
2. Đăng nhập A.
3. Đọc /me.
4. Mở toàn bộ thư viện và đối chiếu.

Kết quả trên stack cục bộ, có thành phần thay thế: [local-stack](../local-stack/README.md).
