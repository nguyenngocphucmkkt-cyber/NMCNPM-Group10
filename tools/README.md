# Dựng báo cáo Template1

## Nguồn và cấu trúc

Nội dung chính được sửa tại `reports/Template1/Template1-PhanTich.md`.
HTML và PDF cùng tên được tạo từ Markdown, không sửa nội dung riêng trong HTML.

```text
reports/Template1/
├── Template1-PhanTich.md
├── Template1-PhanTich.html
├── Template1-PhanTich.pdf
└── images/
    ├── usecase/                 # 5 sơ đồ PNG, SVG và Excalidraw
    └── prototype/
        ├── 01-tai-khoan/
        ├── 02-thu-vien/
        ├── 03-album/
        ├── 04-tim-kiem/
        ├── 05-tro-ly/
        └── manifest.json       # Đối chiếu ảnh, use case và node Figma
```

Đường dẫn ảnh trong Markdown/HTML tính từ thư mục báo cáo, ví dụ
`images/prototype/01-tai-khoan/dang-ky.png`. Khi chuyển HTML sang máy khác,
giữ nguyên thư mục `images/` đi cùng. PDF đã chứa ảnh, có thể gửi độc lập.
Giữ nguyên `Template1-Example.md` và `Template1-PhanTich-old.md` làm tài liệu tham chiếu.

## Cài phụ thuộc

```powershell
python -m pip install pypandoc_binary beautifulsoup4 playwright pymupdf
python -m playwright install chromium
```

Nếu Pandoc đã nằm trên PATH, không cần `pypandoc_binary`.

## Dựng cả HTML và PDF

Chạy tại gốc repository:

```powershell
python tools/build_template1.py
```

Nếu máy có Google Chrome và muốn dùng bản cài sẵn thay Chromium:

```powershell
python tools/build_template1.py --browser-channel chrome
```

Trình duyệt chạy headless, không mở hoặc điều khiển cửa sổ đang sử dụng.
Chỉ xuất HTML: `python tools/build_template1.py --html-only`.

`build_template1.py` chuyển Markdown bằng Pandoc, áp dụng mẫu in và kiểm tra
đường dẫn ảnh. PNG sơ đồ trong Markdown được thay bằng SVG tương ứng khi
dựng HTML/PDF để giữ nét vector. Ảnh giao diện giữ đúng tỷ lệ và viền đen.

`render_template1.py` tiếp tục phụ trách trang bìa, mục lục, số trang và PDF.
Logo nằm trong `tools/templates/template1.html`; CSS hình minh họa nằm tại
`tools/templates/template1-figures.css`. Mục lục lấy các heading h2-h4,
có số trang và liên kết tới các mục trong HTML/PDF. Có thể chạy lại riêng
bước in: `python tools/render_template1.py --browser-channel chrome`.

## Thêm hoặc cập nhật ảnh

1. Xuất màn hình từ file Figma V10 bản nộp; dùng tên không dấu, có ý nghĩa.
2. Đặt PNG vào nhóm chức năng phù hợp và giữ tỷ lệ 390 × 844.
3. Chèn hình và chú thích trong Markdown. Không ghép nhiều màn hình thành một PNG.
4. Cập nhật mục liên kết Figma và `images/prototype/manifest.json` khi thay màn hình.
5. Dựng lại HTML/PDF và xem trang vừa thay đổi để kiểm tra độ rõ chữ, chú thích,
   ngắt trang và liên kết. Các ảnh đối chiếu cùng luồng được đặt từ trái sang phải.

Ví dụ một hàng hai ảnh:

```markdown
::: {.prototype-row .cols-2}

::: {.prototype-shot}

![Giao diện đăng ký tài khoản](images/prototype/01-tai-khoan/dang-ky.png)

:::

::: {.prototype-shot}

![Nhập mã xác nhận email](images/prototype/01-tai-khoan/xac-nhan-email.png)

:::

:::
```

Đổi `.cols-2` thành `.cols-1` hoặc `.cols-3` theo số ảnh trong hàng.
Đây là cú pháp Pandoc giống các khối bảng đã có trong báo cáo. GitHub có thể
hiển thị các dấu `:::` và xếp ảnh theo chiều dọc; bản HTML/PDF là bố cục nộp bài.

Ảnh xem trước và kết quả kiểm tra tự động nằm trong
`tmp/pdfs/template1-cover-toc/`, không cần đưa vào commit hoặc bài nộp.
