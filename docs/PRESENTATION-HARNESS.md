# Photo assistant harness — Preparation for Presentation

Branch `feature/preparation-for-presentation`, bắt đầu từ `dev` sau PR #36.
Không tiếp tục Template hoặc nhật ký AI. Không cần host để chạy kiểm tra logic offline.

## Cơ sở thiết kế

Tham khảo các nguyên tắc công khai, điều chỉnh cho nghiệp vụ ảnh:

- [Codex agent loop](https://openai.com/index/unrolling-the-codex-agent-loop/):
  harness điều phối model, công cụ và kết quả; quyền thực thi nằm trong runtime.
- [Anthropic: context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents):
  chọn context cần thiết, compaction và memory nằm ngoài cửa sổ model.
- [Anthropic: long-running harnesses](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents):
  lưu trạng thái có cấu trúc để tiếp tục công việc qua nhiều cửa sổ ngữ cảnh.

Áp dụng thiết kế cho nghiệp vụ ảnh; không thêm shell/MCP vào ứng dụng người dùng.

```mermaid
flowchart LR
    U[Yêu cầu + lựa chọn UI] --> C[ContextBuilder]
    M[Memory tác vụ + checkpoint] --> C
    C --> L[LLM phân tích ý định]
    L --> G[Kiểm schema + khả năng + tham chiếu]
    G --> R[Khôi phục kết quả cũ hoặc tìm kiếm]
    R --> P[Đề xuất album]
    P --> H[Người dùng xác nhận phiên bản]
    H --> A[AlbumService]
    R --> M
```

## Đã triển khai

| Thành phần | Hành vi |
|---|---|
| Memory tác vụ | Tên album được lưu qua lượt hỏi bổ sung; đổi tác vụ xóa tên; edit/clear proposal cập nhật memory |
| Context | Counts/flags thay UUID, lựa chọn UI hiện tại được đưa vào projection, tối đa 10 tin; giữ nguyên cặp hỏi/đáp |
| Compaction theo miền | Tối đa 8 checkpoint kết quả gồm điều kiện, tên album, số ảnh, trạng thái và sequence; chọn tối đa 3 theo từ khóa/độ mới |
| Recall | Tra snapshot ngoài working memory theo owner/conversation, tối đa 8 ứng viên, hỗ trợ không dấu; kiểm sequence/quyền ảnh, hỏi lại nếu nhiều kết quả cùng khớp |
| Khả năng | `SEARCH`, `CREATE_ALBUM` là nguồn chung cho prompt và runtime; tác vụ khác báo chưa hỗ trợ và không thay state |
| Giới hạn | 3 model call (intent + tối đa một retry lỗi tạm + dịch), 2 tool call; deadline 90 s kiểm giữa các bước, timeout LLM thu hẹp theo thời gian còn lại; không retry writes |
| Ngân sách token | Context 4.000 token ước lượng; toàn request kiểm riêng instructions + input + schema; output cấu hình riêng |
| Persistence | Memory nội bộ nằm trong JSONB state/snapshot, giữ theo transaction và CAS; HTTP state không đổi; đọc tương thích dữ liệu cũ |
| Truy vấn | Lượt chat/append/proposal sync chỉ tải 10 tin gần nhất; API đọc lịch sử dùng LIMIT/OFFSET tại SQL |
| Đo vận hành | Metadata stage, duration, usage thực (khi provider trả), số bước; logger mặc định tắt, không ghi nội dung ảnh/chat/credentials |
| Đánh giá | 17 hành trình offline/opt-in LLM thật; chọn ca/lặp nhiều lần; report có digest code/suite, kết quả từng ca, p50/p95 và token thực nếu có |

Compaction này giữ sự kiện có cấu trúc, không phải bản tóm tắt LLM của mọi câu nói.
Không xóa tin nhắn gốc. Working memory giữ 8 checkpoint; snapshot cũ hơn được truy xuất
có chọn lọc trong cùng hội thoại. Không hứa hiểu mọi cách diễn đạt hoặc nhớ sở thích
xuyên hội thoại. Không suy ra consent/quyền từ checkpoint.
Một kết quả PARTIAL được gọi lại vẫn cần đồng ý dùng kết quả một phần; tạo album vẫn
cần xác nhận proposal/version hiện tại. Ảnh bị xóa hoặc tham chiếu sai phải tìm/chọn lại.

## Kiểm tra không cần host

Từ gốc checkout, dùng Python đã cài dependency Backend và pytest. PowerShell:

```powershell
$env:PYTHONPATH="$PWD;$PWD/services/backend"
$env:RUN_LLM_LIVE_TESTS='0'
python -m pytest -c services/backend/pyproject.toml --confcutdir=services/backend/tests/assistant services/backend/tests/assistant --ignore-glob=*postgres* --ignore=services/backend/tests/assistant/test_llm_live.py -q
python tools/evaluate_harness.py
```

`--confcutdir` kiểm riêng module mà không nạp fixture tích hợp DB chung.
Offline eval chạy đúng AgentService/ProposalService, nhưng LLM là JSON cố định và
search/storage/accounts là dữ liệu tổng hợp. Kịch bản tên album còn xác nhận tạo
album và kiểm số liên kết trong sandbox. Latency offline không đại diện model thật.
Report in ra stdout; `--output <path.json>` lưu kết quả mới, không dùng thư mục báo cáo môn.
`--list` liệt kê ca mà không tạo gateway; `--only <id>` chọn ca trước khi gọi API.
Lỗi một trial được ghi bằng mã lỗi, không làm mất kết quả các trial còn lại.

Khi đã có khóa trong môi trường và chủ động cho phép gọi API:

```powershell
python tools/evaluate_harness.py --live-llm --repeats 3 --output tmp/harness-live.json
```

Lệnh này có phí API, không tự đọc/in khóa và không cần host Backend. Chỉ LLM thật;
DB/search/storage vẫn tổng hợp. Report ghi rõ chế độ/phụ thuộc và token usage nếu có.
Đây chưa phải E2E PE-Core/Supabase/Android. Fixture intent chỉ dùng ở mode offline;
live mode không đưa đáp án kỳ vọng vào context model.

## Cần hạ tầng để xác minh tiếp

- Đã chạy PostgreSQL 17 cục bộ: repository hội thoại/đề xuất, JSONB/CAS, restart service,
  phân trang và SQL tìm snapshot cũ (scope owner/conversation, không dấu, giới hạn kết quả).
  Suite module đạt 194 test, 1 test LLM thật bỏ qua. Container tạm đã dừng sau khi kiểm.
  Các ca service PostgreSQL vẫn dùng RequestStore hybrid; cần kiểm end-to-end tiếp với
  `processing_requests` thật, claim/alias và crash/retry nhiều worker.
- Chạy Android + Supabase + worker + PE-Core + LLM thật, đặc biệt chọn 100 ảnh,
  hội thoại >10 tin, sửa đề xuất, consent PARTIAL và ảnh mất trước confirm.
- Đo p50/p95, token thực và chất lượng trên dữ liệu ảnh đại diện. Tăng bộ eval bằng
  các lỗi quan sát được; chạy nhiều lần vì model không tất định.
- Transaction hiện vẫn giữ khi chờ LLM/search. Muốn giải phóng cần thiết kế claim/lease
  và CAS cho bước publish kết quả, kiểm thử crash/race trước khi thay.
- AccountBudget giới hạn trong một API worker. Chạy nhiều worker cần limiter dùng chung.
- Memory xuyên hội thoại và vòng lặp tự lập kế hoạch là mở rộng riêng khi có kịch bản
  sản phẩm cụ thể; chưa thêm để tránh tăng quyền/chi phí ngoài nghiệp vụ hiện tại.

Không có migration DB mới. Memory/undo nằm trong JSONB state; API v1.1.0 thêm các trường
response tùy chọn. Backend và Android cần được kiểm tích hợp cùng phiên bản trước phát hành.

Android đã build và chạy 14 test AssistantViewModel/AssistantRepository bằng MockWebServer.
17/17 hành trình offline đạt; chưa gọi LLM thật hoặc chạy E2E với ảnh thật. Các kết quả
này chứng minh các lớp đã kiểm, không phải điểm chất lượng ngôn ngữ hay benchmark độ trễ.

## Cải thiện hành trình sử dụng

- `criteriaMode` phân biệt tìm mới (REPLACE) và tinh chỉnh (REFINE). Bỏ điều kiện được
  kiểm theo từng trường, tránh việc model xóa thời gian khi chỉ được yêu cầu bỏ OCR.
- Số thứ tự ảnh theo danh sách hiển thị; chọn/thêm/loại ảnh không gọi tìm kiếm lại.
  Đổi bộ lọc album phải tìm lại trong tập ảnh đã tham chiếu/chọn và vô hiệu đề xuất cũ.
  Kết quả rỗng không dùng lại ảnh trước đó, vẫn giữ tên album để tiếp tục.
- Hủy/hoàn tác là lệnh nguyên câu, không cần model. Tối đa 5 mốc hoàn tác điều kiện;
  kiểm quyền ảnh hiện tại, không phục hồi proposalId/quyền xác nhận hoặc đảo ngược album đã ghi.
  Control phrase trong mô tả/OCR vẫn là dữ liệu.
- Đồng ý PARTIAL dùng lại intent khi nội dung/lựa chọn/phiên bản state khớp; tìm kiếm
  vẫn đọc dữ liệu mới. Không diễn giải lại câu cũ hoặc tái dùng kết quả ảnh đã cũ.
- Vector cache theo account/model/revision/translator, tối đa 128 mục/300 giây;
  tinh chỉnh bộ lọc không dịch/encode lại. Xếp hạng và quyền ảnh luôn đọc mới.
- Android có checkbox kết quả, bộ lọc đang áp dụng, gợi ý tiếp theo và giữ bản nháp khi lỗi.

`suggestedMessages` và `recovery: {code, retryable, action}` là trường response tùy chọn;
Android mới đọc được response cũ không có hai trường này. Tin nhắn tối đa 8.000 ký tự.
Mất phản hồi thì giữ requestId để tra/phát lại; server đã trả chat ERROR hoàn tất thì
nút thử lại dùng ID mới cho cùng nội dung/lựa chọn. Confirm/retry album luôn giữ quy tắc
ID gốc. Hủy đề xuất chuyển CANCELLED. Điểm offline dùng intent giả, kể cả intent cố ý
lệch để kiểm backend; không đo chất lượng hiểu ngôn ngữ của model.
