# Render Template1

Chạy tại gốc repository:

```powershell
python tools/render_template1.py
```

Phụ thuộc Python: `beautifulsoup4`, `playwright`, `pymupdf`. Chromium cần được cài bằng `python -m playwright install chromium` nếu máy chưa có.

Script đọc bản HTML đã đồng bộ với Markdown tại `reports/Template1/Template1-PhanTich.html`, giữ nguyên nội dung và CSS bảng. Script không tự chuyển Markdown sang HTML; cần đồng bộ nội dung trước khi xuất.

Trang bìa và mục lục được bổ sung theo bố cục tham khảo Template0. Logo đã nhúng trong HTML, không phụ thuộc thư mục tham khảo bên ngoài. Có thể đổi logo bằng `--logo path/to/logo.png`.

Script render phần bìa/mục lục riêng với phần nội dung để giữ nguyên cách ngắt trang bảng đã duyệt, sau đó ghép thành PDF. Mục lục lấy heading h2–h4 từ HTML, tính số trang từ bản PDF nội dung, có liên kết trong cả HTML và PDF. Bản PDF được ghi đè tại `reports/Template1/Template1-PhanTich.pdf`.

Ảnh xem trước và thông tin kiểm tra nằm trong `tmp/pdfs/template1-cover-toc/`; đây là dữ liệu tạm, không cần commit.
