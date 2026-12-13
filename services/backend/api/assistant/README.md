# Hội thoại và đề xuất — Đông Quân

Giai đoạn sau Template3: [thiết kế harness và đánh giá](../../../../docs/PRESENTATION-HARNESS.md).
Khả năng được nối hiện tại là `SEARCH` và `CREATE_ALBUM`; nguồn chung ở `capabilities.py`.

`create_router(AssistantDependencies(service, current_user))` trả router độc lập;
composition root của Cương gắn `/v1`. Route đồng bộ chạy trong thread pool của
FastAPI. Owner luôn lấy từ dependency phiên; payload thừa bị từ chối.

AgentService tuần tự hóa lượt trong cùng hội thoại qua repository/UoW, lưu snapshot
trong RequestStore trước khi ghi cặp tin/state/kết quả. Gửi lại hoặc lưu bù không
gọi lại LLM, search hoặc tính thêm hạn mức. Không khởi tạo trạng thái rỗng khi đọc
lỗi. Thẻ sai vẫn giữ chế độ bổ sung để người dùng sửa và gửi lại.

Kết quả phân tích của LLM đi qua `normalize_intent` trước khi dùng, vì khi chạy với
OpenAI thật (10/12/2026) mô hình đôi khi phân loại lệch. Câu người dùng là căn cứ cuối:
"tạo album X" luôn là tạo album mới tên X; LLM chỉ được xóa điều kiện khi câu có ý bỏ
("bỏ", "không cần", "xóa"...). Thẻ bổ sung không hỏi thông tin không thuộc tác vụ, ví dụ
tạo album mới không đòi chọn album có sẵn. Test tại `tests/assistant/test_intent_guard.py`.

`ContextBuilder` dùng projection theo số lượng/flags, không gửi UUID tài nguyên.
`harness_memory.py` giữ tên album và tối đa 8 checkpoint kết quả; chọn tối đa 3
checkpoint liên quan và 10 tin gần nhất trong ngân sách 4.000 token ước lượng.
Giữ cả cặp user/assistant khi cắt lịch sử. Gateway kiểm ngân sách toàn request riêng.
`HISTORY_RESULT` tham chiếu sequence của checkpoint; backend lấy snapshot theo owner,
kiểm conversation/sequence và quyền ảnh hiện tại. Xác nhận/consent không được suy ra từ memory.

RequestStore tra snapshot ngoài working memory khi hỏi lại lịch sử. `language.py`
chuẩn hóa có/không dấu; `presentation.py` dựng câu hỏi/gợi ý từ state đã kiểm.
Hủy/hoàn tác không cần model, không phục hồi quyền xác nhận. `criteriaMode` và
`selectionMode` là DTO nội bộ cho đổi chủ đề và chọn/thêm/loại ảnh.
Intent lỗi tạm được thử lại tối đa một lần trong ngân sách lượt.

AgentReply v1.1.0 thêm `suggestedMessages` và `recovery` tùy chọn. Lỗi chat hoàn tất
thử lại với ID mới; mất phản hồi vẫn phát lại cùng ID. Confirm/retry album giữ ID gốc.
Kết quả EMPTY xóa focus hiện tại, checkpoint vẫn giữ.

`memory.py` là adapter giao dịch **chỉ dùng kiểm thử**. Nó khóa toàn UoW trong một
tiến trình, không thay adapter PostgreSQL/RequestStore bền vững của Cương.
Các port và yêu cầu ráp được ghi tại [INTEGRATION.md](INTEGRATION.md).

`postgres.py` cung cấp `PostgresConversationRepository` và `PostgresProposalRepository`
trên bảng migration 006 (conversations, messages, conversation_results, action_proposals,
proposal_items), dùng chung connection của `PostgresUnitOfWork`. Hội thoại và đề xuất vì
vậy còn nguyên sau khi khởi động lại; RequestStore bền vững đã nối bằng
`PostgresAssistantRequestStore` trong `composition.py`. Memory mới nằm trong JSONB state,
không thêm trường vào hợp đồng HTTP. Hội thoại cũ không có memory đọc được với giá trị rỗng.
Lượt chat chỉ tải 10 tin gần nhất; GET hội thoại phân trang tại SQL.

`ProposalService` thực hiện U018 qua AlbumService: khóa proposal/version xuyên
các giao dịch, ghi album cùng resultRef rồi từng liên kết cùng tiến độ. Xác nhận
gửi lại không chạy phần lỗi; retry rõ ràng giữ albumId và chỉ xử lý canRetry.
Sửa đề xuất tăng version/hạn dùng và giữ items/snapshot cũ. Mất ảnh trước confirm
yêu cầu duyệt lại; mất sau bắt đầu trả UNAVAILABLE. Mọi adapter của RequestStore
phải dùng chung khóa và bảo toàn các invariant tại `ports.py`.

Chạy từ `services/backend` (không cần `api/main.py`):

```powershell
$env:RUN_LLM_LIVE_TESTS='0'
.venv\Scripts\python -m pytest tests/albums tests/assistant -q
```
