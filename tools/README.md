# Dựng báo cáo

## Nguyên tắc: Markdown là nguồn, HTML/PDF là bản dựng

Mỗi báo cáo có ba file cùng tên trong `reports/TemplateN/`:

| File | Vai trò |
|---|---|
| `.md` | Nguồn duy nhất, mọi chỉnh sửa nội dung làm ở đây. |
| `.html` | Dựng từ Markdown: thân bài do Pandoc tạo, thêm bìa, mục lục có số trang. **Không sửa tay.** |
| `.pdf` | In từ HTML bằng Chromium headless, thêm số trang và mục lục có liên kết. |

HTML và PDF luôn được tạo lại toàn bộ từ Markdown nên hai bản không bao giờ lệch nhau. Sau khi sửa Markdown,
dựng lại và commit cả ba file trong cùng một commit.

## Cài phụ thuộc

```powershell
python -m pip install pypandoc_binary beautifulsoup4 playwright pymupdf
python -m playwright install chromium
```

Nếu Pandoc đã nằm trên PATH, không cần `pypandoc_binary`.

## Dựng HTML và PDF

Chạy tại gốc repository:

```powershell
python tools/build_report.py --template 2                # Markdown -> HTML -> PDF
python tools/build_report.py --template 2 --html-only    # chỉ HTML, nhanh hơn khi đang soạn
python tools/build_report.py --template 2 --browser-channel chrome   # dùng Chrome đã cài thay Chromium
```

`python tools/build_template1.py` vẫn dùng được, tương đương `--template 1`.
Trình duyệt chạy headless, không mở cửa sổ. Ảnh xem trước và kết quả kiểm tra nằm trong `tmp/pdfs/`
(đã bỏ qua trong Git).

## Bộ dựng hoạt động thế nào

1. `build_report.py` gọi Pandoc chuyển Markdown sang HTML, rồi chỉnh HTML:
   - bọc nội dung ô bảng để giữ khoảng đệm khi bảng sang trang, thêm viền đóng cho bảng dài;
   - kiểm tra mọi ảnh tồn tại; với sơ đồ, thay PNG bằng SVG cùng tên để PDF giữ nét vector;
   - kiểm tra ID tiêu đề không trùng, rồi chèn thân bài vào `tools/templates/templateN.html`
     cùng CSS `tools/templates/templateN-figures.css`.
2. `render_report.py` in thân bài ra PDF, đọc số trang của từng tiêu đề, dựng bìa và mục lục (h2–h4),
   lặp đến khi số trang ổn định, ghép PDF, thêm số trang, liên kết mục lục và kiểm tra thân bài không đổi.

Cấu hình từng báo cáo (đường dẫn, tiêu đề bìa, thư mục ảnh vector, các bảng dài) nằm trong
`REPORTS` ở đầu `render_report.py`. Thêm Template3 bằng cách thêm một mục vào đó cùng hai file template.

## Quy ước soạn Markdown

- Tiêu đề h2–h4 (`##` đến `####`) không được trùng chữ nhau, vì mục lục tìm số trang theo tiêu đề.
  Phần lặp lại trong từng mục (ví dụ "Danh sách thuộc tính") dùng chữ đậm thay cho tiêu đề.
- Bảng dùng cú pháp Pandoc. Đặt bảng trong khối có lớp để áp dụng độ rộng cột:

```markdown
::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | image_id | uuid | Not Null | Định danh ảnh |

:::
```

GitHub hiển thị các dấu `:::` như chữ thường; bố cục để nộp là bản HTML/PDF.

### Template1

Ảnh prototype nằm trong `reports/Template1/images/prototype/<nhóm>/`, tỷ lệ 390 × 844, đối chiếu với Figma qua
`manifest.json`. Một hàng nhiều ảnh dùng khối `::: {.prototype-row .cols-2}` chứa các `::: {.prototype-shot}`;
đổi `.cols-2` thành `.cols-1` hoặc `.cols-3` theo số ảnh. Sơ đồ Use Case nằm trong `images/usecase/`.

### Template2

| Lớp khối | Dùng cho |
|---|---|
| `.spec-table .component-table` | Thành phần kiến trúc và trách nhiệm |
| `.spec-table .class-attributes`, `.class-methods` | Đặc tả lớp |
| `.spec-table .data-table` | Đặc tả bảng dữ liệu |
| `.spec-table .screen-list`, `.screen-info`, `.screen-elements` | Danh sách và đặc tả màn hình |
| `.figure-placeholder` | Khung giữ chỗ cho hình chưa có; xóa khi chèn hình thật |

- Sơ đồ lưu trong `reports/Template2/images/diagrams/` dạng PNG và SVG cùng tên, ví dụ `03-so-do-lop.png`
  và `03-so-do-lop.svg`. Markdown trỏ tới PNG; HTML/PDF tự dùng SVG.
- Ảnh màn hình lưu trong `reports/Template2/images/screens/<nhóm>/`, chèn trong khối `::: {.screen-shot}`.
- Mỗi mục h2 bắt đầu ở trang mới.
