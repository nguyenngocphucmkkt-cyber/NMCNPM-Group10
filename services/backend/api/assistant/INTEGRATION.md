# Bàn giao Album và Tác nhân

> Đây là bàn giao có các mục tiến độ lịch sử. Trạng thái sau Template3 và các thay đổi
> harness hiện hành nằm tại [PRESENTATION-HARNESS.md](../../../../docs/PRESENTATION-HARNESS.md)
> và README cùng thư mục; các ghi chú cũ “chờ adapter” không mô tả bản tích hợp hiện tại.

Nguồn: Template2 §3.2.3–3.2.7, §3.2.11, §3.2.13, §3.3, §4.2.9–10 và §4.2.13–18. Hợp đồng tại `contracts/openapi/albums.yaml` và `assistant.yaml` là tài liệu OpenAPI 3.1, dùng JSON hợp lệ trong YAML. Các cổng dưới đây đã được nối bằng adapter thật trong `api/adapters.py` và `api/composition.py`; `RequestStore` dùng `request_store.py`, ánh xạ mã thay thế nằm ở `processing_request_aliases`, khóa ngoại liên miền ở migration 007.

## Cương: nền Backend và schema chung

- Cung cấp `common.yaml#/components/schemas/Error`: object bắt buộc `code: string`, `message: string`, `retryable: boolean`; không lồng trong trường `detail`. HTTP 401/404/409/422/429/503 đều dùng schema này.
- Cung cấp `common.yaml#/components/schemas/RequestStatus`: enum `RUNNING`, `SUCCEEDED`, `PARTIAL`, `FAILED`. Hai hợp đồng chỉ tham chiếu hai schema chung này; `ExecutionResult` hiện thuộc assistant. Khi ghép root, giữ base URL `/v1` đúng một lần.
- `CurrentUser` lấy `owner_id: UUID` từ phiên đã xác minh; dependency xác thực từ chối phiên hết hiệu lực. Body không nhận `ownerId`.
- `RequestStore.begin(owner_id, request_id, operation_input, transaction) -> RequestRecord`: khóa `(owner_id, request_id)`, SHA-256 đầu vào chuẩn hóa, cùng mã khác input trả `IDEMPOTENCY_CONFLICT`/409. Ghi và đọc kết quả bền vững; chia sẻ giữa tất cả module.
- `RequestStore.get(owner_id, request_id, transaction)`, `save(record, transaction)`; `find_proposal(owner_id, proposal_id, version, transaction)` trả yêu cầu chính thức. Unique `(owner_id, proposal_id, proposal_version)` khi proposal khác NULL. Mã mới cho cùng phiên bản trả mã chính thức gốc; cần giữ mapping để mã thay thế không thể dùng cho đầu vào khác.
- `UnitOfWork.transaction() -> ContextManager[Transaction]` và khóa request, proposal, conversation trên cùng connection. Album + resultRef cùng transaction; mỗi liên kết + tiến độ mục + trạng thái proposal cùng transaction. Không dùng store in-memory trong bản demo nhiều tiến trình hoặc sau restart.
- `RateLimiter.acquire(owner_id) -> Permit`, `release(permit)`: hạn mức chung U016/U017, 10 lượt mới/phút và 1 đang chạy. acquire sau idempotency, release mọi nhánh. Permit của hội thoại được truyền tới SearchPort và không acquire lần hai. HTTP 429 cần `Retry-After` do bộ ráp bổ sung.
- Đăng ký các `create_router(deps)` khi module có implementation. `GET /v1/requests/{requestId}` và SSE là của Cương, không được định nghĩa trùng trong router assistant; dùng `ExecutionResult` của hợp đồng để tra tiến độ U018.
- `POST /v1/assistant/requests/{requestId}/retry` do Quân xử lý nghiệp vụ; body requestId phải khớp path và chỉ tiếp tục yêu cầu gốc đã xác nhận. Không tự retry khi GET hoặc gửi lại confirm.

## Phúc: đọc ảnh và quyền

