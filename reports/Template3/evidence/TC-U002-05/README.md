# TC-U002-05 — Mất mạng trước khi nhận phản hồi đăng nhập

| Field | Specification |
|---|---|
| Test case | TC-U002-05 |
| Related Use case | U002 |
| Context | Ứng dụng ở màn hình đăng nhập; đường tới máy chủ bị ngắt. |
| Input Data | Email và mật khẩu đúng của A. |
| Expected Output | Báo mất kết nối, cho thử lại, không mở thư viện; có mạng lại thì đăng nhập được. |
| Actual Output | Chưa chạy trên máy demo |
| Result | Chưa chạy trên máy demo |
| SHA đã chạy | Chưa chạy |
| Ngày chạy (UTC+7) | Chưa chạy |
| Profile / phụ thuộc | Dự kiến: Supabase, PE-Core và app Android trên máy demo. |

## Test steps

1. Ngắt kết nối.
2. Đăng nhập.
3. Đọc thông báo.
4. Nối lại.
5. Bấm Đăng nhập lần nữa.

Kết quả trên stack cục bộ, có thành phần thay thế: [local-stack](../local-stack/README.md).
