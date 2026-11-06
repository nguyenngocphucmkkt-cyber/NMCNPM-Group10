# NMCNPM-Group10

> Repository làm việc chung của Group 10 cho đồ án môn Nhập môn Công nghệ phần mềm.

## 1. Tổng quan dự án

Nhóm đang ở giai đoạn lập kế hoạch và hoàn thiện Project Proposal. Tên dự án, phạm vi chức năng, kiến trúc và công nghệ triển khai chưa được nhóm thống nhất.

Ý tưởng ban đầu là một hệ thống quản lý và tìm kiếm ảnh; giảng viên gợi ý xem xét bối cảnh bộ sưu tập ảnh sự kiện. Đây là các đề xuất để nhóm thảo luận, không phải yêu cầu hay phạm vi đã chốt. Những thông tin đã xác nhận và nội dung còn mở được ghi riêng trong [bối cảnh dự án](docs/PROJECT_CONTEXT.md) và [các quyết định](docs/DECISIONS.md). Không xem nội dung đề xuất trong các tài liệu này là quyết định cuối cùng.

## 2. Cấu trúc repository

```text
.
├── .github/
│   └── PULL_REQUEST_TEMPLATE.md
├── docs/
│   ├── course-references/
│   │   ├── slidenmccpm.pdf
│   │   ├── Template0-ProjectProposal.docx
│   │   ├── Template1-PhanTich.docx
│   │   ├── Template2-ThietKe.docx
│   │   └── Template3-KiemThu.docx
│   ├── DECISIONS.md
│   ├── ai-usage/
│   │   ├── README.md
│   │   ├── AI-Usage-T00.md
│   │   ├── AI-Usage-T01.md
│   │   └── AI-Usage-T0x.md
│   └── PROJECT_CONTEXT.md
├── reports/
│   ├── Template0/
│   │   └── Template0-ProjectProposal.md
│   └── Template1/
│       ├── Template1-PhanTich.md
│       ├── Template1-Example.md
│       ├── Template1-PhanTich.pdf
│       ├── Template1-PhanTich.html
│       └── Template1-PhanTich-old.md
├── .gitignore
├── AGENTS.md
├── CONTRIBUTING.md
└── README.md
```

- `.github/PULL_REQUEST_TEMPLATE.md`: mẫu mô tả thay đổi và checklist khi mở Pull Request.
- `docs/course-references/`: thư mục và 5 tài liệu giảng viên hiện chỉ có trên máy local, chưa được Git track và push lên GitHub. Các file này không có trong bản repository thành viên nhận được khi clone.
- `docs/PROJECT_CONTEXT.md`: bối cảnh, ý tưởng đề xuất, yêu cầu môn học và các mốc đã ghi nhận.
- `docs/DECISIONS.md`: thông tin đã xác nhận và những nội dung đang chờ nhóm thống nhất.
- `reports/Template0/Template0-ProjectProposal.md`: bản Markdown nhóm đang dùng để soạn Project Proposal.
- [reports/Template1/Template1-PhanTich.md](reports/Template1/Template1-PhanTich.md): mẫu Markdown để nhóm điền báo cáo phân tích yêu cầu, gồm stakeholder, yêu cầu chức năng/phi chức năng, Use Case và prototype. Cùng thư mục có bản tham chiếu `Template1-Example.md` cần giữ nguyên, các bản PDF/HTML và bản cũ.
- `AGENTS.md`: hướng dẫn AI Agent, bắt buộc ghi nhận mọi prompt; cho phép gộp các prompt liên tiếp cùng mục đích theo quy tắc truy vết.
- `docs/ai-usage/`: nhật ký theo Template (`T00`, `T01`…), bên trong chia theo tuần; `AI-Usage-T0x.md` là file mẫu.
- `CONTRIBUTING.md`: quy ước cộng tác trong repository. Đọc tài liệu này khi cần biết thêm chi tiết về commit và review.
- `.gitignore`: các loại file tạm, thông tin nhạy cảm và metadata không nên đưa vào Git.
- `README.md`: hướng dẫn tổng quan và cách bắt đầu làm việc với repository.

## 3. Project Proposal

**Hạn hoàn thành: 31/10/2026.** File làm việc chính là [`reports/Template0/Template0-ProjectProposal.md`](reports/Template0/Template0-ProjectProposal.md). Template hiện có các phần cần hoàn thiện:

