# NMCNPM-Group10

Đồ án môn **Nhập môn Công nghệ phần mềm** – Nhóm 10, Bộ môn Công nghệ phần mềm, Khoa Công nghệ thông tin, Đại học Khoa học tự nhiên TP HCM.

**Đề tài:** Hệ thống lưu trữ hình ảnh tích hợp tác nhân thông minh phục vụ truy vấn dữ liệu. Ứng dụng Android giúp người dùng lưu trữ ảnh cá nhân trên đám mây, quản lý album và tìm lại ảnh bằng mô tả ngôn ngữ tự nhiên, trực tiếp hoặc qua hội thoại với tác nhân thông minh.

## Thành viên

| MSSV | Họ tên | GitHub |
|---|---|---|
| 24120505 | Ngô Nguyễn Đông Quân | `DongQuanz` |
| 24120499 | Nguyễn Phạm Xuân Cương | `meoden2k` |
| 24120501 | Nguyễn Lê Thanh Huy | `thanhhuy0217` |
| 24120214 | Nguyễn Ngọc Phúc | `nguyenngocphucmkkt-cyber` |

## Tiến độ

Hạn nộp mỗi Template là **00:00 sáng Chủ nhật, 2 tuần một lần (UTC+7)**, tức hết ngày thứ Bảy liền trước.

| Template | Nội dung | Hạn nộp | Trạng thái | Báo cáo |
|---|---|---|---|---|
| 0 | Project Proposal | 00:00 01/11/2026 | Hoàn thành | [Markdown](reports/Template0/Template0-ProjectProposal.md) |
| 1 | Phân tích yêu cầu | 00:00 15/11/2026 | Hoàn thành | [Markdown](reports/Template1/Template1-PhanTich.md) · [PDF](reports/Template1/Template1-PhanTich.pdf) |
| 2 | Thiết kế | 00:00 29/11/2026 | Hoàn thành | [Markdown](reports/Template2/Template2-ThietKe.md) · [PDF](reports/Template2/Template2-ThietKe.pdf) |
| 3 | Kiểm thử và demo | 00:00 13/12/2026 | **Đang thực hiện** | [Bản nháp Markdown](reports/Template3/Template3-KiemThu.md) · [Bàn giao triển khai](docs/TEMPLATE3-HANDOFF.md) |

## Cấu trúc repository

Mỗi thư mục mã nguồn có README ghi chủ sở hữu và quy ước. Phân công, hợp đồng và lịch Template3 ở [docs/TEMPLATE3-HANDOFF.md](docs/TEMPLATE3-HANDOFF.md).

```text
.
├── android/                 # Ứng dụng Android (Kotlin, Compose), chia package theo feature
├── services/
│   ├── backend/             # FastAPI, chia module auth/library/search/albums/assistant
│   ├── worker/              # Worker phân tích ảnh (EXIF, OCR, gọi encoder)
│   └── model/               # Dịch vụ PE-Core: tokenizer, encoder ảnh/văn bản
├── contracts/               # OpenAPI theo miền, hợp đồng dịch vụ model, ví dụ
├── db/                      # Migration runner, migrations/, seed/
├── demo/fixtures/           # Tài khoản, ảnh, truy vấn có nhãn, hội thoại mẫu
├── scripts/demo/            # bootstrap.ps1, start.ps1, smoke.ps1
├── tests/                   # Test hợp đồng và E2E liên module
├── reports/                 # Báo cáo nộp bài: Markdown là nguồn, HTML/PDF được dựng từ Markdown
│   ├── Template0/ … Template2/
│   └── Template3/evidence/  # Bằng chứng theo mã test case
├── tools/                   # Bộ dựng Markdown -> HTML -> PDF (xem tools/README.md)
├── docs/
│   ├── PROJECT_CONTEXT.md   # Bối cảnh, phạm vi, yêu cầu môn học
│   ├── DECISIONS.md         # Quyết định đã chốt và vấn đề còn mở
│   ├── TEMPLATE3-HANDOFF.md # Phân công, hợp đồng, lịch và kiểm thử Template3
│   ├── course/              # Mẫu Template của môn và bài tham khảo khóa trước
│   ├── meetings/            # Biên bản họp
│   └── ai-usage/            # Nhật ký sử dụng AI theo Template
├── AGENTS.md                # Quy tắc cho AI Agent (bắt buộc ghi log mọi prompt)
└── CONTRIBUTING.md          # Quy ước Git, commit, Pull Request
```

Không commit khóa bí mật, `.env`, môi trường Python, thư mục build Android, APK, keystore, trọng số mô hình hay ảnh cá nhân; `.gitignore` đã chặn các mẫu thường gặp.

## Soạn và dựng báo cáo

Chỉ sửa file Markdown trong `reports/TemplateN/`. File HTML và PDF cùng tên được dựng lại từ Markdown, không sửa tay.

```powershell
python -m pip install pypandoc_binary beautifulsoup4 playwright pymupdf
python -m playwright install chromium

python tools/build_report.py --template 2
```

Chi tiết cách chèn bảng, hình và cách bộ dựng hoạt động: [tools/README.md](tools/README.md).

## Quy trình làm việc

1. Cập nhật `dev` rồi tạo branch riêng, ví dụ `docs/template2-thiet-ke-du-lieu`.
2. Sửa đúng phần mình phụ trách; báo nhóm trước nếu cần sửa chung một mục.
3. Dựng lại HTML/PDF nếu có sửa báo cáo, rồi commit cả Markdown lẫn HTML/PDF.
4. Mở Pull Request vào `dev`, nêu phần đã sửa và điểm cần góp ý. Merge sau khi nhóm review và thống nhất.
5. Khi một Template hoàn chỉnh, mở Pull Request merge `dev` vào `main`; `main` là bản ổn định để nộp.

```bash
git switch dev && git pull origin dev
git switch -c docs/ten-thay-doi
# ... sửa, dựng lại báo cáo ...
git add reports/Template2
git commit -m "docs: thêm đặc tả dữ liệu Template2"
git push -u origin docs/ten-thay-doi
```

Quy ước chi tiết: [CONTRIBUTING.md](CONTRIBUTING.md). Khi dùng AI, ghi log theo [AGENTS.md](AGENTS.md) vào [docs/ai-usage/](docs/ai-usage/README.md).
