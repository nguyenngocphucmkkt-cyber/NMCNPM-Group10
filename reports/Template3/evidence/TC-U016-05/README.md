# TC-U016-05 — Không có ảnh phù hợp

| Field | Specification |
|---|---|
| Test case | TC-U016-05 |
| Related Use case | U016 |
| Context | A có ảnh đã phân tích; không ảnh nào có chữ cần tìm. |
| Input Data | Từ khóa chữ “zqxjvkw90417”. |
| Expected Output | Kết quả rỗng hợp lệ, không phải lỗi dịch vụ. |
| Actual Output | Màn hình báo “Không có ảnh phù hợp”. API trả HTTP 200, trạng thái EMPTY, 0 ảnh. |
| Result | Passed |
| SHA đã chạy | Ứng dụng `0d9b942`; phiên bản Backend trên máy demo không ghi lại |
| Ngày chạy (UTC+7) | 11/12/2026 17:45 |
| Profile / phụ thuộc | Điện thoại OPPO CPH2743 (Android 16), máy demo, Supabase, OpenAI và PE-Core thật. |

## Test steps

1. Mở màn hình Tìm kiếm.
2. Nhập từ khóa.
3. Bấm Tìm.
4. Đọc thông báo.

Ảnh màn hình: [tc-u016-05-khong-co-anh.png](../demo-phone-20261211/tc-u016-05-khong-co-anh.png).

### Chạy trên máy demo với điện thoại thật, 11/12/2026

Ứng dụng debug build từ mã `0d9b942` trên điện thoại OPPO (Android 16), gọi Backend trên laptop Phúc qua ngrok, dùng Supabase thật. Lúc 17:45, tìm từ khóa “zqxjvkw90417” ra “Không có ảnh phù hợp”. Phiên bản mã của Backend không ghi lại được. Kết quả: **Passed**. Ảnh màn hình: [không có ảnh](../demo-phone-20261211/tc-u016-05-khong-co-anh.png).