1. **Bảng đánh giá thành viên**.
2. **Phát biểu bài toán sơ lược**.
3. **Giải pháp đề xuất**: chức năng phần mềm, kiến trúc tổng thể phần mềm và phần cứng.
4. **Kế hoạch phát triển**: phân tích yêu cầu, thiết kế, cài đặt, kiểm thử, triển khai và bảo trì.
5. **Kế hoạch nhân sự và chi phí**.

Các phần trên là đầu mục của template, chưa phải nội dung đã quyết định. Nhóm cùng đọc template và tài liệu bối cảnh, thảo luận từng phần qua trao đổi GitHub, rồi cập nhật bản nháp bằng Pull Request. Trong PR cần nêu rõ phần đang được đề xuất hoặc cần phản hồi. Thành viên review có thể để lại câu hỏi, góp ý hoặc đề nghị chỉnh sửa; tác giả cập nhật nội dung và phản hồi các nhận xét. Chỉ ghi nội dung như kết luận của nhóm sau khi đã được mọi người thống nhất; giữ các phương án chưa thống nhất ở trạng thái đề xuất/mở.

## 4. Quy trình đóng góp

Các lệnh dưới đây dùng repository của Group 10 trên GitHub.

```bash
git clone https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10.git
cd NMCNPM-Group10
git switch main
git pull origin main
git switch -c docs/ten-thay-doi
```

1. Tạo branch riêng từ `main` mới nhất cho thay đổi của bạn.
2. Chỉnh sửa phần Markdown liên quan đã trao đổi với nhóm. Tránh thay đổi nội dung ngoài phạm vi đang làm.
3. Xem lại nội dung và diff, sau đó commit với thông điệp ngắn, dễ hiểu.

```bash
git add reports/Template0/Template0-ProjectProposal.md
git commit -m "docs: update project proposal"
git push -u origin docs/ten-thay-doi
```

4. Mở Pull Request từ branch của bạn vào `main`. Mô tả mục đích, phần đã sửa và điểm cần nhóm góp ý; dùng checklist trong mẫu PR.
5. Mọi người review và comment trên Pull Request. Tác giả chỉnh sửa trên cùng branch, push cập nhật và phản hồi các góp ý.
6. Khi nội dung đã được review và nhóm thống nhất, merge Pull Request vào `main` theo chức năng của GitHub.

### Khi nhiều người cùng sửa một file

- Trao đổi trước về phần/mục sẽ sửa; nếu có thể, làm ở các mục Markdown khác nhau.
- Tránh cùng lúc chỉnh sửa cùng một đoạn. Nếu cần sửa cùng mục, thống nhất thứ tự cập nhật hoặc gộp các thay đổi trước khi mở PR.
- Trước khi tiếp tục làm hoặc gửi PR, cập nhật `main` mới nhất vào branch của mình. Khi có conflict, đọc cả hai phía, giữ lại nội dung phù hợp từ mỗi phía và hỏi nhóm nếu đó là khác biệt về ý kiến, không chỉ khác biệt câu chữ.
- Kiểm tra lại toàn bộ mục liên quan sau khi giải quyết conflict; không chấp nhận một phía theo thói quen nếu điều đó làm mất góp ý của người khác.

## 5. Tài liệu và báo cáo

- [CONTRIBUTING.md](CONTRIBUTING.md): quy ước cộng tác chi tiết hơn.
- [docs/PROJECT_CONTEXT.md](docs/PROJECT_CONTEXT.md): bối cảnh dự án và yêu cầu môn học.
- [docs/DECISIONS.md](docs/DECISIONS.md): nội dung đã xác nhận và các quyết định còn mở.
- [AGENTS.md](AGENTS.md): quy ước làm việc và ghi nhận mọi prompt của AI Agent.
- [docs/ai-usage/README.md](docs/ai-usage/README.md): chỉ mục nhật ký sử dụng AI theo Template.

Soạn và lưu báo cáo gốc ở định dạng Markdown (`.md`) trong repository để Git ghi nhận lịch sử thay đổi và hỗ trợ review. Khi nộp, cần có file Markdown gốc (`.md`) và bản PDF (`.pdf`) hoặc HTML (`.html`), theo yêu cầu của giảng viên. Kiểm tra định dạng đầu ra trước khi nộp; không thay thế bản Markdown nguồn bằng bản PDF/HTML.
