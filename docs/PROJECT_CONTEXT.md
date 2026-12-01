# Bối cảnh dự án

Tài liệu tóm tắt bối cảnh để thành viên và AI Agent nắm nhanh dự án. Nội dung chi tiết nằm trong các báo cáo; khi có khác biệt, báo cáo mới nhất đã được leader Đông Quân duyệt là căn cứ. Agent chuẩn bị đề xuất hoàn chỉnh để leader đánh giá; không chờ biểu quyết của các thành viên.

## 1. Thông tin môn học

- Môn học: Nhập môn Công nghệ phần mềm – Nhóm 10.
- Giai đoạn hiện tại: **Template3 – Kiểm thử và demo**. Phân công và kế hoạch ở [TEMPLATE3-HANDOFF.md](TEMPLATE3-HANDOFF.md).
- Mẫu Template của môn và bài tham khảo khóa trước: [course/](course/README.md).
- Tên đề tài: **Hệ thống lưu trữ hình ảnh tích hợp tác nhân thông minh phục vụ truy vấn dữ liệu**.

## 2. Bài toán và phạm vi

Ứng dụng Android cho cá nhân lưu trữ ảnh trên đám mây và tìm lại ảnh bằng mô tả ngôn ngữ tự nhiên. Mỗi tài khoản có thư viện, album và hạn mức dung lượng riêng; chỉ được truy cập dữ liệu của chính mình.

Bốn nhóm chức năng (đặc tả đầy đủ trong [Template1](../reports/Template1/Template1-PhanTich.md)):

1. **Tài khoản và quyền truy cập:** đăng ký, đăng nhập, khôi phục mật khẩu, đăng xuất, quản lý hồ sơ.
2. **Lưu trữ và quản lý thư viện:** tải ảnh lên, xem ảnh và thông tin, đổi tên, xóa ảnh, quản lý album, xem dung lượng.
3. **Truy vấn hình ảnh:** tìm ảnh theo nội dung mô tả, kết hợp điều kiện thời gian, địa điểm; quản lý lịch sử tìm kiếm.
4. **Tác nhân thông minh:** hội thoại nhiều lượt để tìm ảnh và quản lý ảnh, album. Mọi thao tác làm thay đổi dữ liệu phải được người dùng xác nhận trước khi thực hiện.

Miền truy vấn được giới hạn ở hai nhu cầu: tìm ảnh đời thường theo sự vật, hoạt động trong ảnh và tìm ảnh du lịch, cảnh vật.

Ngoài phạm vi: chỉnh sửa nội dung ảnh (cắt, ghép, bộ lọc), thanh toán trực tuyến cho gói dung lượng, ứng dụng iOS hoặc web.

## 3. Kiến trúc định hướng

Theo [Template0](../reports/Template0/Template0-ProjectProposal.md) và Template1: kiến trúc phân lớp kết hợp Client–Server.

- **Ứng dụng Android:** giao diện, kiểm tra dữ liệu đầu vào cơ bản; không giữ khóa bí mật.
- **Backend:** API theo nhóm chức năng, xác thực, phân quyền và quy tắc nghiệp vụ.
- **Tác nhân thông minh:** diễn giải yêu cầu và chỉ gọi các chức năng Backend được cấp phép, không truy cập trực tiếp cơ sở dữ liệu hay kho ảnh.
- **Lưu trữ:** kho lưu trữ đối tượng cho tệp ảnh và cơ sở dữ liệu cho tài khoản, siêu dữ liệu, album; vector tìm kiếm ngữ nghĩa lưu ngay trong cơ sở dữ liệu (pgvector).

Template1 đã chốt công nghệ cho lưu trữ, cơ sở dữ liệu, xử lý ảnh và tìm kiếm (Supabase, PostgreSQL với pgvector và PostGIS, PE-Core-L14-336, PaddleOCR). Template1 chọn opus-mt-vi-en để dịch; phương án triển khai Template2 ở PR #22 dùng LlmGateway cho cả hội thoại và dịch mô tả, được ánh xạ vào lớp tại §3.2.13. API và Worker dùng ModelServiceClient gọi dịch vụ PE-Core riêng, không nạp trọng số tại từng tiến trình. Các lựa chọn triển khai và model vẫn cần kiểm chứng; chi tiết xem [DECISIONS.md](DECISIONS.md).

## 4. Yêu cầu môn học

- Dùng Jira để lập kế hoạch, phân công, theo dõi tiến độ; dùng Git cho mã nguồn và báo cáo.
- Mọi thành viên tham gia phân tích, thiết kế, cài đặt, kiểm thử và viết tài liệu; giữ bằng chứng đóng góp qua Git, Jira và sản phẩm bàn giao.
- Báo cáo soạn bằng Markdown và xuất sang PDF hoặc HTML.
- Chuẩn bị tài liệu sử dụng AI và báo cáo lịch sử commit ở cả Markdown và PDF/HTML; tuân theo AI Usage Guideline của môn học.
- Nộp file `GroupID.zip`, không nộp link Drive.
- Giảng viên khuyến nghị tập trung vào dưới năm nhóm chức năng chính.

## 5. Mốc nộp bài

Hạn nộp là **00:00 sáng Chủ nhật, 2 tuần một lần (UTC+7)**.

| Template | Nội dung | Hạn nộp |
|---|---|---|
| 0 | Project Proposal | 00:00 01/11/2026 |
| 1 | Phân tích yêu cầu | 00:00 15/11/2026 |
| 2 | Thiết kế | 00:00 29/11/2026 |
| 3 | Kiểm thử và demo | 00:00 13/12/2026 |

## 6. Ghi chú lịch sử

- Ý tưởng ban đầu lấy cảm hứng từ Google Photos, gồm cả gói thuê bao Free/Plus/Pro do giảng viên gợi ý.
- Giảng viên từng gợi ý hướng bài toán sang bộ sưu tập ảnh sự kiện lớn (thi đấu thể thao, đua xe đạp, gameshow). Nhóm đã chọn phạm vi thư viện ảnh cá nhân như mục 2.
