# Script vận hành demo

Các script PowerShell chạy trên Windows, nhận tham số `-Profile test|live`. Quy trình chạy từ checkout sạch ở [bàn giao Template3 §5](../docs/TEMPLATE3-HANDOFF.md#quy-trình-chạy-dự-kiến-từ-checkout-sạch).

| Script | Việc | Chủ |
|---|---|---|
| `demo/bootstrap.ps1` | Cài phụ thuộc theo profile, chạy migration và seed; in môi trường đích đã che bí mật và phiên bản schema | Cương |
| `demo/start.ps1` | Khởi động trên máy demo theo thứ tự DB/Storage → model → API → worker → ngrok | Phúc |
| `demo/smoke.ps1` | Chạy luồng login → upload → job → search → confirm → tra trạng thái với hai tài khoản | Huy |
| `demo/check_search_model.py` | Kiểm riêng TC-U016-01/04 với PE-Core, worker và DB mới; Storage local, bản dịch cố định | Phúc |

Script không in hay ghi khóa bí mật ra log. Chỉ profile model mới tải trọng số.

Chạy bộ kiểm model bằng Python của Backend từ gốc repo:

```powershell
.\services\backend\.venv\Scripts\python.exe scripts/demo/check_search_model.py --check-local
.\services\backend\.venv\Scripts\python.exe scripts/demo/check_search_model.py
```

Lệnh đầu chỉ kiểm file và phụ thuộc. Lệnh sau yêu cầu PE-Core đang chạy ở cổng 8002 và DB test local ở cổng 55432; tạo DB tạm riêng, không sửa DB cũ. Kết quả và giới hạn ở [runbook](../docs/demo-runbook-phuc.md).
