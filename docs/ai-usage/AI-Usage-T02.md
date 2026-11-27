# Nhật ký sử dụng AI – Template 2

Đọc [AGENTS.md](../../AGENTS.md) để biết quy tắc ghi log.

**Template:** T02 – Thiết kế

**Thời gian ghi nhận:** 23/11/2026 19:01:26 – 28/11/2026 00:22:10 (UTC+7)

## Thanh Huy – Thiết kế giao diện (mục 5)

| Đầu việc | Nội dung sử dụng AI |
|---|---|
| Phạm vi đặc tả | Đối chiếu prototype V10 với các Use Case để lập danh sách 22 màn hình và xác định cách truy cập từng màn hình. |
| Sơ đồ điều hướng | Vẽ 22 ô trên một sơ đồ Excalidraw. Dùng cùng số thứ tự với mục 5.2 và ghi thao tác hoặc kết quả chuyển màn hình trên 31 mũi tên. |
| Bố cục và nét vẽ | Tham khảo sơ đồ Use Case của Template 1, làm nổi bật màn hình Thư viện, tăng kích thước ô và bố trí lại đường nối để tránh giao nhau. |
| Tài khoản (1–7) | Mô tả luồng đăng ký, xác minh email, đăng nhập, khôi phục mật khẩu và chỉnh hồ sơ. Ghi rõ khi nào chuyển sang Thư viện và cách xử lý thông tin đăng nhập sai. |
| Thư viện ảnh (8–11) | Đặc tả thao tác tải ảnh, mở chi tiết, đánh dấu yêu thích và xác nhận xóa ảnh. |
| Album (12–16) | Mô tả cách đi từ danh sách vào chi tiết album, tạo album, chọn ảnh để thêm và xác nhận xóa album. |
| Tìm kiếm (17–19) | Đặc tả ba màn hình nhập điều kiện, xem kết quả và lịch sử. Thể hiện đường mở chi tiết từ ảnh trong kết quả. |
| Trợ lý ảnh (20–22) | Mô tả quan hệ giữa hội thoại, duyệt đề xuất và lịch sử hội thoại; thể hiện thao tác mở album sau khi duyệt đề xuất tạo album. |
| Ảnh và bảng đặc tả | Ghép từng màn hình với ảnh prototype tương ứng, mã Use Case, điểm truy cập và bảng quy tắc xử lý cho các phần tử giao diện. |

## W06 – 23/11/2026 đến 29/11/2026