- `PhotoReadPort.require_available(owner_id: UUID, photo_ids: Sequence[UUID], transaction) -> None`: kiểm tra toàn bộ ảnh còn tồn tại, ACTIVE và thuộc owner dưới cùng transaction/khóa bảo vệ với xóa. Không đòi metadata/OCR/embedding thành công khi thêm album. ID không khả dụng trả lỗi chung, không tiết lộ chủ khác.
- `PhotoReadPort.available_ids(owner_id, photo_ids, transaction) -> set[UUID]`: cho đọc lịch sử, tách ảnh không còn khả dụng; cấp URL mới qua `PhotoUrlSigner.sign(owner_id, photo_id)`, không lưu URL vào state/snapshot.
- Không thay quota hoặc nhân bản tệp khi tạo/xóa album hoặc thêm/gỡ liên kết.
- Ảnh mất quyền/tồn tại trước confirm phải yêu cầu duyệt lại phạm vi; mất ảnh sau khi bắt đầu ghi tiến độ là mục `UNAVAILABLE`, `canRetry=false`. Lỗi I/O tạm thời là `FAILED`, `canRetry=true`.

## Huy: tìm kiếm và ngữ cảnh

- `SearchPort.search(owner_id, criteria, *, origin="AGENT", permit) -> SearchResult`: không lưu `search_records`, không tính lượt lần hai; giữ thứ tự ID, tối đa 100; status `COMPLETE/PARTIAL/EMPTY/FAILED`, phạm vi thiếu và lỗi nguồn. Chỉ dùng kết quả PARTIAL cho đề xuất sau khi có đồng ý rõ.
- `criteria` trên dây là `contentText,ocrKeyword,timeType,dateFrom,dateTo,provinceCode`; patch chỉ thay khóa được gửi; null xóa điều kiện. Date validation và tỉnh dùng cùng quy tắc U016. `timeType` mặc định `UPLOADED`.
- `TokenCounter.count(text: str) -> int`: tokenizer tương ứng LLM để giới hạn 4.000 token context, tổng state/câu mới/tối đa 10 tin gần nhất. Không dùng tokenizer PE-Core 32 token cho giới hạn context LLM.
- Hợp đồng CriteriaPatch được ghi cục bộ để module độc lập; trước khóa v1 cần đối chiếu schema của Huy. Không dịch OCR, tên tỉnh hoặc ngày.
- Android: Huy cung cấp Gradle shell và dependency/navigation trước khi Quân thêm package feature. Không tạo Gradle hoặc sửa core từ nhánh này.

## Migration 007: FK liên miền Cương cần ghép

Migration 004/006 đã chạy test trên PostgreSQL 17 (schema test ngẫu nhiên) ngày 02/12/2026; chưa áp lên DB demo. Danh sách dưới đây dành cho migration 007:

- `albums.owner_id -> users.user_id`; `album_photos.photo_id -> photos.photo_id ON DELETE CASCADE`; kiểm tra ảnh/album cùng chủ bằng ràng buộc hoặc trigger dùng schema ảnh chính thức. T2 không có owner_id trên album_photos, không tự thêm cột.
- `conversations.owner_id` và `action_proposals.owner_id -> users.user_id`.
- `conversation_results.photo_id -> photos.photo_id ON DELETE SET NULL`, cùng owner với hội thoại; giữ `photo_id_history` bất biến và bằng photo_id khi khác NULL.
- `processing_requests.conversation_id -> conversations.conversation_id ON DELETE SET NULL`, cùng owner; `(owner_id,proposal_id) -> action_proposals(owner_id,proposal_id) ON DELETE RESTRICT`. Unique phiên bản xác nhận trên processing_requests như §4.2.18.
- Request input/result JSONB, `result_ref` bất biến và transaction với album/tiến độ do Cương ráp theo §4.2.18. Không tự tạo bảng processing_requests trong migration của Quân.

## Quy ước endpoint và các điểm cần review

