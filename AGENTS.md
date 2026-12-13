# Hướng dẫn làm việc cho AI Agent

## Giai đoạn hiện tại: Preparation for Presentation

Theo yêu cầu người dùng ngày 13/12/2026, Template3 đã kết thúc. Công việc tiếp theo
là cải thiện ứng dụng, chuẩn bị GitHub chính thức và presentation. **Không ghi thêm
nhật ký AI, không tạo hoặc sửa các Template/bằng chứng nộp bài**, trừ khi người dùng
yêu cầu rõ. Quy định này thay thế yêu cầu ghi log ở các mục lịch sử bên dưới.
Giữ nguyên nhật ký cũ. Xem [harness cho presentation](docs/PRESENTATION-HARNESS.md).

## 1. Phạm vi và nguyên tắc

Áp dụng cho mọi phiên làm việc của AI Agent với repository `NMCNPM-Group10`, bao gồm hỏi đáp, phân tích, review, chỉnh sửa tài liệu và mã nguồn.

- Đọc tài liệu liên quan trước khi sửa; thực hiện công việc trong phạm vi người dùng yêu cầu.
- Giữ nguyên thay đổi sẵn có của người dùng và thành viên khác. Không tự commit, push hoặc merge khi chưa được yêu cầu.
- Viết rõ ràng; mã nguồn phải dễ đọc, dễ debug. Chỉ thêm chú thích khi cần giải thích ý nghĩa, đầu vào, đầu ra hoặc quyết định khó hiểu.
- Kiểm tra kết quả phù hợp với công việc; nêu rõ phần chưa kiểm tra hoặc chưa hoàn tất. Thành viên vẫn có trách nhiệm hiểu và review kết quả AI.

## 2. Tài liệu cần đọc

Đầu phiên, đọc file này và [chỉ mục nhật ký](docs/ai-usage/README.md). Tùy công việc, đọc thêm:

- [README.md](README.md): tổng quan và cấu trúc repository.
- [CONTRIBUTING.md](CONTRIBUTING.md): quy ước Git, đóng góp và review.
- [docs/PROJECT_CONTEXT.md](docs/PROJECT_CONTEXT.md) và [docs/DECISIONS.md](docs/DECISIONS.md): bối cảnh và các quyết định của nhóm.
- [docs/TEMPLATE3-HANDOFF.md](docs/TEMPLATE3-HANDOFF.md) và README của thư mục đang sửa khi làm mã nguồn hoặc kiểm thử Template3: phân công, hợp đồng, chủ sở hữu file.
- Báo cáo, [mẫu Template của môn](docs/course/README.md) và các file trực tiếp liên quan đến yêu cầu.

`AGENTS.md` tại gốc repository là nguồn hướng dẫn làm việc duy nhất. Quy ước ghi log phải thống nhất giữa file này, chỉ mục và mẫu nhật ký; không duy trì bản hướng dẫn trùng lặp.

## 3. Bắt buộc ghi log cho mỗi prompt

**Mọi prompt người dùng mà agent xử lý đều phải được ghi nhận trong `docs/ai-usage/AI-Usage-T0x.md` tương ứng. Không chờ người dùng nhắc ghi log.** Nhật ký ghi ngắn gọn mục đích sử dụng AI ở mức khái quát; có thể gộp các prompt liên tiếp cùng mục đích theo quy tắc dưới đây.

- Ghi cả prompt hỏi đáp, giải thích, lập kế hoạch, review, sửa lỗi, yêu cầu bổ sung hoặc xác nhận, kể cả khi không sửa file dự án.
- Ghi cả yêu cầu chưa hoàn tất, bị dừng hoặc không thực hiện được; mô tả đúng trạng thái và lý do.
- Một prompt gồm nhiều đầu việc có thể ghi trong một bản ghi. Chỉ gộp các prompt liên tiếp nếu cùng mục đích cụ thể, thành viên, Template và tuần; cùng chủ đề nhưng khác mục đích phải tách dòng.
- Khi gộp, bổ sung prompt mới vào bản ghi gần nhất đủ điều kiện, giữ đủ ID, mốc thời gian và ý nghĩa các mục đích đã ghi nhận; chỉ bổ sung mô tả nếu có ý mới. Không chép nguyên văn prompt hoặc tự gộp hồi cứu nhiều dòng lịch sử thành một dòng.
- Không tạo bản ghi riêng cho từng tool call, suy luận nội bộ, thông báo tiến độ hoặc thao tác cập nhật chính nhật ký.
- Khi tiếp tục cùng một prompt sau gián đoạn, cập nhật bản ghi đang có; không tạo bản ghi trùng.

