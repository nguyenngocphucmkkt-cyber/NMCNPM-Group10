# Nhật ký sử dụng AI – Template0: Project Proposal

**Thời gian:** 19/10/2026 – 01/11/2026

Khoảng thời gian trên thuộc dữ liệu kế thừa W01–W02. Các dòng lịch sử được giữ nguyên, chưa đối chiếu với hội thoại gốc; xem [ghi chú lưu trữ](README.md#ghi-chú-lưu-trữ). Đường dẫn file tính từ gốc repository; tên file trong các dòng cũ phản ánh cấu trúc tại thời điểm ghi nhận, không phải hướng dẫn hiện hành.

**Thời gian ghi nhận bổ sung:** 03/11/2026 15:00:12 – 03/11/2026 17:24:46 (UTC+7).

## W01 – 19/10/2026 đến 25/10/2026

| Timestamp (UTC+7) | Đường dẫn file liên quan | Thành viên | Mục đích sử dụng AI |
|---|---|---|---|
| 19/10/2026 20:25:03 | `reports/Template0-ProjectProposal.md` | Ngọc Phúc | Tạo repo, tổ chức Project Proposal. |
| 20/10/2026 23:15:40 | `reports/Template0-ProjectProposal.md` | Đông Quân | Phân tích nội dung các bản mẫu được người dùng cung cấp. |
| 20/10/2026 23:49:41 | `reports/Template0-ProjectProposal.md` | Đông Quân | Cải thiện văn bản dựa trên bản nháp. |
| 23/10/2026 21:31:06 | `reports/Template0-ProjectProposal.md` | Ngọc Phúc | Tham khảo cách trình bày kế hoạch phát triển từ các đầu việc đã dự kiến. |
| 24/10/2026 11:51:29 | `reports/Template0-ProjectProposal.md` | Ngọc Phúc | Góp ý cách diễn đạt kế hoạch và các khoản chi phí dự kiến. |
| 24/10/2026 17:26:52 | `reports/Template0-ProjectProposal.md` | Ngọc Phúc | Hỗ trợ diễn đạt lại những nội dung cần sửa theo góp ý review. |
| 25/10/2026 00:39:53 | `reports/Template0-ProjectProposal.md` | Xuân Cương | Tham khảo cách mô tả kiến trúc và ước lượng yêu cầu phần cứng. |
| 25/10/2026 01:52:41 | `reports/Template0-ProjectProposal.md` | Thanh Huy | Góp ý cách viết User Stories từ danh sách nhu cầu đã xác định. |
| 25/10/2026 02:02:39 | `reports/Template0-ProjectProposal.md` | Thanh Huy | Cải thiện mô tả chức năng và thống nhất thuật ngữ trong báo cáo. |

## W02 – 26/10/2026 đến 01/11/2026

| Timestamp (UTC+7) | Đường dẫn file liên quan | Thành viên | Mục đích sử dụng AI |
|---|---|---|---|
| 26/10/2026 15:56:06 | `reports/Template0-ProjectProposal.md` | Thanh Huy | Kiểm tra cách diễn đạt để tránh nhầm lẫn giữa xóa album và xóa ảnh. |
| 27/10/2026 12:35:23 | `reports/Template0-ProjectProposal.md` | Xuân Cương | Góp ý cách trình bày luồng tương tác giữa người dùng và tác nhân. |
| 28/10/2026 16:44:08 | `reports/Template0-ProjectProposal.md` | Xuân Cương | Hỗ trợ đọc hiểu góp ý review và rà soát cách mô tả phân quyền. |
| 29/10/2026 16:45:01 | `reports/Template0-ProjectProposal.md` | Thanh Huy | Tham khảo các cách hỏi lại khi yêu cầu tìm kiếm chưa rõ. |
| 30/10/2026 18:31:38 | `reports/Template0-ProjectProposal.md` | Ngọc Phúc | Gợi ý cách tổ chức bảng tiến độ và trình bày phân công nhân sự. |
| 30/10/2026 22:49:39 | `reports/Template0-ProjectProposal.md` | Ngọc Phúc | Rà soát tính hợp lý của lịch thực hiện và cách trình bày kế hoạch. |

## W03 – 02/11/2026 đến 08/11/2026

| ID prompt | Timestamp (UTC+7) | Đường dẫn file liên quan | Thành viên | Mục đích, kết quả và kiểm tra |
|---|---|---|---|---|
| T00-20261103-001 | 03/11/2026 15:00:12 | `agent.md`<br>`AGENTS.md`<br>`docs/ai-usage/`<br>`reports/AI-Usage.md`<br>`README.md`<br>`../Doc/AI Guideline.md` (ngoài repo) | Đông Quân | Yêu cầu viết lại hướng dẫn agent để mỗi prompt đều được ghi log và tổ chức lại các file AI-Usage. Công việc chung, ghi vào T00 theo Template mặc định. AI viết lại quy tắc mỗi prompt một bản ghi, thêm điểm dẫn AGENTS.md, chuyển nhật ký và mẫu vào docs/ai-usage/, cập nhật các trang dẫn cùng hướng dẫn local cũ. Đã kiểm tra 8 file UTF-8, 31 liên kết nội bộ, đủ 15 dòng lịch sử và 2 ID mới không trùng, bảng năm cột, mốc W03 và git diff --check; các hunk di chuyển không sửa 15 dòng lịch sử. Chờ người dùng review; chưa commit/push. Timestamp là thời điểm ghi nhận trong phiên, không phải thời điểm nhận prompt. |
| T00-20261103-002 | 03/11/2026 15:00:12 | `agent.md`<br>`docs/ai-usage/README.md`<br>`docs/ai-usage/AI-Usage-T0x.md` | Đông Quân | Người dùng xác nhận T00, T01… tương ứng giai đoạn/Template; mỗi file chia theo tuần. AI đã áp dụng vào bảng quy đổi T00–T03, chỉ mục và mẫu nhật ký; đối chiếu các tài liệu để thống nhất cách đặt tên. Đã áp dụng xác nhận; bản tài liệu hoàn chỉnh chờ người dùng review. Timestamp là thời điểm ghi nhận trong phiên. |
| T00-20261103-003 | 03/11/2026 16:01:15 | Không sửa file dự án; tham chiếu `reports/AI-Usage.md` và `docs/ai-usage/README.md` | Đông Quân | Người dùng hỏi vai trò và lý do tồn tại của reports/AI-Usage.md. Đã đọc nội dung hiện tại và đối chiếu git show HEAD:reports/AI-Usage.md: file có sẵn từ trước dưới dạng khung nhật ký; lần tổ chức lại AI giữ đường dẫn và chuyển thành trang dẫn tới docs/ai-usage/ cùng hướng dẫn chuẩn bị hồ sơ nộp. Giải thích rằng file này hiện không chứa log và có thể bỏ để cấu trúc gọn hơn. Chỉ trả lời và cập nhật nhật ký, chưa xóa hoặc sửa file đang được hỏi. |
| T00-20261103-004 | 03/11/2026 16:02:51 | `AGENTS.md`<br>`README.md`<br>`docs/ai-usage/`<br>`../Doc/AI Guideline.md` (ngoài repo) | Đông Quân | Người dùng yêu cầu quét và cập nhật toàn bộ tài liệu liên quan sau khi thống nhất bỏ trang dẫn AI-Usage trong reports/. Đã giữ cấu trúc người dùng chỉnh: hướng dẫn tập trung ở AGENTS.md, không khôi phục agent.md hoặc trang dẫn reports/AI-Usage.md đã bị xóa. Đồng bộ liên kết, mẫu và hướng dẫn local; chuyển phần chuẩn bị hồ sơ vào chỉ mục; thay tham chiếu Template mặc định không còn tồn tại bằng quy tắc chọn theo phiên/bản ghi gần nhất; thống nhất ghi nhận mọi prompt và cho phép gộp liên tiếp cùng mục đích với đủ ID, timestamp và kết quả trước đó. Đã quét 12 file Markdown, kiểm tra UTF-8, 22 liên kết nội bộ và đích heading, cấu trúc bảng/ID, không còn tham chiếu lỗi trong hướng dẫn hiện hành; đối chiếu giữ nguyên toàn bộ 18 dòng nhật ký có trước lượt này. git diff --check đạt. Hoàn tất đồng bộ, chờ review; chưa commit/push. |
| T00-20261103-005 | 03/11/2026 17:24:46 | `AGENTS.md`<br>`README.md`<br>`docs/ai-usage/`<br>`AI_GUIDELINES.md` (xóa)<br>`AI-Usage-W01.md` (xóa)<br>`reports/AI-Usage.md` (xóa) | Đông Quân | Người dùng yêu cầu push các thay đổi đã hoàn thiện. Đã fetch origin và xác nhận main local khớp origin/main, tạo nhánh docs/ai-usage-guidelines theo CONTRIBUTING.md, kiểm tra 8 file staged và sửa dòng trắng cuối file mẫu để git diff --cached --check đạt. Đã tạo commit bd7e031 và push thành công lên origin/docs/ai-usage-guidelines, thiết lập upstream; main chưa merge. Không đưa hồ sơ local ngoài repository lên GitHub. Kết quả push được ghi lại bằng commit nhật ký tiếp theo trên cùng nhánh. |
