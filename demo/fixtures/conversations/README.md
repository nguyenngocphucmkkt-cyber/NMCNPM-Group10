# Fixture Album và Hội thoại

Các file là **đặc tả đầu vào/kết quả mong đợi**, chưa phải bản ghi chạy hoặc fixture ảnh thật. Không có HTTP driver thực thi các scenario ở thời điểm soạn; driver tích hợp sẽ do test harness của nhóm nạp qua port. `mode=SPECIFICATION_ONLY`, Actual Output và Result luôn `Chưa chạy` cho đến khi có bằng chứng chạy.

`ids.json` giữ nguyên I/P/R1/R2/A1 và các ID đã dùng trong `contracts/examples/assistant/README.md`, bổ sung P2/P3, ảnh B, hai owner tổng hợp và các mã yêu cầu riêng. Mỗi file scenario chạy trên môi trường độc lập, nên có thể dùng lại các UUID giữa các file. R1 chỉ dành cho upload của Phúc, không dùng làm yêu cầu chat hoặc album.

`seed` mô tả hai tài khoản tổng hợp, quyền ảnh, clock giả và UUID source tiêm vào test. Đây không phải body API và không chứa token. `generatedIds` giúp chạy có thể tái hiện với A1/C1/V1 cố định; không buộc API sản phẩm sinh các ID đó. P2 trong U011-01 cần thêm biến thể metadata/OCR/embedding chưa xong để chứng minh album không phụ thuộc khả năng tìm ảnh. File không tạo bảng hay seed miền khác; harness/owner tương ứng cung cấp chúng.

Mỗi bước `http` có actor A/B lấy owner từ phiên, đường dẫn có `/v1`, body theo hợp đồng, `expect.httpStatus` là mã HTTP. `expect.fields` là phép so sánh một phần: tên trường được tìm trong DTO phù hợp, như `kind` tại `reply.kind`, `clarificationCount` tại `state.clarificationCount`, `proposalId/version` tại `proposal` với phản hồi chat hoặc trực tiếp với endpoint proposal. Khi một trường xuất hiện nhiều vị trí, phải so sánh đúng đối tượng đã nêu; driver cần ánh xạ tường minh, không tìm khóa tùy ý. `status` trong fields là trạng thái nghiệp vụ, tách khỏi HTTP. Error vẫn phải đủ `{code,message,retryable}`; oracle chỉ nêu code cần đối chiếu.

Các bước khác là giao thức của harness, không phải API:

- `stubIntent`: preset ý định cho adapter cố định, không phải JSON response bắt buộc của OpenAI; không gọi LLM thật.
- `stubSearch`: kết quả SearchPort cố định; caller dùng origin AGENT và permit chung.
- `fault`: tiêm lỗi vào adapter test. `DROP_RESPONSE` chỉ ngắt đường phản hồi sau khi giao dịch đã commit; không hủy giao dịch. `TRANSIENT_IO` xảy ra ở ảnh được chỉ định, đúng số lần cho trước.
- `clock`: đổi đồng hồ test để kiểm tra ranh giới hết hạn, không sleep thật.
- `concurrent`: dùng barrier, không gọi tuần tự rồi coi là test đồng thời.
- `assert`: bất biến cần đo trong DB hoặc spy port, không phải biểu thức đã được thực thi. Các ký hiệu P/A1/V1 được giải theo ids.json; V1 là mã đề xuất, số version được ghi riêng.

TC-U011-01…05 và TC-U018-01…05 khớp handoff §6. U017-CONDITIONS bổ sung hai lần hỏi/thẻ, điều kiện nối tiếp, origin và hạn mức chung. U018-EMPTY-EXPIRED-OWNER bổ sung rỗng, owner và mốc 30 phút. TC-U018-05 có cả gửi lại R2 và requestId mới cho cùng phiên bản đã thực hiện; còn cần test race hai requestId mới khi module triển khai giai đoạn 6.

Trước khi dùng làm bằng chứng T3, chạy lại với PostgreSQL test riêng và router module, ghi SHA/profile/chế độ phụ thuộc. Các test kiểm cấu trúc không chứng minh giao dịch DB, retry hoặc race đã đạt. Không ghi Passed vào evidence từ các JSON này.
