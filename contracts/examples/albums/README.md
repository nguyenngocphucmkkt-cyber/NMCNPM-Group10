# Ví dụ Album v1

Mỗi endpoint có file `.success.json` và `.error.json` chứa body phản hồi thuần JSON; endpoint ghi dữ liệu có thêm `.request.json`. Response schema được khai báo trong `contracts/openapi/albums.yaml`. Ví dụ độc lập, không phải kết quả chạy thật.

`createAlbum` dùng requestId `00000000-0000-4000-8000-000000000013`. Album A1 là `...000005`, ảnh P là `...000002`. Không dùng lại mã yêu cầu upload R1 (`...000003`) để tạo album trực tiếp. Xác nhận qua tác nhân dùng R2 (`...000004`) và album A1 trong bộ ví dụ assistant.

`listAlbums` và `getAlbum` trả trang tối đa 30 mục; owner lấy từ phiên, không nhận trong body. `photoIds` cần được mở/cấp URL qua API ảnh theo quyền hiện tại.

Thao tác bổ sung trên album A1, mỗi thao tác một requestId riêng: `renameAlbum` (`PATCH /albums/{albumId}`, U012) dùng `...000020`; `deleteAlbum` (`DELETE /albums/{albumId}`, U014) dùng `...000021`; `addAlbumPhotos` (`POST /albums/{albumId}/photos`, U013) dùng `...000022` với ảnh P2 `...000024` mới và P đã có nên P vào `skippedPhotoIds`; `removeAlbumPhotos` (`DELETE /albums/{albumId}/photos`, U013) dùng `...000023`. Hai endpoint DELETE nhận body JSON có `requestId`.
