# Hướng dẫn cộng tác

Tài liệu này đưa ra quy ước làm việc Git/GitHub ban đầu cho Group 10. Nhóm có thể thống nhất điều chỉnh khi cần; các quy ước này không thay thế yêu cầu chính thức của môn học.

## Jira và công việc

- Tạo hoặc cập nhật task trên Jira để theo dõi người phụ trách, tiến độ và kết quả.
- Khi một thay đổi liên quan đến Jira task, ghi mã task và liên kết trong tên branch, commit hoặc Pull Request khi phù hợp.
- Không tự tạo mã dự án hay URL Jira nếu nhóm chưa cung cấp; dùng liên kết task thực tế.

## Branch

Tạo branch riêng cho một task hoặc thay đổi có phạm vi rõ ràng. Gợi ý tiền tố:

- `feature/<jira-key>-<mo-ta-ngan>` cho chức năng
- `fix/<jira-key>-<mo-ta-ngan>` cho sửa lỗi
- `docs/<jira-key>-<mo-ta-ngan>` cho tài liệu
- `chore/<mo-ta-ngan>` cho công việc bảo trì

Ví dụ: `docs/ABC-12-update-contributing`. Nếu chưa có Jira task, bỏ phần mã task thay vì tự đặt mã giả.

## Commit

- Commit các thay đổi liên quan với nhau; tránh gom nhiều task độc lập vào một commit.
- Viết tiêu đề ngắn, mô tả hành động và nội dung thay đổi. Có thể dùng dạng `docs: add contribution guide` hoặc `fix: handle empty search`.
- Đính kèm mã Jira khi có, ví dụ `docs: update proposal notes (ABC-12)`.
- Không đưa secrets, dữ liệu cá nhân hoặc file tạm vào commit.

## Pull Request và review

- Mở Pull Request từ branch làm việc tới nhánh đích mà nhóm đã thống nhất.
- Mô tả mục đích, nội dung thay đổi, Jira task liên quan và cách đã kiểm tra; nêu rõ phần chưa hoàn tất nếu có.
- Tự kiểm tra diff và checklist trong mẫu Pull Request trước khi đề nghị review.
- Chọn reviewer là thành viên phù hợp; reviewer đọc thay đổi, kiểm tra ảnh hưởng và để lại nhận xét cụ thể. Tác giả xử lý hoặc phản hồi từng nhận xét trước khi nhóm quyết định merge.
- Không tự coi một Pull Request là đã được chấp thuận khi chưa có quy trình merge được nhóm thống nhất.

## Bằng chứng đóng góp

Mỗi thành viên cần giữ bằng chứng trung thực, có thể đối chiếu về phần việc của mình:

- Git history với commit có nội dung và tác giả rõ ràng.
- Jira task thể hiện người phụ trách, tiến độ và liên kết tới Pull Request hoặc commit khi phù hợp.
- Pull Request, trao đổi review và các tài liệu/bản bàn giao liên quan.
- Báo cáo hoặc sản phẩm chung cần ghi nhận vai trò thực tế của từng người theo yêu cầu môn học.

Không tạo commit thay người khác hoặc ghi nhận công việc chưa thực hiện. Lưu trữ và định dạng báo cáo đóng góp theo hướng dẫn chính thức của môn học.