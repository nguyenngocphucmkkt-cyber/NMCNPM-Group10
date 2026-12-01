# TC-U018-04 — Lỗi một ảnh và thử lại cùng album

| Field | Specification |
|---|---|
| Test case | TC-U018-04 |
| Related Use case | U018 |
| Context | Gây lỗi I/O tạm thời đúng một lần khi liên kết P2, sau khi A1/resultRef đã commit. |
| Input Data | [Fixture](../../../../demo/fixtures/conversations/tc-u018-04.json); UUID theo ids.json. |
| Expected Output | PARTIAL giữ P; gửi lại confirm không tự retry; nút Thử lại thêm P2 vào đúng A1. |
| Actual Output | Chưa chạy |
| Result | Chưa chạy |
| SHA đã chạy | Chưa chạy |
| Ngày chạy (UTC+7) | Chưa chạy |
| Profile / phụ thuộc | Dự kiến: DB test riêng; identity/ảnh/SearchPort/IntentParser giả, không gọi LLM thật. Chưa thực thi. |

## Test steps

1. Tạo DB/schema test biệt lập, áp dụng migration của nhóm và seed hai tài khoản/ảnh theo fixture. Giữ số album, liên kết, byte và quota trước chạy.
2. Nạp clock/UUID source cố định và các preset/fault adapter trong fixture vào app test chỉ gắn router module; không dùng endpoint để gây lỗi trên môi trường thật.
3. Gửi `POST /v1/conversations` bằng phiên A, body theo fixture; kỳ vọng HTTP 201.
4. Nạp adapter `stubIntent` theo fixture; đây là cấu hình test, không phải API sản phẩm.
5. Nạp adapter `stubSearch` theo fixture; đây là cấu hình test, không phải API sản phẩm.
6. Gửi `POST /v1/conversations/00000000-0000-4000-8000-000000000006/messages` bằng phiên A, body theo fixture; kỳ vọng HTTP 200.
7. Nạp adapter `stubIntent` theo fixture; đây là cấu hình test, không phải API sản phẩm.
8. Gửi `POST /v1/conversations/00000000-0000-4000-8000-000000000006/messages` bằng phiên A, body theo fixture; kỳ vọng HTTP 200.
9. Đối chiếu trong DB/spy port: `newAlbumCount == 0`; `proposal.version == 1`; `proposal.photoIds == [P,P2]`.
10. Tiêm lỗi `TRANSIENT_IO` tại `album.linkPhoto` đúng 1 lần.
11. Gửi `POST /v1/proposals/00000000-0000-4000-8000-000000000007/confirm` bằng phiên A, body theo fixture; kỳ vọng HTTP 200.
12. Gửi `POST /v1/proposals/00000000-0000-4000-8000-000000000007/confirm` bằng phiên A, body theo fixture; kỳ vọng HTTP 200.
13. Đối chiếu trong DB/spy port: `albumPhotoIds(A1) == [P]`; `newAlbumCount == 1`.
14. Gửi `POST /v1/assistant/requests/00000000-0000-4000-8000-000000000004/retry` bằng phiên A, body theo fixture; kỳ vọng HTTP 200.
15. Đối chiếu trong DB/spy port: `newAlbumCount == 1`; `albumPhotoCount(A1) == 2`; `linkCount(A1,P) == 1`; `linkCount(A1,P2) == 1`; `attemptCount(P) == 1`; `attemptCount(P2) == 2`.
16. Đối chiếu HTTP body với hợp đồng và oracle trong fixture; chụp kết quả đã che thông tin phiên. Ghi SHA, profile, ngày, Actual Output/Result sau khi chạy thực tế.

Không coi kiểm tra cấu trúc fixture hoặc pytest unit với fake là bằng chứng ca tích hợp DB/Android đã đạt.
