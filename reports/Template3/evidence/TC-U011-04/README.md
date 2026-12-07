# TC-U011-04 — Không tạo dở khi chọn ảnh của B

| Field | Specification |
|---|---|
| Test case | TC-U011-04 |
| Related Use case | U011 |
| Context | A đã đăng nhập; P thuộc A nhưng photoB thuộc B. |
| Input Data | [Fixture](../../../../demo/fixtures/conversations/tc-u011-04.json); UUID theo ids.json. |
| Expected Output | Từ chối ảnh không khả dụng; toàn giao dịch bị hủy, không lộ owner của ảnh. |
| Actual Output | Chưa chạy |
| Result | Chưa chạy |
| SHA đã chạy | Chưa chạy |
| Ngày chạy (UTC+7) | Chưa chạy |
| Profile / phụ thuộc | Dự kiến: DB test riêng; identity/ảnh/SearchPort/IntentParser giả, không gọi LLM thật. Chưa thực thi. |

## Test steps

1. Tạo DB/schema test biệt lập, áp dụng migration của nhóm và seed hai tài khoản/ảnh theo fixture. Giữ số album, liên kết, byte và quota trước chạy.
2. Nạp clock/UUID source cố định và các preset/fault adapter trong fixture vào app test chỉ gắn router module; không dùng endpoint để gây lỗi trên môi trường thật.
3. Gửi `POST /v1/albums` bằng phiên A, body theo fixture; kỳ vọng HTTP 404.
4. Đối chiếu trong DB/spy port: `newAlbumCount == 0`; `newAlbumPhotoCount == 0`; `photoBytesAfter == photoBytesBefore`.
5. Đối chiếu HTTP body với hợp đồng và oracle trong fixture; chụp kết quả đã che thông tin phiên. Ghi SHA, profile, ngày, Actual Output/Result sau khi chạy thực tế.

Không coi kiểm tra cấu trúc fixture hoặc pytest unit với fake là bằng chứng ca tích hợp DB/Android đã đạt.
