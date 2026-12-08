# TC-U011-05 — Gửi lại sau mất phản hồi

| Field | Specification |
|---|---|
| Test case | TC-U011-05 |
| Related Use case | U011 |
| Context | Ngắt kết nối sau DB commit; client đã giữ RAlbum trước lần gửi đầu. |
| Input Data | [Fixture](../../../../demo/fixtures/conversations/tc-u011-05.json); UUID theo ids.json. |
| Expected Output | Gửi lại cùng mã/đầu vào trả cùng A1; khác đầu vào trả 409; chỉ một album và hai liên kết. |
| Actual Output | Chưa chạy |
| Result | Chưa chạy |
| SHA đã chạy | Chưa chạy |
| Ngày chạy (UTC+7) | Chưa chạy |
| Profile / phụ thuộc | Dự kiến: DB test riêng; identity/ảnh/SearchPort/IntentParser giả, không gọi LLM thật. Chưa thực thi. |

## Test steps

1. Tạo DB/schema test biệt lập, áp dụng migration của nhóm và seed hai tài khoản/ảnh theo fixture. Giữ số album, liên kết, byte và quota trước chạy.
2. Nạp clock/UUID source cố định và các preset/fault adapter trong fixture vào app test chỉ gắn router module; không dùng endpoint để gây lỗi trên môi trường thật.
3. Tiêm lỗi `DROP_RESPONSE` tại `http.afterCommit` đúng 1 lần.
4. Gửi `POST /v1/albums` bằng phiên A, body theo fixture; kỳ vọng HTTP 201, mô phỏng mất phản hồi sau commit.
5. Gửi `POST /v1/albums` bằng phiên A, body theo fixture; kỳ vọng HTTP 201.
6. Gửi `POST /v1/albums` bằng phiên A, body theo fixture; kỳ vọng HTTP 409.
7. Đối chiếu trong DB/spy port: `newAlbumCount == 1`; `albumPhotoCount(A1) == 2`.
8. Đối chiếu HTTP body với hợp đồng và oracle trong fixture; chụp kết quả đã che thông tin phiên. Ghi SHA, profile, ngày, Actual Output/Result sau khi chạy thực tế.

Không coi kiểm tra cấu trúc fixture hoặc pytest unit với fake là bằng chứng ca tích hợp DB/Android đã đạt.
