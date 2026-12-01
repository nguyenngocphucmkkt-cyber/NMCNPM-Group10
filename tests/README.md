# Test liên module

Test của từng module nằm trong module đó (`services/*/tests/`, `android/app/src/test`). Thư mục này chỉ chứa test chạm nhiều module.

| Thư mục | Nội dung | Chủ |
|---|---|---|
| `contract/` | Kiểm tra producer FastAPI và consumer Android khớp `contracts/` và ví dụ của từng miền | Cương |
| `e2e/` | Luồng hai tài khoản từ đăng nhập đến tạo album qua tác nhân, chạy cùng `scripts/demo/smoke.ps1` | Huy |

Mỗi lần chạy ghi lại SHA, profile, chế độ của từng phụ thuộc (thật hay fixture) và revision mô hình. Chỉ đánh dấu đạt cho kết nối đã chạy với dịch vụ thật.
