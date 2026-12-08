# Ảnh mẫu của Phúc cho module chạy độc lập

Hiện có **20 ảnh hợp lệ + 2 tệp lỗi**: 18 ảnh tổng hợp kiểm dữ liệu và 2 ảnh thật tải từ Wikimedia Commons. Đã chọn thêm 6 nguồn hợp lệ nhưng chưa tải do HTTP 429; không tính chúng vào số ảnh đã có. `sources.json` lưu đủ nguồn/tác giả/giấy phép; `manifest.json` chỉ liệt kê tệp có thật cùng số byte, SHA-256 và nhãn tham chiếu. Đây là bộ kiểm upload/EXIF/OCR ban đầu, **chưa phải bộ ảnh đủ đa dạng để kết luận chất lượng tìm kiếm**.

Ảnh thật giữ nguyên byte gốc và EXIF. Đã xem trực tiếp hai ảnh: biển/cây dừa Nha Trang và thác Datanla; không thấy khuôn mặt có thể nhận diện ở ảnh thác. Các nhãn capturedAt/GPS/OCR của ảnh thật để UNLABELLED đến khi có đối chiếu độc lập; không suy EXIF từ tên ảnh hoặc thông tin địa danh trên website.

Ảnh tổng hợp là thẻ chữ/hình nền chẩn đoán, có nhãn syntheticMetadata. GPS 12.25/109.2 và ngày năm 2026 trong các thẻ này là dữ liệu cố ý gán để kiểm phần mềm, không phải lời khẳng định nơi/ngày chụp thật. `expected.ocrText` là nhãn để đối chiếu sau khi chạy OCR thật, không phải kết quả OCR đã đạt.

| Mục đích | File/ID |
|---|---|
| Upload JPEG/PNG hợp lệ | SYN-001, SYN-002 và hai ảnh trong natural/ |
| OCR Việt/Anh | SYN-002, SYN-003, SYN-015 |
| Có/thiếu ngày, offset khác, chỉ có ngày sửa tệp | SYN-004, SYN-005, SYN-007, SYN-010, SYN-011, SYN-012 |
| Có GPS tổng hợp | SYN-006 |
| Xoay ảnh EXIF | SYN-008 |
| Không có chữ | SYN-009 |
| Hai tệp khác byte nhưng cùng tên bien.jpg | controlled/duplicate_a/bien.jpg và controlled/duplicate_b/bien.jpg |
| Hai tài khoản có cùng byte ảnh | SYN-001 (A) và SYN-017 (B); đây chỉ là nhãn phân vai, chưa seed DB |
| Tệp hỏng/rỗng | invalid/corrupt.jpg, invalid/empty.jpg; tệp rỗng phải bị chặn ngay khi khai báo sizeBytes=0 hoặc PUT rỗng |

Từ gốc repo:

```powershell
python demo/fixtures/images/prepare_samples.py
python demo/fixtures/images/verify_samples.py
# Tải các ảnh còn thiếu khi Commons hết giới hạn; script dừng gửi yêu cầu mới sau HTTP 429:
python demo/fixtures/images/prepare_samples.py --download
```

Chỉ dùng `--regenerate-controlled` khi muốn tạo lại thẻ tổng hợp từ script; không ghi đè ảnh natural đã tải. `verification.json` chỉ chứng minh số byte/hash, giải mã ảnh và metadata tổng hợp, không chứng minh API/Storage/OCR/model thật đã chạy.

Ảnh thật đã tải: Datanla falls – Mai Trung Dung (public domain, trang nguồn trong sources.json); Nha trang beach – Jeong seolah (CC0). Có thể dùng ảnh đã lưu để demo, nhưng mọi bằng chứng hệ thống vẫn phải ghi chính xác phụ thuộc thật/fake và kết quả thực chạy.
