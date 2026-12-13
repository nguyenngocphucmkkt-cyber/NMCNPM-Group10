# Ví dụ Tác nhân v1

Mỗi endpoint có file `.success.json` và `.error.json` là body phản hồi; endpoint ghi có `.request.json`. Các file là ví dụ hợp đồng độc lập, chưa phải fixture hội thoại hoặc bằng chứng chạy nghiệp vụ. Đặc biệt `editProposal` và `cancelProposal` minh họa hai nhánh thay thế từ phiên bản 1; không gửi cancel V1 sau khi đã sửa thành V2.

| Ký hiệu | UUID |
|---|---|
| I, mục upload | `00000000-0000-4000-8000-000000000001` |
| P, ảnh | `00000000-0000-4000-8000-000000000002` |
| R1, yêu cầu upload, để dành cho fixture liên module | `00000000-0000-4000-8000-000000000003` |
| R2, yêu cầu xác nhận chính thức | `00000000-0000-4000-8000-000000000004` |
| A1, album | `00000000-0000-4000-8000-000000000005` |
| C1, hội thoại | `00000000-0000-4000-8000-000000000006` |
| V1, đề xuất | `00000000-0000-4000-8000-000000000007` |
| M1/M2, tin nhắn | `00000000-0000-4000-8000-000000000008` / `00000000-0000-4000-8000-000000000009` |
| Yêu cầu tạo hội thoại | `00000000-0000-4000-8000-000000000010` |
| Yêu cầu gửi tin | `00000000-0000-4000-8000-000000000011` |
| Yêu cầu bổ sung điều kiện | `00000000-0000-4000-8000-000000000012` |
| Yêu cầu tạo album trực tiếp | `00000000-0000-4000-8000-000000000013` |
| Yêu cầu sửa / hủy đề xuất | `00000000-0000-4000-8000-000000000014` / `00000000-0000-4000-8000-000000000015` |

Retry có path và body requestId đều là R2 gốc, tiếp tục cùng A1. Tra trạng thái dùng `GET /v1/requests/R2` do Cương cung cấp. Gửi lại confirm chỉ tra kết quả, không tự chạy phần lỗi. Snapshot đề xuất trong tin nhắn phải giữ đúng bản đã hiển thị.