- T2 mô tả nghiệp vụ, chưa chốt HTTP route. `getConversation`, requestId cho sửa/hủy và route retry riêng là chi tiết đề xuất phục vụ mất mạng; không thay quy tắc T2. Các trường chọn trên giao diện và đồng ý dùng kết quả một phần được gửi kèm lượt chat.
- Thẻ sau hai lần hỏi dùng kind `CLARIFICATION` và trường `conditionCard` trên AgentReply, giữ nhóm loại tin nhắn hỏi lại theo §4.2.14. `ProposalSnapshot` chứa `proposalId,version,actionType,parameters,targets,expiresAt` theo cấu trúc T2, tách khỏi DTO đề xuất hiện tại.
- Tên có thể trim về rỗng: schema kiểm tra có ký tự khác khoảng trắng, service vẫn phải trim/kiểm tra Unicode và giới hạn 255 sau trim. Mở tài nguyên ngoài owner luôn 404.
- Fixture dùng UUID cố định I/P/R1/R2/A1 khác nhau; handoff chỉ định ký hiệu, không cho giá trị UUID cụ thể. Các ví dụ chọn bộ `00000000-0000-4000-8000-000000000001` đến `...000015` để bàn giao chung; từng lượt dùng requestId riêng, không tái dùng R1 upload cho thao tác khác. Bảng mã ở README thư mục ví dụ assistant.
- Trạng thái triển khai: hợp đồng/ví dụ, migration 004/006, fixture/đặc tả 10 ca, module Album trực tiếp và LlmGateway đã chạy pytest ngày 02/12/2026 (130 đạt trên PostgreSQL 17, 1 test LLM thật bỏ qua). Album có router/service, repository memory/PostgreSQL; LLM có adapter Responses và cố định, chưa gọi API thật. Chưa ráp adapter thật của các owner khác. Hội thoại (AgentService, ContextBuilder, ToolGateway) và ProposalService đã triển khai với repository bộ nhớ (chỉ để kiểm thử) và PostgreSQL cho hội thoại/đề xuất (giai đoạn 7); RequestStore (gồm `pending_turns`, `proposal_lock`, request CONFIRM_ALIAS/CONFIRM_REVIEW) vẫn là bản nhớ, chờ processing_requests bền vững của Cương.

## Chi tiết ráp migration 004/006

- Runner của Cương cung cấp giao dịch toàn migration. 006 cần hàm `albums_valid_name` của 004. Không chạy migration thử trên DB demo; test trong `tests/albums/test_migrations.py` tạo schema ngẫu nhiên riêng trên TEST_DATABASE_URL rồi dọn chính schema đó.
- Cột thời gian hiện dùng `timestamptz` để giữ đúng thời điểm và trả ISO 8601 có múi giờ; T2 ghi kiểu tổng quát TIMESTAMP. Khi ráp cần thống nhất với driver chung và chuyển JSONB state/snapshot sang UTC+7 như T2; không phụ thuộc timezone mặc định của DB.
- Tên album lưu sau trim bằng đúng tập Unicode whitespace của Python `str.strip()`, `COLLATE "C"` bảo đảm unique phân biệt hoa/thường và dấu. Không thêm normalized_name/updated_at/owner_id trên album_photos.
- Enum DB dùng mã tiếng Anh; payload/state/snapshot DB dùng snake_case theo T2, API dùng camelCase. Các mã action dự kiến: CREATE_ALBUM, CREATE_EMPTY_ALBUM, RENAME_PHOTO, RENAME_ALBUM, ADD_PHOTOS, REMOVE_PHOTOS, DELETE_PHOTO, DELETE_ALBUM. Chưa công bố thêm endpoint cho luồng bổ sung.
- Constraint trigger nội bộ trì hoãn đến cuối giao dịch để cho ghi cặp tin/state/latest_reply/results và proposal/items cùng UoW. Service vẫn phải khóa/CAS, kiểm tra quyền hiện tại, expire 30 phút, supported province, đồng bộ trạng thái proposal với request, và vô hiệu đề xuất cũ khi đổi tác vụ/xóa hội thoại.
- Khi sửa đề xuất: tăng version đúng một, chèn các mục của version mới; không UPDATE/DELETE mục lịch sử. Khi ghi message proposal: chèn items trước message snapshot; snapshot DB dùng proposal_id/version/action_type/parameters/targets/expires_at. Lưu bù lượt cũ phải đối chiếu snapshot với result.turn bền vững, không dựng lại payload từ phiên bản hiện tại.
- Trước dọn message mới nhất của hội thoại còn bản ghi, cập nhật latest_reply_id=NULL cùng state_version tăng trong UoW xóa. Dấu deleted_at không được đặt lại NULL. Message/state/results không nhận phản hồi đến muộn; đó vẫn là điều kiện service phải thực thi.
- 007 bổ sung kiểm tra proposal_items target cùng owner khi thêm, JSON state reference cùng owner/hội thoại, quyền conversation_results khi ghi và tính bất biến result_ref/input của processing_requests; 006 không đọc bảng của owner khác.
- Đã soạn thêm test PostgreSQL cho snapshot sau sửa/lưu bù, giữ mục phiên bản cũ, rollback sửa rỗng, dọn hội thoại/cascade và cập nhật latest_reply cùng danh sách kết quả. Các test này đạt trên PostgreSQL 17 ngày 02/12/2026. Provenance snapshot cũ từ result.turn, khóa confirm đồng thời và trạng thái/resultRef chính thức vẫn cần kiểm ở service/RequestStore, không được suy ra từ các test migration này.

