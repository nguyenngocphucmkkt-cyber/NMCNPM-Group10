# Bản nháp sơ đồ use case — Template 1

> DRAFT — PHÁC THẢO ĐANG HOÀN THIỆN
>
> Bộ sơ đồ phục vụ trao đổi trong quá trình hoàn thiện yêu cầu. Nội dung, mã use case và các quan hệ đang chờ nhóm review, đồng bộ với đặc tả.

## Xem sơ đồ

![Bản nháp sơ đồ use case của hệ thống thư viện ảnh cá nhân](usecase.png)

Ảnh tổng thể gồm năm khung chức năng của cùng hệ thống. Có thể mở từng ảnh nhóm để đọc chữ rõ hơn.

| Nhóm | Ảnh chi tiết |
|---|---|
| Tài khoản | [01-tai-khoan.png](groups/01-tai-khoan.png) |
| Ảnh và dung lượng | [02-anh-dung-luong.png](groups/02-anh-dung-luong.png) |
| Album | [03-album.png](groups/03-album.png) |
| Tìm kiếm hình ảnh | [04-tim-kiem.png](groups/04-tim-kiem.png) |
| Tương tác với tác nhân thông minh | [05-tac-nhan.png](groups/05-tac-nhan.png) |

Bản vector hỗ trợ phóng to, còn tệp Excalidraw chứa các đối tượng có thể chỉnh sửa. [SVG](usecase.svg) · [Nguồn Excalidraw](usecase.excalidraw)

## Quá trình xây dựng

Các mốc dưới đây dùng múi giờ UTC+7. Bộ hình được xây dựng và chỉnh sửa qua nhiều đợt.

| Thời gian | Công việc |
|---|---|
| 05/11/2026 | Bắt đầu phác thảo từ yêu cầu ban đầu của nhóm. |
| 06/11/2026 | Tham khảo bài mẫu và điều chỉnh cách trình bày theo phong cách vẽ tay. |
| 11/11/2026 | Đối chiếu PR #14, #15 và feedback PR #13 để cập nhật bản nháp. |
| Cuối ngày 12/11 đến đầu ngày 13/11/2026 | Chỉnh bố cục, nét vẽ, hình dạng ô use case và khoảng trống quanh chữ. |
| 13/11/2026 | Đóng gói bản nháp, bổ sung nhãn DRAFT và lưu trong thư mục này. |

Bốn mục hỗ trợ của AI được ghi hồi cứu theo các mốc hội thoại đã kiểm tra. [Nhật ký AI — Template 1](../docs/ai-usage/AI-Usage-T01.md)

## Nguồn của bản nháp

Lần đối chiếu nội dung ngày 11/11 dùng các phiên bản cố định dưới đây. Các lần chỉnh hình thức sau đó tiếp tục dựa trên nội dung này.

| Nguồn | Phiên bản đã đối chiếu | Nội dung sử dụng |
|---|---|---|
| [PR #15](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/pull/15) | [e3a08b4](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/commit/e3a08b431eff4eadd0e19aa89c644fe6c1899c0d) | 16 use case về tài khoản, thư viện ảnh, album và dung lượng. |
| [PR #14](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/pull/14) | [56f5581](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/commit/56f558169d5020d85bb7cf3a237e3f70afd53507) | 9 use case cùng các yêu cầu về tìm kiếm và tác nhân thông minh. |
| [Feedback PR #13](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/pull/13#issuecomment-6701563168) | Góp ý trên bản trước | Tăng khả năng đọc, giảm ghi chú nội bộ, giữ mã use case và xem xét tác nhân dịch vụ. |

Kiểm tra khi công bố ngày 13/11 cho thấy PR #15 đã đóng và phần tài khoản, thư viện đang được tiếp tục ở PR #17. PR #14 và PR #17 đang mở, có nội dung mới cần tiếp tục đối chiếu với bản vẽ. Các đầu nhánh được kiểm tra lần lượt là `ed798e7` và `c10864e`. [PR #14](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/pull/14) · [PR #17](https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10/pull/17)

## Các điểm cần nhóm review

- Đồng bộ các use case, kịch bản và quy định với bản đặc tả mới của PR #14, #17.
- Thống nhất mã use case. Bản vẽ dùng U001–U016 từ PR #15 và tạm chuyển U001–U009 của PR #14 thành U017–U025 để tránh trùng mã. U017 và U018 xuất hiện ở hai khung để thể hiện chức năng dùng chung.
- Duyệt cách tách chín hành vi hỗ trợ hoặc tổng quát U026–U034, gồm lọc thời gian, lọc địa điểm, tìm gần đúng, làm rõ yêu cầu, xác nhận đề xuất, điều chỉnh đề xuất, kiểm tra dung lượng, thực hiện yêu cầu qua hội thoại và quản lý ảnh/album qua hội thoại. Các mã này là đề xuất trong bản vẽ.
- Xác nhận ranh giới tích hợp của hai tác nhân dịch vụ. Dịch vụ lưu trữ đám mây và API mô hình ngôn ngữ đang được giả định là nhà cung cấp bên ngoài. Backend, Agent, cơ sở dữ liệu và chỉ mục tìm kiếm được đặt trong phạm vi hệ thống.
- Rà soát các quan hệ `include`, `extend`, chuyên biệt hóa và điều kiện mở rộng theo kịch bản đã thống nhất.

## Cập nhật bản tiếp theo

Tải tệp `usecase.excalidraw` và mở bằng trình chỉnh sửa hỗ trợ Excalidraw để sửa các đối tượng. Xuất lại PNG, SVG và năm ảnh nhóm sau khi chỉnh nội dung. Khi nhóm chốt sơ đồ chính thức, cập nhật trạng thái trong README và nhãn trên các hình, rồi thay các tệp tại cùng đường dẫn để các tài liệu đang tham chiếu tiếp tục sử dụng được.

Bản SVG nhúng phông Patrick Hand. Phông được phân phối theo SIL Open Font License 1.1. [Giấy phép phông](FONT-LICENSE.txt)
