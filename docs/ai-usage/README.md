# Nhật ký sử dụng AI

> Đã đóng sau Template3 theo yêu cầu ngày 13/12/2026. Không ghi thêm prompt cho
> giai đoạn chuẩn bị presentation; giữ nguyên các bản ghi lịch sử. Quy định hiện
> hành nằm trong [AGENTS.md](../../AGENTS.md).

Đây là nơi quản lý nhật ký và hướng dẫn chuẩn bị hồ sơ sử dụng AI theo [AGENTS.md](../../AGENTS.md). Mọi prompt đều phải được ghi nhận. Quy ước nội bộ phục vụ theo dõi và review; cần đối chiếu AI Usage Guideline chính thức trước khi nộp bài.

| Mã | Giai đoạn | Nhật ký |
|---|---|---|
| T00 | Template0 – Project Proposal | [AI-Usage-T00.md](AI-Usage-T00.md) |
| T01 | Template1 – Phân tích yêu cầu | [AI-Usage-T01.md](AI-Usage-T01.md) |
| T02 | Template2 – Thiết kế | [AI-Usage-T02.md](AI-Usage-T02.md) |
| T03 | Template3 – Kiểm thử và demo | [AI-Usage-T03.md](AI-Usage-T03.md) |

- [AI-Usage-T0x.md](AI-Usage-T0x.md): mẫu để tạo nhật ký mới; thay `x` bằng số Template, không ghi log vào file mẫu.
- Mỗi file chia theo tuần; `W01` bắt đầu 19/10/2026, tuần từ thứ Hai đến Chủ nhật, múi giờ UTC+7. Số tuần đếm liên tục qua các Template.
- Mỗi prompt có ID và thời điểm ghi nhận thực tế. Các lần gọi công cụ và cập nhật log của cùng prompt không sinh thêm ID.
- Cột **Mục đích sử dụng AI** ghi khái quát AI hỗ trợ việc gì, thường một câu và tối đa hai câu ngắn. Không liệt kê thao tác hay kiểm tra chi tiết; xem quy định đầy đủ trong [AGENTS.md](../../AGENTS.md).
- Có thể bổ sung prompt mới vào bản ghi gần nhất nếu liên tiếp và cùng mục đích cụ thể, thành viên, Template và tuần; giữ đủ ID và timestamp theo cùng thứ tự, phân cách bằng `<br>`, giữ ý nghĩa các mục đích đã ghi nhận. Chỉ bổ sung mô tả nếu có ý mới, không chép nguyên văn prompt.
- Khác mục đích phải tách dòng. Không tự gộp hồi cứu nhiều dòng lịch sử thành một dòng; không bỏ sót prompt khi gộp.
- Với công việc chung, dùng Template đang xử lý trong phiên; nếu chưa có, dùng Template có bản ghi thực tế gần nhất và ghi rõ đây là công việc chung. Không tự chuyển giai đoạn theo hạn nộp.
- Không tạo trang dẫn hoặc bản sao nhật ký trong `reports/`.

## Chuẩn bị hồ sơ nộp bài

Đối chiếu AI Usage Guideline chính thức của môn học trước khi nộp. Rà soát nhật ký của các Template liên quan, bổ sung thông tin hoặc bằng chứng theo yêu cầu thực tế của giảng viên và xuất Markdown sang PDF/HTML theo quy định môn học.

Nếu lập bản tổng hợp để nộp, ghi rõ file nguồn, khoảng thời gian và ngày tổng hợp. Không coi các dòng lịch sử chưa xác minh hoặc nội dung chờ review là kết quả đã được chấp thuận.

## Ghi chú lưu trữ

- Hướng dẫn hiện hành nằm trong `AGENTS.md`. Những tên file hoặc quy tắc cũ xuất hiện trong các dòng nhật ký chỉ mô tả lịch sử tại thời điểm ghi nhận.
- Các dòng W01–W02 của T00 là dữ liệu kế thừa chưa đối chiếu hội thoại gốc; giữ nguyên khi tổ chức lại.
- Hồ sơ local `SE/Doc/agents/AI-Usage-W02.md` được giữ ngoài repository, không có trong bản clone và không phải nơi ghi log mới. Không tự chuyển dữ liệu hồi cứu hoặc timestamp mô phỏng trong hồ sơ này thành dữ liệu đã xác minh.
