# Script vận hành demo

Script PowerShell chạy trên Windows, nhận tham số `-Profile test|live`. Quy trình chạy từ checkout sạch ở [bàn giao Template3 §5](../docs/TEMPLATE3-HANDOFF.md#quy-trình-chạy-dự-kiến-từ-checkout-sạch).

| Script | Việc | Chủ |
|---|---|---|
| `demo/bootstrap.ps1` | Cài phụ thuộc theo profile, chạy migration và seed; in môi trường đích đã che bí mật và phiên bản schema | Cương |
| `demo/start.ps1` | Khởi động trên máy demo theo thứ tự DB/Storage → model → API → worker → ngrok | Phúc |
| `demo/smoke.ps1` | Chạy luồng login → upload → job → search → confirm → tra trạng thái với hai tài khoản | Huy |

Script không in hay ghi khóa bí mật ra log. Chỉ profile model mới tải trọng số.
