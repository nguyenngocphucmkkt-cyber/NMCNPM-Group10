# Smoke hai tài khoản

Sau khi chủ module đã ghép auth, thư viện, worker và chat, chạy từ root bằng Python có httpx. Dùng tài khoản demo riêng, một ảnh mới có dòng chữ dễ nhận biết; script sẽ tạo ảnh và album thật trong tài khoản A.

~~~powershell
.\scripts\demo\smoke.ps1 -Profile live -BaseUrl https://TEN-MAY-DEMO/v1 -Image D:\demo\bien-bao.png -Ocr "HỘI AN"
~~~

Nhập email và mật khẩu A/B tại terminal. Kết quả in theo bước, mã thoát khác 0 khi sai. Trong profile test, truyền URL loopback của cả stack. Đổi URL bằng tham số, không ghi token vào log. Bước mô phỏng mất phản hồi bỏ kết quả lần xác nhận đầu và tra requestId trước khi phát lại. Cần diễn tập riêng trên Android với mạng bị ngắt thật.

Chờ Cương/Phúc/Quân khóa các DTO không thuộc search. Script đang dùng accessToken, /me.userId, status.items[].photoId, ba trạng thái worker, reply.proposalId/version và albums/{id}.photoIds. Đối chiếu với hợp đồng của owner trước buổi E2E. Chạy `python -m pytest tests/e2e -q` để kiểm chính script với HTTP giả lập, gồm ca cố tình trả 200 cho B. Kết quả đó chỉ đánh giá runner.
