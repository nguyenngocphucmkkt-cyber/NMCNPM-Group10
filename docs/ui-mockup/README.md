# Bản mẫu giao diện Template1 — Thanh Huy

Bản mẫu có 45 màn hình/trạng thái cho tài khoản, thư viện ảnh, album, tìm kiếm và trợ lý hội thoại.

## Cách mở

1. Checkout branch `docs/ui-mockup` hoặc tải ZIP của branch này trên GitHub và giải nén.
2. Giữ nguyên toàn bộ thư mục `docs/ui-mockup/`, rồi mở [index.html](index.html) bằng Chrome hoặc Edge.
3. Chọn màn hình ở thanh bên và bấm thử các thao tác. Xem [hướng dẫn review](Huong-dan-review.html) để đối chiếu yêu cầu và các điểm cần nhóm chốt.

GitHub hiển thị mã nguồn HTML, không chạy giao diện ngay trên trang xem file. Không cần cài thư viện hay chạy Backend để mở bản mẫu trên máy.

## Phạm vi bản mẫu

- Dùng dữ liệu mẫu, chưa kết nối Backend, mô hình tìm kiếm hay LLM. Kết quả tìm kiếm minh họa luồng giao diện, không thể hiện chất lượng Retrieval.
- Lịch sử hội thoại lưu trong localStorage của trình duyệt, chưa đồng bộ tài khoản hoặc thiết bị. Nút “Đặt lại bản mẫu” khôi phục dữ liệu mẫu.
- Ảnh nổi bật, Kỷ niệm, Yêu thích và Lịch sử hội thoại là các đề xuất giao diện cần nhóm thống nhất thêm.
- Tab sơ đồ giữ bản sơ đồ đã có trong bộ bản mẫu; chưa tích hợp ảnh Use Case mới do Huy cung cấp sau đó.
- Các file `edit-*.html` mở trình chỉnh sửa Excalidraw trực tuyến của skill và cần Internet. Có thể tải [nguồn chỉnh sửa](editable-sources.zip) để lưu lại các scene.

## Tài nguyên

- `index.html`: giao diện tương tác, có nhúng các màn hình SVG và font.
- `Huong-dan-review.html`: bảng đối chiếu và ghi chú review.
- `images/`: ảnh màn hình trong hướng dẫn và các sơ đồ được liên kết.
- `edit-*.html`, `editable-sources.zip`: nguồn chỉnh sửa sơ đồ/màn hình.
- `FONT-LICENSE.txt`: giấy phép font được nhúng.

Nguồn yêu cầu của bản phác thảo: Proposal `dca46d1`, bản Tài khoản/Thư viện của Cương `4e20a34`, bản Tìm kiếm/Agent của Phúc `beafc49`, đọc ngày 05/11/2026. Bản mẫu là tài liệu để review, không thay thế yêu cầu đã được nhóm phê duyệt.
