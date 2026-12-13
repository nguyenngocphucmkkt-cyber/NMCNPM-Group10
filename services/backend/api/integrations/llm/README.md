# LlmGateway

Thiết kế hiện hành: [harness cho presentation](../../../../../docs/PRESENTATION-HARNESS.md).
Test gateway dùng HTTP giả; test live chỉ chạy khi có khóa và `RUN_LLM_LIVE_TESTS=1`.
`models.LlmGateway` định nghĩa `parseIntent(context)`
và `translateDescription(text)`. Adapter thật là `OpenAIResponsesGateway.from_env()`;
`FixedLlmGateway` nhận các ý định JSON/bản dịch cố định, không suy đoán khi thiếu fixture.

Adapter đọc OPENAI_API_KEY, LLM_MODEL, TRANSLATION_MODEL, LLM_REASONING_EFFORT,
TRANSLATION_REASONING_EFFORT, LLM_TIMEOUT_SECONDS, LLM_INPUT_TOKEN_BUDGET và
LLM_MAX_OUTPUT_TOKENS. Khóa không xuất hiện trong repr;
lỗi provider được thay bằng thông báo chung. Không tự retry SDK, không gọi công cụ,
`store=false`, không tạo phiên state ở provider. Model mặc định giữ nguyên thiết kế.
Không thay model khác khi model cấu hình không truy cập được.

`LlmIntentParser` thử lại tối đa một lần khi lỗi transport/timeout/provider tạm thời;
không retry refusal, lỗi cấu hình hoặc schema. SDK vẫn `max_retries=0`. Intent thêm
`criteriaMode`/`selectionMode` nội bộ. Schema gửi provider bắt buộc mọi property;
fixture cũ vẫn đọc được qua giá trị mặc định.

`IntentContext` nhận state đã chiếu thành counts/flags, checkpoint và tin nhắn văn bản;
không có UUID tài nguyên, ảnh, credentials hay attachment. ContextBuilder giới hạn
4.000 token ước lượng; gateway kiểm thêm ngân sách toàn instructions + input + schema,
cấu hình output riêng. Ước lượng theo byte UTF-8/2, chưa phải tokenizer chính xác.
Gateway không thay thế phần kiểm tra quyền/tham chiếu,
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
Các test giả không xác minh chất lượng model hoặc timeout thực qua mạng.
Bộ eval `tools/evaluate_harness.py --live-llm` chỉ bật khi chủ động gọi LLM thật,
không cần host Backend; các phụ thuộc khác vẫn tổng hợp.

`HARNESS_TELEMETRY=1` phát metadata thời gian, token usage và loại thao tác đến logger
`photo_harness`; mặc định tắt. Không ghi nội dung chat, ảnh hoặc credentials.
Observer tùy chọn nhận cùng metadata cho bộ eval. Runtime giới hạn số model/tool call
và thời gian mỗi lượt; timeout LLM thu hẹp theo ngân sách thời gian còn lại.
