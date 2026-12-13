# Trợ lý ảnh

Giai đoạn presentation: chọn ảnh trực tiếp từ kết quả chat và gửi lựa chọn hiện tại
cùng tin nhắn. Hiển thị bộ lọc đang áp dụng và gợi ý từ `suggestedMessages` của server.
`recovery` bật nút thử lại chat ERROR đã hoàn tất với ID mới; mất phản hồi vẫn gửi lại
cùng ID. Lỗi chat giữ bản nháp nếu pendingProposalId còn khớp. Response cũ không có
hai trường bổ sung vẫn được chấp nhận. Thiết kế tại `docs/PRESENTATION-HARNESS.md`.

Tin đầu tạo hội thoại, sau đó gửi từng lượt tuần tự. UI hiện bubble người dùng/trợ lý, ảnh theo thứ tự đánh số, kết quả một phần, câu hỏi làm rõ, thẻ điều kiện và lựa chọn đồng ý dùng kết quả một phần. Thẻ gửi điều kiện theo tác vụ tới `conversations/{id}/conditions`; ô trống gửi null để xóa điều kiện cũ.

Đề xuất hiện tên album, danh sách ảnh, phiên bản và hạn dùng; cho sửa tên, bỏ chọn ảnh, lưu PATCH kèm expectedVersion, hủy hoặc xác nhận. Sửa xong phải duyệt phiên bản mới trước khi confirm. Chưa xác nhận thì không tạo album. Kết quả thực thi có tiến độ, lỗi từng ảnh, retry phần được phép và mở album.

ViewModel giữ nguyên action/body/requestId khi mất mạng hoặc rotation. Confirm mất phản hồi tra `GET requests/{id}` trước; 404 mới phát lại cùng body. Retry dùng requestId thực thi gốc ở cả path và body. Màn hiển thị mới poll trạng thái RUNNING; đổi tài khoản hủy ViewModelStore cũ.

Test MockWebServer cho gửi lại, confirm timeout/phục hồi, PATCH/conditions, retry mã gốc và chuyển tài khoản. E2E thật nằm ở `PhotoAppE2eTest`, được chặn bằng `e2e=1`. Chưa chạy các test trong sandbox.

UI dùng ô nhập và nút gửi icon cùng hàng, gợi ý bấm được khi trống và tự cuộn đến nội dung mới. Thumbnail có số thứ tự, checkbox đề xuất nằm ở góc ảnh. App bar có “Cuộc trò chuyện mới”; chỉ cho đặt lại khi không còn xử lý/request chưa rõ kết quả, hội thoại mới được tạo ở tin đầu. Không đổi confirm/retry hay requestId của thao tác đang chờ. Lượt UI này chưa chạy lại test.