## Port Album trực tiếp đã soạn trong giai đoạn 3

Các chữ ký thực tế ở `api/albums/ports.py`, chưa phải adapter các owner đã cung cấp:

- Cương tiêm `CurrentUser(owner_id: UUID)` bằng dependency xác minh phiên; `AlbumDependencies(service, current_user)` và `create_router(deps)` trả APIRouter với prefix `/albums`. Composition root gắn prefix `/v1` một lần. Không sửa `api/main.py` trong nhánh Quân.
- `UnitOfWork.transaction(*, read_only=False)` trả context manager connection; `savepoint(transaction)` cho rollback toàn bộ album/liên kết trực tiếp nhưng giữ reservation/lỗi của request ngoài savepoint. PostgreSQL write READ COMMITTED, read REPEATABLE READ/READ ONLY. Factory của PostgresUnitOfWork phải trả connection mới/idle; có thể dùng pool context. Không cung cấp connection đang có giao dịch ngoài để tránh SET TRANSACTION sai thời điểm.
- `RequestStore.begin(owner_id, request_id, operation_input, transaction) -> RequestRecord` giữ khóa kể cả key chưa tồn tại. Input theo T2 gồm action_type/targets/parameters/proposal, SHA-256 từ JSON UTF-8 sort_keys, ensure_ascii=false, separators không khoảng trắng. So cả input lẫn hash; trùng ID khác input trả IDEMPOTENCY_CONFLICT/409; bản incomplete đã commit phải trả REQUEST_IN_PROGRESS/409, không cấp quyền thực hiện lại.
- `RequestRecord` là DTO gồm owner_id/request_id/fingerprint/operation_input/result/http_status. `save(record, transaction)` ghi response thành công/lỗi bất biến. Adapter của Cương ánh xạ vào processing_requests.input/input_hash/result/status/result_ref theo T2; **không cần thêm cột http_status**. Lỗi lưu request phải rollback album và liên kết. Lỗi nghiệp vụ được lưu sau rollback savepoint và được phát lại khi gửi cùng mã. Retry rõ ràng cho FAILED/PARTIAL là luồng riêng, POST tạo không tự chạy lại.
- PhotoReadPort vẫn nhận cùng connection và bảo vệ ảnh với xóa đến commit; ảnh ACTIVE được chọn dù xử lý metadata/OCR/vector chưa xong. Không có adapter thật của Phúc trong nhánh này. Repository PostgreSQL chỉ quản lý bảng 004, không thay kiểm quyền ảnh bằng FK chưa có.
- Test module có app riêng và fake phiên/ảnh/request/UoW; ca concurrency memory chỉ kiểm điều phối trong một tiến trình. Test PostgreSQL repository/rollback/savepoint/paging dùng schema ngẫu nhiên, skip nếu thiếu DSN; chưa kiểm được request guard thật hoặc race/restart nhiều tiến trình.

