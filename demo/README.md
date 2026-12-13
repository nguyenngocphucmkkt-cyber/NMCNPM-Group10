# Dữ liệu demo và kiểm thử

Dữ liệu dùng chung cho test Android, API, E2E và 25 test case của [Template3](../docs/TEMPLATE3-HANDOFF.md#6-bảo-đảm-đủ-nội-dung-kiểm-thử-template3).

| Thư mục | Nội dung | Chủ |
|---|---|---|
| `fixtures/accounts/` | Hai tài khoản tổng hợp A và B | Cương |
| `fixtures/images/` | 20–30 ảnh nhỏ kèm `manifest` ghi mã ảnh, nguồn, giấy phép, OCR/GPS/ngày tham chiếu | Phúc |
| `fixtures/queries/` | Ít nhất 10 truy vấn có danh sách ID kỳ vọng, gồm truy vấn không có kết quả; vector ghi trước có ghi checkpoint/revision | Huy |
| `fixtures/conversations/` | Kịch bản hội thoại và đề xuất cố định | Quân |

## Quy ước

- Chỉ dùng ảnh có quyền sử dụng và ghi nguồn. Không đưa ảnh cá nhân, ảnh có khuôn mặt người thật chưa đồng ý hay dữ liệu thật của thành viên vào Git.
- Ghi nhãn tham chiếu trước khi chạy truy vấn, không sửa nhãn theo kết quả.
- Dữ liệu riêng trên máy demo để trong `demo/private/`, thư mục này bị Git bỏ qua.