### Trình tự thực hiện

1. Đọc chỉ mục để chọn Template, đọc nhật ký hiện có và xác định thành viên.
2. Sau khi có quyền ghi, tạo bản ghi hoặc bổ sung prompt vào bản ghi gần nhất đủ điều kiện gộp trước khi làm công việc chính. Cấp ID mới cho từng prompt, dùng thời điểm ghi nhận thực tế và đánh dấu phần mới `Đang xử lý`; giữ thông tin của các prompt trước.
3. Thực hiện công việc và kiểm tra kết quả.
4. Trước phản hồi cuối, cập nhật chính bản ghi đó bằng một câu khái quát về mục đích sử dụng AI và bỏ nhãn `Đang xử lý` khi đã thực hiện xong. Chỉ thêm trạng thái nếu công việc chưa hoàn tất, bị dừng hoặc cần ghi rõ đang chờ review. Kết quả và cách kiểm tra chi tiết trình bày trong phản hồi hoặc PR khi cần, không bắt buộc đưa vào log; không tự coi kết quả là đã được chấp thuận.
5. Đọc lại log, kiểm tra đủ bản ghi cho từng prompt đã xử lý, đúng Template/tuần và không mất lịch sử. Chỉ báo đã ghi log khi ghi file thành công.

Nếu không ghi được do thiếu quyền, lỗi công cụ hoặc môi trường chỉ đọc, nêu rõ trong phản hồi và cung cấp dòng log cần bổ sung. Không báo hoàn tất yêu cầu ghi log khi file chưa cập nhật; ghi bù khi có thể và chú thích thời điểm ghi bù.

## 4. Tổ chức nhật ký

### Theo Template

`T0x` là mã giai đoạn/Template, không phải số tuần:

| File trong `docs/ai-usage/` | Giai đoạn |
|---|---|
| `AI-Usage-T00.md` | Template0 – Project Proposal |
| `AI-Usage-T01.md` | Template1 – Phân tích yêu cầu |
| `AI-Usage-T02.md` | Template2 – Thiết kế |
| `AI-Usage-T03.md` | Template3 – Kiểm thử và demo |

- Ưu tiên Template người dùng chỉ định, sau đó là báo cáo chính của prompt. Với công việc chung, dùng Template đang xử lý trong phiên; nếu chưa có, dùng Template có bản ghi thực tế gần nhất và ghi rõ đây là công việc chung.
- Một prompt liên quan nhiều Template chỉ ghi một lần vào Template chính, liệt kê đầy đủ các file liên quan.
- Không tự chuyển Template chỉ vì đã qua hạn nộp. Khi người dùng xác nhận chuyển giai đoạn, dùng Template mới cho các công việc chung tiếp theo trong phiên.
- Chỉ tạo file khi có bản ghi thực tế đầu tiên, dựa trên [AI-Usage-T0x.md](docs/ai-usage/AI-Usage-T0x.md). File có chữ `x` là mẫu, không ghi dữ liệu thực tế vào đó.
- Nhật ký và hướng dẫn chuẩn bị hồ sơ sử dụng AI chỉ quản lý tại [docs/ai-usage/](docs/ai-usage/README.md). Không tạo thêm trang dẫn hoặc bản sao nhật ký trong `reports/`.

### Theo tuần và múi giờ

