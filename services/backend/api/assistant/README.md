# Hội thoại và đề xuất — Đông Quân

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

`ContextBuilder` nhận TokenCounter được tiêm, tính cả trạng thái/câu mới và tối đa
10 tin trong 4.000 token. Tokenizer dùng trong test chỉ là fake; khi tích hợp phải
tiêm tokenizer tương ứng model. ToolGateway chỉ cho phép search, dùng owner và
permit của lượt chat, origin AGENT, không ghi lịch sử tìm trực tiếp.

`memory.py` là adapter giao dịch **chỉ dùng kiểm thử**. Nó khóa toàn UoW trong một
tiến trình, không thay adapter PostgreSQL/RequestStore bền vững của Cương.
Các port và yêu cầu ráp được ghi tại [INTEGRATION.md](INTEGRATION.md).

`postgres.py` cung cấp `PostgresConversationRepository` và `PostgresProposalRepository`
trên bảng migration 006 (conversations, messages, conversation_results, action_proposals,
proposal_items), dùng chung connection của `PostgresUnitOfWork`. Hội thoại và đề xuất vì
vậy còn nguyên sau khi khởi động lại; RequestStore bền vững (processing_requests) vẫn chờ
adapter của Cương.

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