| ID prompt | Timestamp (UTC+7) | Đường dẫn file liên quan | Thành viên | Mục đích sử dụng AI |
|---|---|---|---|---|
| T02-20261123-001 | 23/11/2026 19:01:26 | Không sửa file báo cáo; tham chiếu `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `docs/`, `reports/`, `tools/` | Đông Quân | Hỗ trợ đọc và tóm tắt cấu trúc, bối cảnh và tiến độ của dự án trước giai đoạn Thiết kế. |
| T02-20261123-002 | 23/11/2026 19:14:33 | `README.md`<br>`docs/PROJECT_CONTEXT.md`<br>`docs/DECISIONS.md`<br>`reports/Template2/`<br>`tools/`<br>`.gitignore` | Đông Quân | Hỗ trợ cập nhật tài liệu tổng quan và hạn nộp, tạo khung báo cáo Thiết kế và mở rộng bộ dựng HTML/PDF cho Template2. |
| T02-20261123-003 | 23/11/2026 19:25:04 | Không sửa file; tham chiếu `reports/Template2/Template2-ThietKe.md`, `reports/Template1/Template1-PhanTich.md` | Đông Quân | Hỗ trợ phân tích phạm vi, các điểm cần làm rõ và kế hoạch thiết kế sơ đồ lớp, đặc tả lớp (mục 3.2, 3.3) dựa trên đặc tả Use Case của Template1. |
| T02-20261123-007 | 23/11/2026 20:40:38 | [Báo cáo phân tích – Template 1](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template1/Template1-PhanTich.md)<br>[Danh mục màn hình prototype V10](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template1/images/prototype/manifest.json) | Thanh Huy | Hỗ trợ rà bản mẫu V10 và lập danh sách màn hình chính, trạng thái cần đặc tả cho mục 5. |
| T02-20261123-008 | 23/11/2026 20:43:07 | [Báo cáo phân tích – Template 1](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template1/Template1-PhanTich.md) | Thanh Huy | Hỗ trợ xác định những quyết định thiết kế cần chốt trong buổi họp đầu tiên của Template 2. |
| T02-20261123-004<br>T02-20261123-005 | 23/11/2026 20:52:38<br>23/11/2026 21:01:38 | `reports/Template2/Template2-ThietKe.md`<br>`reports/Template2/Template2-ThietKe.html`<br>`reports/Template2/Template2-ThietKe.pdf`<br>`tools/templates/template2-figures.css`<br>Nguồn ngoài repository: `D:/Học Kì I năm 3/Nhập môn công nghệ phần mềm/Project context/Phac_thao.md` | Chưa xác định (git: Nguyen Ngoc Phuc) | Hỗ trợ đồng bộ phần 2 và 3.1 từ bản phác thảo vào Template 2 và xuất PDF; giữ chỗ các sơ đồ chưa được cung cấp. |
| T02-20261123-009 | 23/11/2026 21:13:40 | [Báo cáo phân tích – Template 1](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template1/Template1-PhanTich.md) | Thanh Huy | Hỗ trợ rà soát mô hình quan niệm và kiến trúc phần mềm trong phần Template 2 của Phúc. |
| T02-20261123-006 | 23/11/2026 21:17:50 | `reports/Template2/`<br>`tools/templates/template2-figures.css`<br>`docs/ai-usage/AI-Usage-T01.md`<br>`docs/ai-usage/AI-Usage-T02.md` | Chưa xác định (git: Nguyen Ngoc Phuc) | Hỗ trợ tạo nhánh từ dev, commit, push và mở PR cho phần 2, 3.1 của Template 2; chờ review. |
| T02-20261124-002 | 24/11/2026 17:20:22 | [Thiết kế mô hình và kiến trúc (PR #22)](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/pull/22) | Thanh Huy | Xác định phần thiết kế giao diện được phân công và mối liên hệ với phần kiến trúc của Phúc. |
| T02-20261124-001 | 24/11/2026 17:22:05 | [Thiết kế mô hình và kiến trúc (PR #22)](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/pull/22) | Thanh Huy | Đối chiếu phần thiết kế giao diện của Huy với mô hình và kiến trúc trong PR của Phúc. |
| T02-20261124-003 | 24/11/2026 21:33:07 | [Báo cáo thiết kế – Template 2](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template2/Template2-ThietKe.md) | Thanh Huy | Chuẩn bị triển khai phần giao diện theo phân công. |
| T02-20261126-004 | 26/11/2026 17:16:45 | — | Thanh Huy | Làm rõ phạm vi sơ đồ màn hình và đặc tả giao diện của Thanh Huy. |
| T02-20261126-005 | 26/11/2026 17:17:19 | — | Thanh Huy | Tìm hiểu công cụ vẽ sơ đồ màn hình. |
| T02-20261126-006 | 26/11/2026 17:17:47 | — | Thanh Huy | Phân tích cách trình bày sơ đồ điều hướng trong báo cáo mẫu. |
| T02-20261126-001 | 26/11/2026 17:18:50 | [Báo cáo phân tích – Template 1](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template1/Template1-PhanTich.md) | Thanh Huy | Đối chiếu cách trình bày sơ đồ màn hình trong mẫu Template 2 và minh họa cách áp dụng cho nhóm. |
| T02-20261126-002 | 26/11/2026 17:20:26 | [Danh mục màn hình prototype V10](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template1/images/prototype/manifest.json) | Thanh Huy | Xác định tài liệu và công cụ cần mở để thực hiện sơ đồ màn hình Template 2. |
| T02-20261126-007 | 26/11/2026 17:20:53 | [Báo cáo thiết kế – Template 2](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template2/Template2-ThietKe.md) | Thanh Huy | Chuẩn bị môi trường làm việc cho mục 5. |
| T02-20261126-008<br>T02-20261126-009 | 26/11/2026 17:21:31<br>26/11/2026 17:22:59 | [Nhánh thiết kế giao diện](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/tree/docs/template2-ui-design) | Thanh Huy | Xác định nhánh dev làm cơ sở và cách thực hiện phần giao diện độc lập với PR của Phúc. |
| T02-20261126-003 | 26/11/2026 17:23:53 | [Nhánh thiết kế giao diện](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/tree/docs/template2-ui-design) | Thanh Huy | Hỗ trợ đổi tên nhánh thiết kế giao diện theo quy ước đặt tên của nhóm. |
| T02-20261126-010 | 26/11/2026 17:24:54 | [Báo cáo thiết kế – Template 2](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template2/Template2-ThietKe.md) | Thanh Huy | Xác định các file thuộc phạm vi thiết kế giao diện. |
| T02-20261126-011 | 26/11/2026 17:25:40 | [Báo cáo thiết kế – Template 2](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template2/Template2-ThietKe.md)<br>[Ảnh prototype – Template 1](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/tree/docs/template2-ui-design/reports/Template1/images/prototype) | Thanh Huy | Soạn sơ đồ điều hướng và đặc tả 22 màn hình dựa trên các ảnh prototype của Template 1. |
| T02-20261126-012<br>T02-20261126-013 | 26/11/2026 18:24:58<br>26/11/2026 18:28:33 | [Sơ đồ điều hướng màn hình (Excalidraw)](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template2/images/diagrams/05-so-do-man-hinh.excalidraw) | Thanh Huy | Đối chiếu sơ đồ với báo cáo mẫu và sơ đồ Use Case để thống nhất màu sắc, nét vẽ. |
| T02-20261126-014<br>T02-20261126-015 | 26/11/2026 18:32:13<br>26/11/2026 18:36:43 | [Sơ đồ Use Case – Template 1](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/tree/docs/template2-ui-design/reports/Template1/images/usecase) | Thanh Huy | Tra cứu các phiên trước để xác định công cụ Excalidraw và skill hand-drawn-diagrams. |
| T02-20261126-016<br>T02-20261126-017 | 26/11/2026 18:37:05<br>26/11/2026 18:37:18 | [Sơ đồ điều hướng màn hình (Excalidraw)](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template2/images/diagrams/05-so-do-man-hinh.excalidraw) | Thanh Huy | Vẽ lại sơ đồ màn hình theo nét vẽ tay của sơ đồ Use Case. |
| T02-20261126-018<br>T02-20261126-019<br>T02-20261126-020<br>T02-20261126-021 | 26/11/2026 18:37:37<br>26/11/2026 18:38:05<br>26/11/2026 18:43:06<br>26/11/2026 18:47:44 | [Sơ đồ điều hướng màn hình (Excalidraw)](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template2/images/diagrams/05-so-do-man-hinh.excalidraw) | Thanh Huy | Bố trí 22 màn hình trên một hình, làm nổi bật Thư viện và điều chỉnh đường đi của mũi tên để tránh chồng chéo. |
| T02-20261126-022 | 26/11/2026 18:49:06 | [Báo cáo thiết kế – Template 2](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template2/Template2-ThietKe.md) | Thanh Huy | Xuất riêng mục 5 thành PDF để đọc và kiểm tra phạm vi thay đổi. |
| T02-20261126-023 | 26/11/2026 18:52:04 | [Báo cáo thiết kế – Template 2](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template2/Template2-ThietKe.md) | Thanh Huy | Lược bỏ câu giải thích dưới sơ đồ và chỉnh màu bảng trong bản PDF theo báo cáo mẫu. |
| T02-20261126-024<br>T02-20261126-025<br>T02-20261126-026 | 26/11/2026 18:56:13<br>26/11/2026 18:58:55<br>26/11/2026 19:01:39 | [Sơ đồ điều hướng màn hình (Excalidraw)](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template2/images/diagrams/05-so-do-man-hinh.excalidraw) | Thanh Huy | Điều chỉnh khoảng cách giữa các hàng để sơ đồ tận dụng vừa phải chiều cao trang A4 đứng. |
| T02-20261126-027 | 26/11/2026 19:03:23 | [Sơ đồ điều hướng màn hình (Excalidraw)](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/reports/Template2/images/diagrams/05-so-do-man-hinh.excalidraw) | Thanh Huy | Tăng cỡ chữ trong các ô và trên mũi tên, sau đó xuất PDF để đọc lại. |
| T02-20261126-032 | 26/11/2026 19:24:39 | [Nhật ký sử dụng AI – Template 2](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/docs/ai-usage/AI-Usage-T02.md) | Thanh Huy | Đối chiếu lịch sử làm việc và soạn phần nhật ký sử dụng AI của Thanh Huy để duyệt trước khi push. |
| T02-20261127-006 | 27/11/2026 15:52:27 | `reports/Template2/` (ba nhánh kiến trúc, dữ liệu, giao diện)<br>`docs/ai-usage/AI-Usage-T02.md` | Đông Quân | Hỗ trợ sửa các lỗi nhỏ theo thiết kế lớp của leader và rút gọn nhận xét review cho phần cần chỉnh sửa rộng. |
| T02-20261127-012 | 27/11/2026 20:58:33 | [Nhật ký sử dụng AI – Template 2](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/blob/docs/template2-ui-design/docs/ai-usage/AI-Usage-T02.md) | Thanh Huy | Tổng hợp phần sử dụng AI của cá nhân theo ngày để xem lại trước khi push. |
| T02-20261127-007 | 27/11/2026 23:11:08 | `reports/Template2/`<br>`docs/DECISIONS.md`<br>Commit `f014d28` | Ngọc Phúc | Ghi bù việc dùng AI hỗ trợ làm rõ phương án triển khai và đồng bộ sơ đồ Template2 trong đợt tạo commit f014d28. |
| T02-20261127-008 | 27/11/2026 23:11:08 | `reports/Template2/`<br>`docs/DECISIONS.md`<br>Commit `36e2d46` | Ngọc Phúc | Ghi bù việc dùng AI hỗ trợ giải quyết xung đột và đồng bộ xác thực, vòng đời tệp với phần triển khai trong đợt tạo commit 36e2d46. |
| T02-20261127-009 | 27/11/2026 23:11:08 | `reports/Template2/Template2-ThietKe.md`<br>`docs/DECISIONS.md` | Ngọc Phúc | Ghi bù việc dùng AI hỗ trợ đồng bộ thời hạn phiên và mã email với hợp đồng xác thực ở mục 3.2.12. |
| T02-20261127-010<br>T02-20261127-011 | 27/11/2026 23:11:08<br>27/11/2026 23:11:08 | `reports/Template2/`<br>`docs/DECISIONS.md`<br>`docs/ai-usage/AI-Usage-T02.md` | Ngọc Phúc | Hỗ trợ hoàn thiện tài liệu thiết kế Template2 theo review cuối của trưởng nhóm. |
| T02-20261128-001 | 28/11/2026 00:22:10 | `reports/Template2/`<br>`tools/templates/template2-figures.css`<br>`docs/ai-usage/AI-Usage-T02.md` | Thanh Huy | Hỗ trợ tích hợp phần giao diện với nhánh dev, hòa giải nhật ký và quy tắc trình bày, dựng lại báo cáo chung. |

Các bản ghi bổ sung được đối chiếu ngày 26/11/2026 với nhật ký cục bộ và thời điểm gửi yêu cầu trong phiên (UTC+7). Ba bản ghi của Thanh Huy ngày 23/11 được cấp ID 004–006 do ID 001–003 trên nhánh dev đã thuộc về Đông Quân.

Khi tích hợp vào dev, các ID trùng của Thanh Huy được đổi như sau: T02-20261123-004 → T02-20261123-007, T02-20261123-005 → T02-20261123-008, T02-20261123-006 → T02-20261123-009, T02-20261127-007 → T02-20261127-012. Thời điểm và nội dung bản ghi được giữ nguyên.