Tên có NUL bị từ chối 422 trước khi ghi vì PostgreSQL text không biểu diễn NUL; quy tắc trim/độ dài/phân biệt hoa và dấu giữ nguyên. Không thêm chuẩn hóa tên hay cột dữ liệu mới.

## LlmGateway đã soạn trong giai đoạn 4

- `api/integrations/llm/models.py`: interface đúng hai phương thức parseIntent/translateDescription; IntentContext chỉ chứa state và văn bản, không nhận ảnh/URL/credentials. ParsedIntent là DTO nội bộ gồm task, criteriaChanges, references, missingInfo, outOfScope, albumName. Danh sách criteriaChanges giữ khác biệt giữa khóa không thay đổi và xóa bằng null; AgentService chưa được viết để gộp/resolve/validate catalog.
- `gateway.py`: OpenAIResponsesGateway đọc đủ bảy biến cấu hình; dùng SDK Responses đang cài, text.format JSON Schema strict, store=false, timeout cấu hình, max_retries=0, không tools. Chỉ nhận kết quả completed, không refusal/tool call, JSON không trùng khóa, đúng schema/kiểu/giá trị. Lỗi được che nội dung provider và không trở thành ý định/bản dịch hợp lệ. Model mặc định vẫn gpt-6-luna/none theo quyết định, chưa gọi thật để kiểm quyền.
- Gateway đồng bộ phải chạy trong thread pool có giới hạn (hoặc route `def`), không chặn event loop. ContextBuilder 4.000 token/10 tin, 512 token phản hồi và tokenizer tương ứng LLM vẫn thuộc giai đoạn 5. Huy cung cấp TokenCounter; Cương đóng client lúc shutdown qua close().
- Test transport giả, HTTP mock SDK, invalid/refusal/timeout/provider errors/config và adapter cố định đã soạn. Test live đòi cả OPENAI_API_KEY và RUN_LLM_LIVE_TESTS=1; phiên đêm không bật cờ, không gọi mạng thật. Chưa có kết quả runtime hoặc bằng chứng chất lượng.

## Giai đoạn 5–6: port hội thoại và xác nhận

