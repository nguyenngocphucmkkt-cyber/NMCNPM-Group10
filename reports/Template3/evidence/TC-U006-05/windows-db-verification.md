# Tiền kiểm API và DB trên máy demo Windows

**Thời điểm ghi nhận:** 04/12/2026 15:08:14 (UTC+7). AI agent thực chạy; chưa được Quân review. Nền Git: 5d6dc18 + thay đổi chưa commit, chưa có SHA cho bản triển khai.

| Thành phần | Kết quả |
|---|---|
| Worker toàn bộ tests | 87 passed, 2 skipped; 45,06 giây |
| Backend toàn bộ tests/library | 50 passed, 2 skipped; 73,66 giây |
| Cơ sở dữ liệu | PostgreSQL 17.6 local, vector 0.8.2, PostGIS 3.3.7 |
| Python | 3.11.9; môi trường chẩn đoán của lượt 04/12, chưa thay cho Python từ 3.12 của dự án |

## Phạm vi bằng chứng

Chạy bằng local_checks.tests với cấu hình riêng trong demo/private/local-db; kết nối cố định loopback 127.0.0.1:55432/group10_test, thư mục tạm mới cho mỗi suite. Thông tin xác thực không đưa vào báo cáo. Không gọi Docker API của phiên agent.

Migration 003 thật, prerequisite 001/002 là fixture subset chỉ cho test. Các ca tích hợp sử dụng Storage/danh tính/OCR/model giả theo fixture. Worker bỏ qua hai ca live OCR/model; Backend bỏ qua core wiring và live Storage. Bao gồm test_tc_u006_05_retry_only_failed_item_counts_quota_once, các hồi quy upload tiếp quản/commit/quota/dọn tệp và các ca lease trên PostgreSQL thật.

Đây là bảng tổng kết từ đầu ra pytest, không phải bản chép đầy đủ stdout từng ca. Không dùng nó để khẳng định đã ghép nền Cương, chạy OCR/model thật, build Android hay nghiệm thu hệ thống thật. Trạng thái NOT RUN của nghiệm thu TC-U006-05 trong README vẫn giữ nguyên. Python 3.11 là môi trường chẩn đoán, chưa thay cho dải phiên bản và toàn bộ dependency ghim của dự án.

Lệnh dùng cho lượt này: `python services/backend/tests/library/local_checks.py start-and-test`, cấu hình riêng tại `demo/private/local-db`. Bảng trên giữ nguyên kết quả lịch sử ngày 04/12. Cách vận hành bản ghép hiện tại ở [runbook](../../../../docs/demo-runbook-phuc.md).
