# TC-U018-05 — Mất phản hồi và confirm đồng thời

| Field | Specification |
|---|---|
| Test case | TC-U018-05 |
| Related Use case | U018 |
| Context | Ngắt mạng sau commit confirm R2; kết nối lại bằng mã cũ; hai client gửi cùng phiên bản. |
| Input Data | [Fixture](../../../../demo/fixtures/conversations/tc-u018-05.json); UUID theo ids.json. |
| Expected Output | GET và mọi lần confirm trả cùng R2/A1; chỉ một yêu cầu chính thức và một album. |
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
10. Tiêm lỗi `DROP_RESPONSE` tại `http.afterCommit` đúng 1 lần.
11. Gửi `POST /v1/proposals/00000000-0000-4000-8000-000000000007/confirm` bằng phiên A, body theo fixture; kỳ vọng HTTP 200, mô phỏng mất phản hồi sau commit.
12. Gửi `GET /v1/requests/00000000-0000-4000-8000-000000000004` bằng phiên A, body theo fixture; kỳ vọng HTTP 200.
13. Dùng barrier gửi hai confirm đồng thời; đợi cả hai kết thúc rồi kiểm tra cùng requestId chính thức/resultRef.
14. Đối chiếu trong DB/spy port: `newAlbumCount == 1`; `officialRequestCount(V1,1) == 1`; `albumPhotoCount(A1) == 2`; `linkCount(A1,P) == 1`; `linkCount(A1,P2) == 1`.
15. Đối chiếu HTTP body với hợp đồng và oracle trong fixture; chụp kết quả đã che thông tin phiên. Ghi SHA, profile, ngày, Actual Output/Result sau khi chạy thực tế.

Không coi kiểm tra cấu trúc fixture hoặc pytest unit với fake là bằng chứng ca tích hợp DB/Android đã đạt.