- `ports.py` công bố IntentParser, TokenCounter, CriteriaValidator (Huy), SearchPort (Huy), RateLimiter (Huy/Cương), PhotoAccessPort (Phúc). ConversationRepository/ProposalRepository thuộc Quân; RequestStore bền vững thuộc Cương. Memory là adapter kiểm thử một tiến trình.
- `AssistantRequestStore.get/pending_turns` đọc snapshot lượt theo owner/conversation trong cùng transaction, thứ tự xử lý gốc. Có thể trả cả lượt đã lưu; append idempotent theo requestId. Lưu bù trước lượt mới; không tính quota hoặc gọi lại công cụ.
- SearchPort nhận origin=AGENT và permit đã acquire; adapter của Huy không acquire thêm hoặc ghi lịch sử trực tiếp. Lỗi dự kiến của adapter chuyển thành AssistantError.
- DTO/tin nhắn camelCase phải ánh xạ sang snake_case và result.turn của T2. Chưa nghiệm thu restart/nhiều tiến trình hoặc DB end-to-end.
- `ExecutionRequestStore.proposal_lock(owner, proposalId, version)` giữ khóa xuyên các giao dịch đơn vị của confirm/retry. Cương cần cung cấp khóa dùng chung nhiều worker (ví dụ session advisory lock bằng connection riêng, giải phóng ở finally); không bọc các đơn vị trong một transaction ngoài. Các mutation khác khóa request → conversation → proposal. Khóa execution lấy trước giao dịch; các unit tiến độ khóa request → proposal. Không lấy request của lượt khác sau khóa conversation: pending_turns chỉ đọc snapshot, không khóa các request đó.
- `find_proposal/bind_proposal` ánh xạ duy nhất owner/proposal/version sang request chính thức dưới khóa; unique DB vẫn bắt buộc. `update_execution` chỉ đổi tiến độ/trạng thái/turn, giữ input/hash/resultRef và các mục đã thành công/không khả dụng. Adapter phải khóa request khi get trong giao dịch ghi, bảo đảm album+resultRef và từng link+item+proposal status nguyên tử.
- Mã confirm thứ hai được lưu thành request loại CONFIRM_ALIAS với proposal=NULL, parameters chứa confirmedProposal và officialRequestId. Nó không chiếm unique proposal/version; replay tra tiến độ mới của request gốc. Cương cần duyệt ánh xạ này trước ráp, không thêm bảng/cột ngoài T2. GET request của alias cũng phải phân giải về request chính thức.
- Xác nhận mới loại ảnh mất trước khi thực thi bằng phiên bản mới, trả PROPOSAL_REVIEW_REQUIRED/409 để duyệt lại; nếu tất cả mất trả EMPTY_SELECTION/400, giữ bản hiện tại, không tạo album rỗng. Câu trả lời này được lưu theo requestId (request CONFIRM_REVIEW, proposal=NULL) nên gửi lại cùng mã nhận đúng lỗi cũ. Ảnh mất sau bắt đầu là UNAVAILABLE/canRetry=false. Hết hạn chờ không dừng tiến độ đã xác nhận.
- Kết quả confirm được buffer thành result.turn trước append; lỗi lưu hội thoại không thực thi lại album. Retry giữ snapshot phản hồi cũ bất biến, tiến độ hiện tại đọc từ GET request/SSE. Hội thoại đã xóa không được tạo lại. Retry rõ ràng tiếp tục được bản RUNNING còn sót (đã giữ khóa execution thì không còn lần chạy nào khác); tự phục hồi sau restart vẫn cần chính sách recovery/lease của Cương; không tự retry qua GET/confirm.

## Giai đoạn 7: lưu hội thoại và đề xuất bằng PostgreSQL

