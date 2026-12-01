# LlmGateway

**Đã chạy pytest 02/12/2026 với HTTP giả lập; chưa gọi API thật** (test live chỉ chạy khi có khóa và `RUN_LLM_LIVE_TESTS=1`). `models.LlmGateway` định nghĩa `parseIntent(context)`
và `translateDescription(text)`. Adapter thật là `OpenAIResponsesGateway.from_env()`;
`FixedLlmGateway` nhận các ý định JSON/bản dịch cố định, không suy đoán khi thiếu fixture.

Adapter đọc OPENAI_API_KEY, LLM_MODEL, TRANSLATION_MODEL, LLM_REASONING_EFFORT,
TRANSLATION_REASONING_EFFORT và LLM_TIMEOUT_SECONDS. Khóa không xuất hiện trong repr;
lỗi provider được thay bằng thông báo chung. Không tự retry SDK, không gọi công cụ,
`store=false`, không tạo phiên state ở provider. Model mặc định giữ nguyên thiết kế.
Không thay model khác khi model cấu hình không truy cập được.

`IntentContext` chỉ nhận state và tin nhắn văn bản được định kiểu; không có ảnh, URL,
credentials hay attachment. ContextBuilder của giai đoạn 5 còn cần giới hạn token theo
tokenizer LLM và giữ chỗ phản hồi. Gateway chưa thay thế phần kiểm tra quyền/tham chiếu,
catalog tỉnh hoặc gộp điều kiện ở AgentService. Intent trả danh sách criteriaChanges
để phân biệt khóa không được nói tới và khóa bị xóa bằng null; đây là DTO nội bộ,
không thêm vào hợp đồng HTTP. Không truyền nguyên request HTTP vào gateway.

Chỉ nhận response completed, một message assistant hoàn chỉnh và một output_text
khớp schema Pydantic; refusal, tool call, JSON trùng khóa, thiếu trường, sai enum/ngày
đều bị từ chối. Gateway đồng bộ: gọi từ route `def` hoặc thread pool có giới hạn;
không gọi trực tiếp trên event loop của route `async def`. Composition root đóng client
bằng `close()` lúc shutdown.

Test trong `tests/assistant/test_llm_gateway.py` dùng transport cố định và HTTP mock
của SDK đã cài (httpx2 ở môi trường hiện tại, httpx cho SDK cũ). Test live chỉ chạy khi
có khóa **và** `RUN_LLM_LIVE_TESTS=1`; phiên đêm không bật cờ này và không gọi API thật.
Chưa xác minh model/quyền tài khoản, chất lượng ý định/dịch hoặc timeout thực qua mạng.
