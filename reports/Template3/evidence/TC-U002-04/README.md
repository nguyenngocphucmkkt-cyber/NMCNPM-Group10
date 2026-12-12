# TC-U002-04 — Bỏ trống trường bắt buộc

| Field | Specification |
|---|---|
| Test case | TC-U002-04 |
| Related Use case | U002 |
| Context | Ứng dụng ở màn hình đăng nhập. |
| Input Data | Để trống cả hai trường; sau đó chỉ điền email. |
| Expected Output | Chỉ ra trường cần bổ sung và không gửi yêu cầu đăng nhập. |
| Actual Output | Để trống cả hai: báo “Vui lòng nhập email.” và “Vui lòng nhập mật khẩu.” ngay dưới từng trường. Chỉ điền email: chỉ còn báo ở trường mật khẩu. Ca chạy khi đã ngắt đường tới máy chủ mà không hiện lỗi kết nối, nên ứng dụng không gửi yêu cầu. |
| Result | Passed |
| SHA đã chạy | Phiên bản mã không ghi lại |
| Ngày chạy (UTC+7) | 08/12/2026 02:12 |
| Profile / phụ thuộc | Ứng dụng trên máy ảo Android API 36, Backend của [môi trường tích hợp](../local-stack/README.md). |

## Test steps

1. Bấm Đăng nhập khi để trống.
2. Đọc thông báo tại từng trường.
3. Điền email, bấm lại.

Ảnh màn hình: [TC-U002-04-a.png](../local-stack/screens/TC-U002-04-a.png), [TC-U002-04-b.png](../local-stack/screens/TC-U002-04-b.png).
