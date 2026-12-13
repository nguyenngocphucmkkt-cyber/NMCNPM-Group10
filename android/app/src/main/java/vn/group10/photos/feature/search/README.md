# Tìm kiếm

Giữ SearchRepository/ViewModel của Huy, các nhãn “Tìm kiếm”, “Chữ trong ảnh”, “Tìm ảnh” và hook Network.update. Form gồm mô tả, OCR, bộ chọn tỉnh, lựa chọn Ngày tải lên / Ngày chụp và hai ô DatePicker có nút xóa. UI hiện dd/MM/yyyy, request giữ yyyy-MM-dd.

Kết quả là grid ba cột có thumbnail ký URL, số thứ tự và mở chi tiết. Lịch sử hiện đúng tên tỉnh, ngày và nội dung truy vấn; từ khóa OCR dạng số được giữ nguyên. Bộ chọn 34 tỉnh dùng bản sao seed trong app/src/main/assets/provinces.catalog.json. Grid tự quản lý cuộn, không bọc trong verticalScroll.

ViewModel theo phiên; refresh token giữ phạm vi cũ, đổi tài khoản xóa store. Bottom bar giữ nội dung và vị trí cuộn khi chuyển tab. SearchNavigationTest đăng nhập trước khi chọn tab; test thông báo chưa đăng nhập render riêng SearchScreen. SearchHttpTest bỏ vùng cuộn ngoài và dùng ô thumbnail thay thế để kiểm tra riêng OCR/kết quả rỗng trên fixture, không gửi token fixture sang API ảnh thật. Lượt UI này chưa chạy lại test.
