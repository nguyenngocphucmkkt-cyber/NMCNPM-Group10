# TC-U016-03 — Lọc ngày chụp với ảnh thiếu EXIF

| Field | Specification |
|---|---|
| Test case | TC-U016-03 |
| Related Use case | U016 |
| Context | A có năm ảnh không có thông tin ngày chụp, đều tải lên ngày 10/12/2026. |
| Input Data | Ngày 10/12/2026, lần lượt theo ngày tải lên và theo ngày chụp. |
| Expected Output | Có trong kết quả theo ngày tải lên; bị loại khi lọc theo ngày chụp. |
| Actual Output | Theo ngày tải lên: có đủ 5 ảnh. Theo ngày chụp: báo “Không có ảnh phù hợp”. |
| Result | Passed |
| SHA đã chạy | Ứng dụng `0d9b942`; phiên bản Backend trên máy demo không ghi lại |
| Ngày chạy (UTC+7) | 11/12/2026 17:46 |
| Profile / phụ thuộc | Điện thoại OPPO CPH2743 (Android 16), máy demo, Supabase, OpenAI và PE-Core thật. |

## Test steps

1. Mở màn hình Tìm kiếm.
2. Lọc theo ngày tải lên.
3. Lọc theo ngày chụp.
4. So hai kết quả.

Ảnh màn hình: [tc-u016-03-ngay-tai-len.png](../demo-phone-20261211/tc-u016-03-ngay-tai-len.png), [tc-u016-03-ngay-chup.png](../demo-phone-20261211/tc-u016-03-ngay-chup.png).

### Chạy trên máy demo với điện thoại thật, 11/12/2026

Ứng dụng debug build từ mã `0d9b942` trên điện thoại OPPO (Android 16), gọi Backend trên laptop Phúc qua ngrok, dùng Supabase thật. Dùng năm ảnh thiếu ngày chụp đã tải ngày 10/12. Lúc 17:46, lọc ngày tải lên 10/12/2026 ra 5 ảnh; lọc ngày chụp 10/12/2026 ra “Không có ảnh phù hợp”. Ảnh không phải vừa tải trong ngày như kịch bản nên lọc theo ngày đã tải. Phiên bản mã của Backend không ghi lại được. Kết quả: **Passed**. Ảnh màn hình: [ngày tải lên](../demo-phone-20261211/tc-u016-03-ngay-tai-len.png), [ngày chụp](../demo-phone-20261211/tc-u016-03-ngay-chup.png).
