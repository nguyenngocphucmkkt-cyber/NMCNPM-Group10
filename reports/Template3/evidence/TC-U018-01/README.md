# TC-U018-01 — Xác nhận phiên bản hiện hành

| Field | Specification |
|---|---|
| Test case | TC-U018-01 |
| Related Use case | U018 |
| Context | SearchPort/IntentParser cố định; ảnh P/P2 thuộc A; đề xuất còn hạn. |
| Input Data | [Fixture](../../../../demo/fixtures/conversations/tc-u018-01.json); UUID theo ids.json. |
| Expected Output | Trước confirm chưa có album; sau confirm đúng A1 và ảnh đã duyệt. |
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
10. Gửi `POST /v1/proposals/00000000-0000-4000-8000-000000000007/confirm` bằng phiên A, body theo fixture; kỳ vọng HTTP 200.
11. Gửi `GET /v1/albums/00000000-0000-4000-8000-000000000005` bằng phiên A, body theo fixture; kỳ vọng HTTP 200.
12. Đối chiếu trong DB/spy port: `newAlbumCount == 1`; `officialRequestCount(V1,1) == 1`; `albumPhotoCount(A1) == 2`.
13. Đối chiếu HTTP body với hợp đồng và oracle trong fixture; chụp kết quả đã che thông tin phiên. Ghi SHA, profile, ngày, Actual Output/Result sau khi chạy thực tế.

Không coi kiểm tra cấu trúc fixture hoặc pytest unit với fake là bằng chứng ca tích hợp DB/Android đã đạt.