- Dùng `Asia/Ho_Chi_Minh` (UTC+7), định dạng `DD/MM/YYYY HH:mm:ss`.
- Tuần từ thứ Hai đến Chủ nhật; `W01` là 19/10/2026–25/10/2026, `W02` là 26/10/2026–01/11/2026, `W03` là 02/11/2026–08/11/2026.
- Số tuần = `1 + floor((ngày ghi nhận tại UTC+7 - 19/10/2026) / 7 ngày)`; đếm liên tục, không đặt lại khi đổi Template hoặc năm.
- Mỗi tuần là một mục `Wxx`. Bản ghi thuộc tuần của thời điểm ghi nhận ban đầu; khi xử lý qua tuần mới vẫn cập nhật cùng bản ghi.

## 5. Nội dung và bảo toàn bản ghi

| Cột | Quy ước |
|---|---|
| ID prompt | Dạng `T00-20261103-001`: mã Template, ngày ghi nhận và số thứ tự chưa tồn tại trong file. Nếu gộp, liệt kê đủ từng ID, phân cách bằng `<br>`. |
| Timestamp (UTC+7) | Thời điểm ghi nhận thực tế. Giữ nguyên khi cập nhật kết quả; nếu gộp, thêm timestamp cho từng ID theo cùng thứ tự, phân cách bằng `<br>`. Nếu cần, ghi thời điểm hoàn tất trong phần mô tả. |
| Đường dẫn file liên quan | Tính từ gốc repository, đặt trong backtick; nhiều file phân cách bằng `<br>`. Nếu chỉ hỏi đáp, ghi `Không sửa file` và tài liệu tham chiếu nếu có. |
| Thành viên | Xác định theo mục 6. |
| Mục đích sử dụng AI | Thường một câu, tối đa hai câu ngắn: nêu AI hỗ trợ việc gì ở mức khái quát. Ví dụ: “Hỗ trợ tạo mẫu Markdown cho báo cáo phân tích yêu cầu.” Không kể lại prompt, liệt kê thao tác, cấu trúc tài liệu, lệnh kiểm tra hoặc toàn bộ kết quả. Chỉ thêm trạng thái khi cần làm rõ công việc chưa hoàn tất hoặc đang chờ review. |

- Giữ mỗi bản ghi trên một dòng bảng Markdown; dùng `<br>` khi cần và escape ký tự `\|` trong ô.
- Chỉ ghi tóm tắt cần thiết; không chép secrets, token, mật khẩu hoặc dữ liệu nhạy cảm từ prompt vào log.
- Chỉ gộp khi đủ điều kiện tại mục 3; không bỏ sót prompt hoặc làm mất thông tin truy vết. Không bịa thời gian, người thực hiện, kết quả kiểm tra hoặc lịch sử hội thoại.
- Giữ nguyên các bảng lịch sử bốn cột. Dùng bảng năm cột cho mục tuần mới; nếu bổ sung vào tuần cũ, thêm bảng năm cột dưới nhãn `Bản ghi theo quy ước mới`.
- Sau khi kết thúc prompt, không xóa hoặc sửa lịch sử để làm thay đổi sự kiện. Khi người dùng yêu cầu rút gọn cách diễn đạt, có thể sửa mô tả nhưng phải giữ nguyên ID, timestamp, thành viên và ý nghĩa sự việc. Khi cần đính chính sự kiện, thêm bản ghi nêu ID hoặc timestamp được đính chính và lý do.
- Trước khi ghi, đọc lại file để tránh ghi đè bản ghi vừa được người khác thêm. Khi giải quyết conflict phải giữ đủ bản ghi của các bên.

## 6. Xác định thành viên

Ưu tiên tên người dùng xác nhận trong phiên. Nếu chưa có, lấy `git config user.name` trong repository và đối chiếu bảng sau, không phân biệt hoa/thường:

| Git Username | Tên thành viên |
|---|---|
| DongQuanz | Đông Quân |
| nguyenngocphucmkkt-cyber | Ngọc Phúc |
| thanhhuy0217 | Thanh Huy |
| meoden2k | Xuân Cương |

Git username chỉ là căn cứ quy đổi cấu hình local, không phải bằng chứng người đã thực hiện công việc. Nếu không khớp, ghi `Chưa xác định (git: <user.name>)`; nếu không có cấu hình, ghi `Chưa xác định`. Không đoán tên hoặc trì hoãn ghi log chỉ vì thiếu tên.
