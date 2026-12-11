# TC-U002-05 — Mất mạng trước khi nhận phản hồi đăng nhập

| Field | Specification |
|---|---|
| Test case | TC-U002-05 |
| Related Use case | U002 |
| Context | Ứng dụng ở màn hình đăng nhập; đường tới máy chủ bị ngắt. |
| Input Data | Email và mật khẩu đúng của A. |
| Expected Output | Báo mất kết nối, cho thử lại, không mở thư viện; có mạng lại thì đăng nhập được. |
| Actual Output | Khi ngắt đường tới máy chủ: báo “Mất kết nối. Bạn có thể thử lại.”, vẫn ở màn hình đăng nhập, số phiên trong CSDL không đổi. Nối lại và bấm Đăng nhập: mở thư viện của A, số phiên tăng 1. |
| Result | Passed |
| SHA đã chạy | Phiên bản mã không ghi lại |
| Ngày chạy (UTC+7) | 08/12/2026 02:13 |
| Profile / phụ thuộc | Ứng dụng trên máy ảo Android API 36, Backend của [môi trường tích hợp](../local-stack/README.md). |

## Test steps

1. Ngắt kết nối.
2. Đăng nhập.
3. Đọc thông báo.
4. Nối lại.
5. Bấm Đăng nhập lần nữa.

Ảnh màn hình: [TC-U002-05-a.png](../local-stack/screens/TC-U002-05-a.png), [TC-U002-05-b.png](../local-stack/screens/TC-U002-05-b.png).