- `postgres.py`: `PostgresConversationRepository(photos=None)` cài `get/insert/append_turn/update_state`; `PostgresProposalRepository` cài `get/put/pending`. `transaction` là connection psycopg của `PostgresUnitOfWork` (api/albums/postgres.py); repository không tự commit. Không đổi migration 004/006.
- Ánh xạ: domain/API camelCase ↔ DB snake_case cho `state`, `payload`, `proposal_snapshot`; `GET_INFO` lưu là `INFO`. Thời gian đọc ra đổi về UTC+7. State sai cấu trúc báo lỗi, không trả state rỗng.
- `lock=True` là `SELECT … FOR UPDATE` trên dòng hội thoại/đề xuất; thứ tự khóa vẫn request → conversation → proposal.
- `append_turn` khóa hội thoại, dùng `Conversation.append` để kiểm tra requestId đã lưu, `deleted_at` và CAS `state_version`, rồi ghi cặp tin, state, `state_version`, `latest_reply_id` và thay `conversation_results` trong một savepoint nội bộ. Lỗi SQL ở bước này thành `CONVERSATION_SAVE_FAILED`/503 retryable, giao dịch ngoài vẫn dùng được nên snapshot trong RequestStore được giữ để lưu bù. `update_state` chỉ đổi state/updated_at bằng CAS, không động vào tin nhắn/kết quả.
- `put` ghi đề xuất mới cùng mục phiên bản 1; cùng version chỉ đổi status/updated_at (mục/payload/hạn khác → `PROPOSAL_VERSION_CONFLICT`); version + 1 cập nhật dòng hiện tại rồi chèn mục mới. Không UPDATE/DELETE `proposal_items`. Trùng đề xuất PENDING trong hội thoại → `PROPOSAL_CONFLICT`/409. Domain hiện chỉ ánh xạ `CREATE_ALBUM`/`CREATE_EMPTY_ALBUM`; loại khác trả `ACTION_NOT_SUPPORTED`.
- Phúc: truyền `PhotoAccessPort` vào `PostgresConversationRepository(photos)` để `conversation_results.photo_id` chỉ nhận ảnh còn khả dụng (mất quyền/đã xóa → NULL, giữ `photo_id_history`). Khi migration 007 thêm FK `photo_id -> photos`, bắt buộc tiêm port này.
- Cương: `processing_requests`, `AssistantRequestStore`/`ExecutionRequestStore` (gồm `pending_turns`, `proposal_lock` bằng advisory lock, `bind_proposal`, `update_execution`) vẫn là bản nhớ, chưa bền vững. Bộ ráp phải cho RequestStore dùng cùng connection/giao dịch với hai repository này.
- Chưa có thao tác xóa hội thoại trong port; khi thêm phải khóa, đặt `deleted_at`, tăng `state_version` và cho đề xuất chờ hết hiệu lực cùng giao dịch (T2 §4.2.13).
- Test `tests/assistant/test_postgres_assistant.py` chạy luồng thật trên schema ngẫu nhiên (bỏ qua khi thiếu TEST_DATABASE_URL): hỏi tiếp giữ điều kiện, thẻ sau hai lần hỏi, sửa đề xuất giữ mục/snapshot cũ, hủy, đổi tác vụ, xác nhận, một phần và thử lại, khóa FOR UPDATE, CAS/xóa, và đọc lại sau khi dựng service mới trên cùng schema. RequestStore trong test là bản nhớ commit cùng giao dịch PostgreSQL.

## Sửa sau review U017/U018 (03/12/2026)

- State JSONB có thêm hai khóa nội bộ `focus_search_status` (COMPLETE/PARTIAL/EMPTY/null, trạng thái lượt tìm đã tạo `focus_photo_ids`) và `awaiting_conditions` (thẻ bổ sung đã hiển thị). Hai khóa không thuộc `ConversationState` trên API; snapshot lượt mang chúng trong `result.turn.internal`. CHECK của 006 cho phép khóa thêm; cần Cương/leader duyệt vì §4.2.13 chưa liệt kê.
- Đồng ý dùng kết quả một phần dựa trên `focus_search_status` đã lưu, không quét `pending_turns`. focus chỉ đổi khi có kết quả tìm mới (FAILED giữ danh sách cũ), đề xuất đổi hoặc đổi tác vụ; tham chiếu vị trí vượt danh sách chỉ hỏi lại.
- Thân lượt chạy trong `uow.savepoint`: lượt lỗi (LLM, công cụ, đề xuất) không để lại việc vô hiệu/hết hạn đề xuất. `pendingProposalId` đã hết hạn/không còn chờ được bỏ (ghi EXPIRED) để lập đề xuất mới.
- Trước khi acquire permit/gọi LLM: `submitConditions` khi chưa hiện thẻ trả 409 CONDITIONS_NOT_EXPECTED; `selectedPhotoIds` lặp/quá 100 trả 422, ảnh hoặc `selectedAlbumId` không thuộc owner trả 404. Thẻ chỉ nhận trường của tác vụ hiện tại, trường khác vào `fieldErrors`. ALBUM chỉ thỏa khi album còn thuộc owner.
- Mỗi đơn vị thực thi U018 (album, từng ảnh, kết quả cuối) bắt mọi lỗi và ghi FAILED/mục FAILED/PARTIAL kèm lỗi tạm thời bằng giao dịch mới; mã mới `EXECUTION_INTERRUPTED`/503 retryable cho lỗi ngoài dự kiến. Retry trả 409 `NOT_RESUMABLE` theo ví dụ hợp đồng, trả lại kết quả đã lưu khi đã SUCCEEDED, và phân giải mã alias về request chính thức như `get_result`.
