# TC-U011-01 — Tạo album có ảnh thuộc A

| Field | Specification |
|---|---|
| Test case | TC-U011-01 |
| Related Use case | U011 |
| Context | A đã đăng nhập; P/P2 thuộc A. P2 có thể chưa phân tích thành công. |
| Input Data | [Fixture](../../../../demo/fixtures/conversations/tc-u011-01.json); UUID theo ids.json. |
| Expected Output | Tên được trim thành Du lịch; đúng hai liên kết; ảnh gốc và quota giữ nguyên. |
| Actual Output | Chưa chạy |
| Result | Chưa chạy |
| SHA đã chạy | Chưa chạy |
| Ngày chạy (UTC+7) | Chưa chạy |
| Profile / phụ thuộc | Dự kiến: DB test riêng; identity/ảnh/SearchPort/IntentParser giả, không gọi LLM thật. Chưa thực thi. |

## Test steps

1. Tạo DB/schema test biệt lập, áp dụng migration của nhóm và seed hai tài khoản/ảnh theo fixture. Giữ số album, liên kết, byte và quota trước chạy.
2. Nạp clock/UUID source cố định và các preset/fault adapter trong fixture vào app test chỉ gắn router module; không dùng endpoint để gây lỗi trên môi trường thật.
3. Gửi `POST /v1/albums` bằng phiên A, body theo fixture; kỳ vọng HTTP 201.
4. Gửi `GET /v1/albums/00000000-0000-4000-8000-000000000005` bằng phiên A, body theo fixture; kỳ vọng HTTP 200.
5. Đối chiếu trong DB/spy port: `newAlbumCount == 1`; `albumPhotoCount(A1) == 2`; `photoBytesAfter == photoBytesBefore`; `quotaAfter == quotaBefore`.
6. Đối chiếu HTTP body với hợp đồng và oracle trong fixture; chụp kết quả đã che thông tin phiên. Ghi SHA, profile, ngày, Actual Output/Result sau khi chạy thực tế.

Không coi kiểm tra cấu trúc fixture hoặc pytest unit với fake là bằng chứng ca tích hợp DB/Android đã đạt.
