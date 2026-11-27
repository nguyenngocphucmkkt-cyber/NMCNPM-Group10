---
lang: vi
---

<!--
HƯỚNG DẪN ĐIỀN (không hiển thị trong HTML/PDF)

- Cấu trúc bám theo Template2-ThietKe.docx của giảng viên (mục 1-4) và thêm mục 5 Thiết kế giao diện
  theo phần "Tài liệu tập trung vào" của template.
- Nội dung trong [ngoặc vuông] và đoạn in nghiêng là gợi ý: thay bằng nội dung thật, rồi xóa gợi ý.
- Thiết kế phải bám Template1 (reports/Template1/Template1-PhanTich.md): mỗi lớp, bảng dữ liệu và màn hình
  nên truy được về chức năng hoặc Use Case tương ứng.
- Tiêu đề mục (##, ###, ####) không được trùng chữ nhau vì mục lục PDF tìm trang theo tiêu đề.
  Phần lặp lại trong từng lớp/màn hình dùng chữ đậm thay cho tiêu đề.
- Bảng dài đặt trong khối ::: {.spec-table .<loại>} để giữ độ rộng cột và viền khi bảng sang trang.
- Hình sơ đồ: lưu PNG trong images/diagrams/ (GitHub xem được) và SVG cùng tên (HTML/PDF dùng bản vector).
  Ảnh màn hình: lưu trong images/screens/<nhóm>/.
- Khi có hình thật, thay khối ::: {.figure-placeholder} bằng dòng ![Hình x.y. Tên hình](images/...).
- Dựng HTML/PDF: python tools/build_report.py --template 2   (xem tools/README.md).
-->

# TÀI LIỆU THIẾT KẾ

**Tên đề tài:** HỆ THỐNG LƯU TRỮ HÌNH ẢNH TÍCH HỢP TÁC NHÂN THÔNG MINH PHỤC VỤ TRUY VẤN DỮ LIỆU

**Môn học:** Nhập môn Công nghệ phần mềm

**Nhóm:** 10

## 1. Bảng đánh giá thành viên

| MSSV | Họ tên | % đóng góp (tối đa 100%) | Chữ ký |
|---|---|:---:|---|
| 24120505 | Ngô Nguyễn Đông Quân | [Điền tỷ lệ] | [Điền chữ ký] |
| 24120499 | Nguyễn Phạm Xuân Cương | [Điền tỷ lệ] | [Điền chữ ký] |
| 24120501 | Nguyễn Lê Thanh Huy | [Điền tỷ lệ] | [Điền chữ ký] |
| 24120214 | Nguyễn Ngọc Phúc | [Điền tỷ lệ] | [Điền chữ ký] |

## 2. Mô hình quan niệm

*Trình bày sơ đồ thể hiện các thực thể ngữ nghĩa trong phần mềm, có thể dùng mô hình EER (MySQL Workbench, Power Designer hoặc công cụ tương đương). Nêu ngắn gọn các thực thể chính và mối quan hệ giữa chúng.*

::: {.figure-placeholder}
[Hình 2.1. Mô hình quan niệm — `images/diagrams/02-mo-hinh-quan-niem.png`]
:::

[Mô tả ngắn các thực thể chính và mối quan hệ giữa chúng.]

## 3. Thiết kế kiến trúc

### 3.1. Sơ đồ kiến trúc

#### 3.1.1. Cây phân rã hệ thống

*Trình bày hình vẽ cây phân rã hệ thống, cho biết hệ thống gồm những thành phần nào (phân rã theo chiều dọc).*

::: {.figure-placeholder}
[Hình 3.1. Cây phân rã hệ thống — `images/diagrams/03-cay-phan-ra.png`]
:::

#### 3.1.2. Sơ đồ kiến trúc tổng thể

*Trình bày sơ đồ kiến trúc tổng thể, tham khảo C4 Model (mức Context và Container): các thành phần triển khai, công nghệ của từng thành phần và cách chúng giao tiếp với nhau.*

::: {.figure-placeholder}
[Hình 3.2. Sơ đồ kiến trúc tổng thể — `images/diagrams/03-kien-truc-tong-the.png`]
:::

#### 3.1.3. Thành phần và trách nhiệm

::: {.spec-table .component-table}

| Thành phần | Trách nhiệm | Giao tiếp với |
|---|---|---|
| [Tên thành phần] | [Trách nhiệm chính] | [Thành phần liên quan, giao thức] |
| [Tên thành phần] | [Trách nhiệm chính] | [Thành phần liên quan, giao thức] |

:::

#### 3.1.4. Các điểm đặc biệt trong kiến trúc

*Trình bày các điểm đặc biệt trong kiến trúc, ví dụ mẫu thiết kế (Design Pattern) được áp dụng, kiến trúc Client–Server/Tier/MVC, cơ chế plug-in… Với mỗi điểm, nêu lý do lựa chọn.*

- **[Điểm đặc biệt]:** [Mô tả và lý do lựa chọn.]
- **[Điểm đặc biệt]:** [Mô tả và lý do lựa chọn.]

### 3.2. Sơ đồ lớp

<!--
CHIẾN LƯỢC MỤC 3.2–3.3 (không hiển thị trong HTML/PDF)

- Sơ đồ lớp chia 4 hình: Hình 3.3 tổng quan (chỉ tên lớp và quan hệ) và 3 hình chi tiết theo nhóm.
  Một hình chứa đủ thuộc tính, phương thức của mọi lớp sẽ không đọc được trên khổ A4.
- Trọng tâm là 3 luồng: tìm ảnh (U016), hội thoại và hỏi lại (U017, U019), tạo album sau xác nhận
  (U018, dùng chung U011, U013, U021). Lớp tài khoản, tải ảnh, dung lượng hiện chỉ có ở hình tổng quan
  và mục 3.3.17; bổ sung đặc tả sau.
- Lớp thực thể dùng cùng tên khái niệm với bảng dữ liệu mục 4 (photo_id, search_id, conversation_id...).
  Đổi tên một bên thì đổi cả bên kia.
- Hình 3.3–3.9 được sinh bằng mã: nội dung ở tools/diagrams_template2.py, dựng lại bằng
  python tools/build_diagrams.py (xem tools/README.md). Không sửa tay file SVG/PNG.
  Đổi tên lớp, thuộc tính hoặc phương thức ở mục 3.3 thì sửa cả file sơ đồ rồi dựng lại.
- Nội dung là BẢN NHÁP do AI soạn từ Template1, chờ nhóm review.

ĐIỂM CẦN LÀM RÕ VÀ PHƯƠNG ÁN ĐÃ ÁP DỤNG
Định dạng: Vấn đề → Use Case → Phương án → Lớp/mục bị ảnh hưởng → Trạng thái.
Mọi phương án do AI đề xuất và đã viết vào bài; trạng thái chung là "Chờ nhóm review".
Nếu nhóm đổi phương án nào thì sửa các mục được nêu ở cột thứ tư.

 1. Tách mô tả nội dung với từ khóa chữ trong ảnh → U016, U017
    → Hai trường riêng contentText, ocrKeyword; từ khóa không dịch
    → SearchCriteria, IntentParser (3.3.4, 3.3.11) → Chờ review
 2. Cách tổng hợp điểm, ngưỡng, số ảnh mỗi lượt → U016
    → Reciprocal Rank Fusion (k = 60); ngưỡng vector khởi đầu 0,20; tối đa 100 ảnh, trang 30 ảnh
    → ResultRanker, VectorMatcher, SearchService (3.2.5, 3.3.5, 3.3.16) → Chờ review; ngưỡng hiệu chỉnh ở Template3
 3. Nơi lưu kết quả tìm qua tác nhân → U016 bước 6, U017
    → Chỉ lưu trong Conversation, không tạo SearchRecord
    → Conversation, SearchService (3.2.5) → Chờ review
 4. Ai cập nhật trạng thái hội thoại → U017 bước 3, 6
    → IntentParser chỉ trả phần thay đổi; AgentService kiểm tra rồi gọi ConversationState.applyIntent()
    → AgentService, ConversationState (3.2, 3.2.6) → Chờ review
 5. Hiểu tham chiếu "ảnh thứ n", kể cả sau câu hỏi lại → U017 kịch bản 3b, U019 kịch bản 3b
    → Ưu tiên đối tượng chọn trên giao diện, rồi focusPhotoIds (ảnh của đề xuất nếu có, không thì kết quả tìm gần nhất);
      focusPhotoIds giữ qua các lượt hỏi lại, tách khỏi latestPhotoIds dùng để hiển thị
    → ConversationState, AgentService (3.2.6, 3.3.9, 3.3.10) → Chờ review
 6. Giới hạn hỏi lại, đổi chủ đề khi đang hỏi lại → U017 kịch bản 3a
    → Tối đa 2 lần rồi chuyển sang bổ sung trên giao diện; đổi tác vụ thì hủy tác vụ đang chờ
    → ConversationState (3.2.6, 3.3.9) → Chờ review
 7. Giới hạn ngữ cảnh → U017 kịch bản 3d
    → Tối đa 4.000 token, trạng thái + câu mới + tối đa 10 tin nhắn; mô hình chọn ở mục 3.1
    → ContextBuilder, LlmIntentParser (3.2.6, 3.3.16) → Chờ review; phụ thuộc mục 3.1
 8. Khi nào đề xuất hết hiệu lực → U018, U019 (xác nhận cũ không có hiệu lực)
    → Khi hủy, đổi tác vụ, có đề xuất mới, hoặc sau 30 phút không sửa; sửa đề xuất chỉ tăng phiên bản
    → ActionProposal, ProposalService (3.2.7, 3.3.12) → Chờ review
 9. Nguồn ảnh khi thêm vào đề xuất → U018 bước 4
    → Bộ chọn thư viện của U013 hoặc tin nhắn tìm thêm
    → CreateAlbumProposal (3.2.7, 3.3.13) → Chờ review
10. Giao dịch hay theo lô khi tạo album → U018 kịch bản 6a, 6b
    → Một giao dịch; "một phần" chỉ còn là ảnh bị xóa sau bước kiểm tra lại, được báo lại thay vì thử lại
    → AlbumService, ProposalService, RequestRecord (3.2.7, 3.3.3, 3.3.14, 3.3.15)
    → Chờ review; cần người làm mục 4 xác nhận và cả nhóm đồng ý cách hiểu U018-6a
11. Quy tắc tên album trùng; ảnh chưa xử lý xong → U011, U018 kịch bản 5a
    → Không phân biệt hoa thường, bỏ khoảng trắng thừa, giữ dấu, 1–100 ký tự; ảnh chưa xử lý vẫn thêm được
    → Album, AlbumService (3.3.2, 3.3.3) → Chờ review
12. Kết quả tìm chưa đầy đủ khi tạo album → U018 kịch bản 2b, 2c
    → Báo phạm vi, chỉ lập đề xuất khi người dùng chọn tiếp tục
    → AgentService, CreateAlbumProposal (3.2.7) → Chờ review
13. Lớp quản lý lịch sử hội thoại → U019
    → ConversationService (list, open, delete); AgentService chỉ xử lý từng lượt
    → ConversationService (3.2.8, 3.3.16) → Chờ review
14. Công nghệ làm căn cứ → Template1 mục 3.2.1
    → Theo Template1; tên lớp nghiệp vụ không gắn tên công nghệ
    → Toàn mục → Cần cập nhật mục "Còn mở" trong docs/DECISIONS.md
-->

Các lớp được chia theo nhóm chức năng của Template1. Hình 3.3 trình bày toàn bộ lớp theo nhóm và phụ thuộc giữa các nhóm. Các hình 3.4 đến 3.6 trình bày chi tiết thuộc tính, phương thức của ba nhóm lớp trọng tâm: tìm kiếm ảnh, tác nhân và hội thoại, album và xác nhận thao tác.

Thiết kế dựa trên ba nguyên tắc:

- **Lớp dịch vụ dùng chung.** Thao tác trực tiếp trên giao diện và thao tác qua tác nhân cùng gọi SearchService, AlbumService. Quy tắc về quyền truy cập, tên album và tình trạng ảnh vì vậy chỉ cài đặt ở một nơi, và tác nhân không thể làm điều mà người dùng không làm được trên giao diện.
- **Mô hình ngôn ngữ chỉ hiểu yêu cầu, không quyết định dữ liệu.** IntentParser chỉ trả về phần người dùng vừa nêu. Việc gộp vào trạng thái hội thoại, kiểm tra điều kiện và gọi chức năng do mã nguồn thực hiện. Nhờ vậy, yêu cầu nối tiếp chỉ thay đổi đúng điều kiện được nêu, hành vi này kiểm thử được bằng các ca cố định và không phụ thuộc vào việc mô hình có nhắc lại đủ điều kiện cũ hay không.
- **Mỗi yêu cầu có mã yêu cầu, mỗi thay đổi qua tác nhân đi qua một đề xuất có phiên bản.** Mã yêu cầu do ứng dụng tạo và giữ nguyên khi gửi lại, nên mất kết nối rồi gửi lại không làm tìm kiếm chạy hai lần hay tạo album thứ hai. Phiên bản đề xuất bảo đảm người dùng chỉ xác nhận đúng nội dung đang nhìn thấy.

#### 3.2.1. Tổng quan các nhóm lớp

![Hình 3.3. Tổng quan sơ đồ lớp](images/diagrams/03-so-do-lop-tong-quan.png){width=16cm}

Mỗi khung là một nhóm lớp theo chức năng. Lớp tiếp nhận yêu cầu (SearchController, AgentController) nằm ngay trong nhóm chức năng của nó. Nhóm Tác nhân phụ thuộc nhóm Tìm kiếm và Thư viện vì tác nhân chỉ gọi lớp dịch vụ của hai nhóm này, không truy cập dữ liệu trực tiếp. Nhóm Dùng chung được mọi nhóm sử dụng để giới hạn gửi, chống thực hiện lặp và cấp URL ảnh.

::: {.spec-table .class-list}

| Lớp | Nhóm | Trách nhiệm | Use Case liên quan |
|---|---|---|---|
| User | Tài khoản | Chủ sở hữu ảnh, album, lịch sử tìm kiếm và hội thoại. Là căn cứ giới hạn mọi truy cập dữ liệu. | U001–U005 |
| AuthService, AuthGateway, UserService | Tài khoản | Đăng ký, xác thực, liên kết danh tính, quản lý phiên và cập nhật hồ sơ qua giao diện dịch vụ xác thực. | U001–U005 |
| Photo | Thư viện | Ảnh, metadata và trạng thái xử lý riêng cho metadata, embedding, OCR. | U006–U010, U016 |
| PhotoService, UploadService, ImageJob, ImageProcessingWorker, StorageQuotaService | Thư viện | Quản lý ảnh, tải từng tệp, xử lý nền và cập nhật dung lượng không lặp. | U006–U010, U015 |
| Album, AlbumPhoto | Thư viện | Album và quan hệ ảnh–album không lặp. Xóa album hoặc gỡ ảnh không xóa ảnh gốc. | U011–U014 |
| AlbumService | Thư viện | Tạo, đổi tên album, thêm hoặc gỡ ảnh. Dùng chung cho thao tác trực tiếp và tác nhân. | U011–U014, U018, U021–U023 |
| SearchController | Tìm kiếm | Nhận yêu cầu tìm trực tiếp, xác thực, kiểm tra giới hạn gửi và mã yêu cầu. | U016 |
| SearchCriteria | Tìm kiếm | Điều kiện tìm: mô tả, từ khóa chữ, loại thời gian, khoảng ngày, tỉnh/thành. | U016–U018 |
| SearchService | Tìm kiếm | Điều phối các luồng tìm, tổng hợp kết quả trong thư viện của tài khoản. | U016–U018 |
| SearchMatcher và các lớp con | Tìm kiếm | Chấm điểm ảnh theo nội dung (VectorMatcher), chữ (OcrMatcher) và lọc metadata (MetadataFilter). | U016 |
| SearchRecord, SearchHistoryService | Tìm kiếm | Lưu và quản lý tối đa 10 lượt tìm trực tiếp gần nhất. | U016 |
| Conversation, Message, ConversationService | Tác nhân | Hội thoại theo conversation_id, tin nhắn và danh sách ảnh của phản hồi mới nhất; xem, tiếp tục và xóa lịch sử hội thoại. | U017–U024 |
| AgentController | Tác nhân | Nhận tin nhắn và yêu cầu quản lý hội thoại, xác thực, kiểm tra giới hạn gửi và mã yêu cầu. | U017–U024 |
| ConversationState | Tác nhân | Tác vụ đang làm, điều kiện hiện tại, đối tượng đang chọn, thông tin còn thiếu. | U017–U019 |
| AgentService | Tác nhân | Điều phối một lượt hội thoại: hiểu yêu cầu, hỏi lại, gọi chức năng, lưu kết quả. | U017–U024 |
| IntentParser | Tác nhân | Chuyển câu tiếng Việt thành ý định có cấu trúc; không truy cập dữ liệu. | U017–U024 |
| ToolGateway | Tác nhân | Danh sách chức năng tác nhân được phép gọi, luôn kèm tài khoản hiện tại. | U017–U024 |
| ActionProposal và các lớp con | Tác nhân | Đề xuất thay đổi dữ liệu đang chờ xác nhận, có phiên bản. | U018, U021–U024 |
| ProposalService | Tác nhân | Tạo, sửa, hủy, xác nhận và thực thi đề xuất. | U018, U021–U024 |
| RequestRecord | Dùng chung | Trạng thái của từng mã yêu cầu; chống thực hiện lặp và ghi lại phần không thực hiện được. | U016–U019 |
| RateLimiter, IdempotencyGuard, PhotoUrlSigner | Dùng chung | Giới hạn gửi, xử lý gửi trùng, cấp URL ảnh có thời hạn sau khi kiểm tra quyền. | U016–U019 |

:::

#### 3.2.2. Sơ đồ lớp nhóm tìm kiếm ảnh

![Hình 3.4. Sơ đồ lớp nhóm tìm kiếm ảnh](images/diagrams/03-so-do-lop-tim-kiem.png){width=16cm}

SearchService giữ các lớp hỗ trợ dưới dạng thuộc tính và điều phối chúng theo thứ tự ở mục 3.2.5. Mỗi luồng tìm là một lớp con của SearchMatcher, nên có thể thêm hoặc tắt một luồng mà không sửa SearchService. SearchRecord chứa riêng một bản SearchCriteria (quan hệ hợp thành) để lịch sử vẫn đúng khi điều kiện hiện tại thay đổi, và chỉ được tạo cho lượt tìm trực tiếp.

#### 3.2.3. Sơ đồ lớp nhóm tác nhân và hội thoại

![Hình 3.5. Sơ đồ lớp nhóm tác nhân và hội thoại](images/diagrams/03-so-do-lop-hoi-thoai.png){width=16cm}

AgentService không truy cập cơ sở dữ liệu hay kho ảnh: việc đọc thông tin đi qua ToolGateway, việc thay đổi dữ liệu đi qua ProposalService. IntentParser là giao diện và LlmIntentParser là phần hiện thực bằng mô hình ngôn ngữ, nên có thể thay mô hình mà không đổi các lớp khác. Conversation hợp thành các Message và đúng một ConversationState; khi xóa hội thoại, tin nhắn và trạng thái bị xóa theo, còn ảnh và album không bị ảnh hưởng.

#### 3.2.4. Sơ đồ lớp nhóm album và xác nhận thao tác

![Hình 3.6. Sơ đồ lớp nhóm album và xác nhận thao tác](images/diagrams/03-so-do-lop-album-xac-nhan.png){width=16cm}

Mỗi loại thao tác thay đổi dữ liệu qua tác nhân là một lớp con của ActionProposal; hình này chỉ vẽ chi tiết CreateAlbumProposal cho U018. Album và Photo có quan hệ nhiều–nhiều được lưu qua lớp kết hợp AlbumPhoto, nên một ảnh thuộc nhiều album mà không nhân bản tệp. ProposalService và AlbumService cùng dùng IdempotencyGuard để đọc, ghi RequestRecord theo mã yêu cầu, nhờ đó một xác nhận gửi lại không tạo album thứ hai.

#### 3.2.5. Phối hợp khi tìm ảnh

Các hình 3.7 đến 3.9 dùng đúng tên lớp và phương thức của sơ đồ lớp. Số trong vòng tròn trên mỗi hình ứng với số bước trong danh sách đi kèm; khung break chỉ trường hợp dừng sớm, khung opt, alt, loop chỉ phần chạy có điều kiện, rẽ nhánh hoặc lặp.

![Hình 3.7. Sơ đồ tuần tự tìm ảnh](images/diagrams/03-tuan-tu-tim-anh.png){width=16cm}

1. SearchController xác thực tài khoản, gọi RateLimiter và IdempotencyGuard với mã yêu cầu. Nếu gửi trùng mã, trả trạng thái hoặc kết quả đã có.
2. SearchCriteria kiểm tra có ít nhất một điều kiện và khoảng ngày hợp lệ.
3. SearchService chọn các luồng cần chạy. Chỉ khi có mô tả nội dung mới dịch (QueryTranslator), kiểm tra 32 token và tạo vector (TextEncoder). Từ khóa chữ trong ảnh được giữ nguyên.
4. MetadataFilter giới hạn tập ảnh theo thời gian và địa điểm. VectorMatcher và OcrMatcher chấm điểm trong tập đó, chỉ trên ảnh đã xử lý thành công của tài khoản.
5. ResultRanker gộp các danh sách, giữ tối đa 100 ảnh và tạo SearchResult với trạng thái hoàn tất, chưa đầy đủ, không có ảnh hoặc lỗi.
6. Với tìm trực tiếp, SearchHistoryService lưu SearchRecord. Với tìm qua tác nhân, danh sách ảnh chỉ được lưu vào hội thoại (mục 3.2.6) và không tạo thêm lịch sử tìm trực tiếp, đúng bước 6 của U016.
7. PhotoUrlSigner cấp URL có thời hạn cho ảnh thu nhỏ theo từng trang 30 ảnh. IdempotencyGuard ghi kết quả vào RequestRecord.

Điểm của luồng nội dung (độ tương đồng cosine) và luồng chữ (độ khớp văn bản) có thang đo khác nhau, nên cộng trực tiếp sẽ làm một luồng lấn át luồng kia. Vì vậy ResultRanker gộp theo thứ hạng bằng phương pháp Reciprocal Rank Fusion: trong mỗi danh sách, ảnh nhận điểm 1/(60 + thứ hạng), sau đó cộng điểm từ các danh sách. Ảnh xuất hiện ở cả hai danh sách tự nhiên có điểm cao hơn, đáp ứng yêu cầu ưu tiên ảnh khớp nhiều tiêu chí của Template1 mà không cần chuẩn hóa điểm. Bộ lọc thời gian, địa điểm là điều kiện bắt buộc nên không tham gia chấm điểm. Khi chỉ dùng bộ lọc, ảnh được xếp từ mới đến cũ theo loại thời gian đã chọn.

Luồng nội dung chỉ giữ ảnh có độ tương đồng từ 0,20 trở lên. Đây là giá trị khởi đầu, sẽ được hiệu chỉnh bằng bộ ảnh và câu truy vấn kiểm thử, nên được lưu dưới dạng cấu hình. Mỗi lượt trả tối đa 100 ảnh vì với thư viện cá nhân, người dùng hiếm khi cần xem nhiều hơn trong một lần tìm. Giới hạn này giữ thời gian xếp hạng và kích thước lịch sử nhỏ, đồng thời là số ảnh tối đa của một đề xuất album (mục 3.2.7).

#### 3.2.6. Phối hợp khi xử lý hội thoại và hỏi lại

![Hình 3.8. Sơ đồ tuần tự xử lý hội thoại và hỏi lại](images/diagrams/03-tuan-tu-hoi-thoai.png){width=16cm}

1. AgentController kiểm tra giới hạn gửi và mã yêu cầu, rồi gọi AgentService.
2. AgentService nạp Conversation và kiểm tra quyền sở hữu. Không tải được trạng thái thì báo lỗi và giữ câu mới, không xử lý như hội thoại mới.
3. ContextBuilder ghép trạng thái, câu mới và các lượt gần nhất trong giới hạn token.
4. IntentParser trả ParsedIntent gồm loại tác vụ và phần điều kiện người dùng vừa nêu. AgentService ánh xạ tham chiếu vào đối tượng trong cùng hội thoại theo quy tắc bên dưới.
5. ConversationState gộp phần thay đổi vào trạng thái, giữ nguyên các điều kiện còn lại. Nếu loại tác vụ thay đổi, tác vụ đang chờ và đề xuất đang chờ bị hủy.
6. Nếu còn thiếu thông tin hoặc tham chiếu chưa rõ, tác nhân trả câu hỏi lại và lưu các điều kiện đã xác định. Câu trả lời ở lượt sau quay lại bước 3 và chỉ bổ sung phần thiếu. Sau hai lần hỏi lại mà vẫn thiếu, ứng dụng hiển thị các điều kiện đã hiểu để người dùng bổ sung trực tiếp trên giao diện.
7. Nếu yêu cầu ngoài phạm vi, thông báo giới hạn. Nếu đủ thông tin cho tác vụ chỉ đọc, gọi chức năng qua ToolGateway, ví dụ tìm ảnh theo mục 3.2.5. Tác vụ thay đổi dữ liệu được xử lý theo mục 3.2.7.
8. Conversation lưu tin nhắn, phản hồi, trạng thái và danh sách ảnh mới nhất theo mã yêu cầu, không tạo bản ghi trùng.

Tham chiếu được hiểu theo thứ tự ưu tiên: trước hết là ảnh hoặc album người dùng đang chọn trên giao diện, sau đó đến danh sách ảnh đang được bàn tới. Khi có đề xuất đang chờ, danh sách này là danh sách ảnh của đề xuất. Nếu không có đề xuất, đó là kết quả tìm gần nhất trong hội thoại. Ví dụ, “bỏ ảnh thứ 3” là bỏ phần tử thứ ba của danh sách đó, còn “album đó” là album đang được nhắc tới trong trạng thái.

Danh sách ảnh đang được bàn tới được lưu riêng trong ConversationState (focusPhotoIds), không dùng chung với danh sách ảnh hiển thị của phản hồi mới nhất. Lý do: một câu hỏi lại hay một câu trả lời không kèm ảnh làm danh sách hiển thị trở thành rỗng (đúng U019 kịch bản 3b), nhưng người dùng vẫn đang nói về các ảnh vừa xem. Danh sách này chỉ thay đổi khi có kết quả tìm mới, khi đề xuất thay đổi, hoặc khi người dùng chuyển sang tác vụ khác. Tác nhân không lấy đối tượng từ hội thoại khác. Nếu không xác định được đối tượng, tác nhân hỏi lại kèm các lựa chọn.

Giới hạn hai lần hỏi lại tránh vòng hỏi đáp kéo dài khi mô hình không hiểu cách diễn đạt của người dùng; lúc đó chọn điều kiện trên giao diện nhanh và chắc chắn hơn. Khi người dùng chuyển sang yêu cầu khác trong lúc đang được hỏi lại, tác vụ cũ bị hủy thay vì giữ lại. Nhờ vậy trạng thái hội thoại chỉ phản ánh một việc đang làm, và đề xuất cũ không bị xác nhận nhầm.

ContextBuilder giới hạn ngữ cảnh ở 4.000 token, gồm trạng thái, câu mới và tối đa 10 tin nhắn gần nhất. Trạng thái đã chứa đủ điều kiện và đối tượng đang chọn, nên các lượt trước chỉ cần để hiểu cách diễn đạt gần đây. Giới hạn này giảm chi phí và độ trễ của mỗi lần gọi mô hình. Mô hình cụ thể được chọn ở mục 3.1; các lớp khác chỉ phụ thuộc giao diện IntentParser, nên có thể thay mô hình mà không đổi thiết kế.

#### 3.2.7. Phối hợp khi tạo album sau xác nhận

![Hình 3.9. Sơ đồ tuần tự tạo album sau xác nhận](images/diagrams/03-tuan-tu-tao-album.png){width=16cm}

1. Hội thoại được xử lý như mục 3.2.6 và tìm ảnh theo mục 3.2.5. Nếu không có ảnh phù hợp, tác nhân chưa lập đề xuất và cho người dùng sửa điều kiện. Nếu kết quả chưa đầy đủ vì còn ảnh chưa xử lý hoặc một luồng tìm bị lỗi, tác nhân nêu rõ phạm vi đã tìm và hỏi người dùng có tiếp tục với phần ảnh này không. Chỉ khi người dùng đồng ý, đề xuất mới được lập và được đánh dấu là lập từ kết quả chưa đầy đủ.
2. ProposalService tạo CreateAlbumProposal với tên album dự kiến và tối đa 100 ảnh từ kết quả tìm, phiên bản 1. Đề xuất đang chờ trước đó của hội thoại hết hiệu lực.
3. Người dùng có thể sửa tên, bỏ ảnh, hoặc thêm ảnh bằng bộ chọn thư viện hay bằng tin nhắn như “thêm cả ảnh hoàng hôn”. Mỗi lần sửa, đề xuất tăng phiên bản. Nếu người dùng hủy, đề xuất bị hủy và không tạo album.
4. Khi xác nhận, ứng dụng gửi mã đề xuất, phiên bản đang xem và mã yêu cầu. ProposalService chỉ chấp nhận đề xuất đang chờ, đúng phiên bản và chưa hết hạn.
5. AlbumService kiểm tra lại quyền, tên album và tình trạng ảnh. Nếu tên đã được dùng hoặc có ảnh không còn khả dụng, đề xuất được cập nhật và người dùng xác nhận lại.
6. AlbumService tạo album và thêm ảnh trong một giao dịch, rồi ghi RequestRecord. Ảnh bị xóa ngay sau bước 5 được bỏ qua và báo lại.
7. Gửi lại cùng mã yêu cầu thì trả kết quả đã có, không tạo album thứ hai. Nếu giao dịch thất bại, không có dữ liệu nào được ghi và người dùng có thể thử lại với cùng mã yêu cầu.
8. Conversation lưu kết quả thực hiện. Ứng dụng báo số ảnh đã thêm và cho mở album.

Đề xuất hết hiệu lực khi người dùng hủy, khi người dùng chuyển sang tác vụ khác hoặc tác nhân lập đề xuất mới trong cùng hội thoại, hoặc sau 30 phút kể từ lần tạo hay sửa gần nhất. Tin nhắn sửa chính đề xuất không làm đề xuất hết hiệu lực mà chỉ tăng phiên bản. Thời hạn 30 phút đủ để người dùng xem và chỉnh danh sách ảnh, nhưng ngăn việc mở lại một hội thoại cũ rồi xác nhận một đề xuất được lập từ dữ liệu đã thay đổi. Khi đề xuất hết hạn, người dùng chỉ cần yêu cầu lại để tác nhân lập đề xuất mới từ thư viện hiện tại.

Ảnh thêm vào đề xuất được chọn qua bộ chọn thư viện của chức năng thêm ảnh vào album (U013), nên không cần thiết kế màn hình mới. Với yêu cầu thêm ảnh bằng tin nhắn, hệ thống tìm theo mục 3.2.5 rồi gộp kết quả vào đề xuất hiện tại, bỏ ảnh trùng.

Album và quan hệ ảnh–album được ghi trong cùng một giao dịch cơ sở dữ liệu. Vì đề xuất có tối đa 100 ảnh, một giao dịch đủ nhanh, và lỗi giữa chừng không để lại album thiếu ảnh. Do đó trường hợp hoàn thành một phần của U018 (kịch bản 6a) chỉ còn xảy ra khi có ảnh bị xóa trong khoảng giữa bước kiểm tra lại và bước ghi. Những ảnh này không còn trong thư viện, nên hệ thống báo lại cho người dùng thay vì thử lại.

#### 3.2.8. Đối chiếu sơ đồ lớp với Use Case

*Bảng dùng để rà soát: mỗi bước chính và kịch bản phụ của Use Case phải có lớp, phương thức xử lý. Bước nào chưa có thì bổ sung thiết kế hoặc ghi vào danh sách cần làm rõ.*

::: {.spec-table .trace-table}

| Use Case | Bước hoặc kịch bản | Lớp và phương thức xử lý |
|---|---|---|
| U001 | Đăng ký, gửi lại mã, xác minh, khởi tạo thư viện | AuthService.register(), verifyRegistration(); AuthGateway.beginChallenge(), verifyChallenge() |
| U002 | Đăng nhập email/Google, liên kết tài khoản | AuthService.loginEmail(), loginGoogle(), linkIdentity(); AuthGateway.verifySession() |
| U003 | Quên mật khẩu, mã sai/hết hạn, đặt lại | AuthService.requestPasswordReset(), resetPassword(); AuthGateway.verifyChallenge() |
| U004 | Đăng xuất kể cả mất mạng, xóa cache cá nhân | AndroidSessionManager.logoutLocal(); AuthService.logout() |
| U005 | Đổi hồ sơ, ảnh đại diện, thiết lập/đổi mật khẩu | UserService.updateDisplayName(), updateAvatar(); AuthService.changePassword(); AuthGateway.setPassword() |
| U006 | Kiểm tra tệp, trùng tên, tải một phần, xử lý nền | UploadService.validateFiles(), upload(), retryFailed(); StorageQuotaService.reserve(); ImageProcessingWorker.processNext() |
| U007 | Phân trang, chi tiết, yêu thích, kỷ niệm | PhotoService.list(), getDetail(), listMemories(); PhotoUrlSigner.sign() |
| U008 | Đánh dấu/bỏ yêu thích, giữ giá trị cũ khi lỗi | PhotoService.setFavorite() với trạng thái đích |
| U009 | Kiểm tra và đổi tên hiển thị của ảnh | PhotoService.rename(); Photo.rename() |
| U010 | Xóa sau xác nhận, tiếp tục bước lỗi, trừ quota một lần | PhotoService.delete(); StorageQuotaService.releaseDeletedPhoto(); RequestRecord |
| U015 | Đã dùng, còn lại, giới hạn, tải/xóa đồng thời | StorageQuotaService.getUsage(), reserve(), commitReservation(), releaseDeletedPhoto() |
| U016 | 3, 3c, 3d: xác thực, giới hạn gửi, gửi trùng | RateLimiter.check(), IdempotencyGuard.begin() |
| U016 | 3a, 3b: thiếu điều kiện, khoảng ngày sai | SearchCriteria.validate() |
| U016 | 4, 4c, 4d: dịch, tạo embedding, quá 32 token | SearchService.prepareQueryVector() |
| U016 | 4a, 4b: còn ảnh chưa xử lý, một nguồn lỗi | SearchResult.status = PARTIAL |
| U016 | 5, 5a: xếp hạng, không có ảnh phù hợp | ResultRanker.rank(), SearchResult.status = EMPTY |
| U016 | 6, 6c, 1a, 1b: lưu, xem, xóa lịch sử | SearchHistoryService.save(), list(), delete(); SearchRecord.toRetryCriteria() |
| U017 | 2, 2b: quyền truy cập hội thoại | AgentService.handleMessage(), Conversation.belongsTo() |
| U017 | 3, 3d, 6: phân tích, ngữ cảnh dài, yêu cầu nối tiếp | ContextBuilder.build(), IntentParser.parse(), ConversationState.applyIntent() |
| U017 | 3a, 3b: thiếu thông tin, tham chiếu chưa rõ | AgentService.resolveReferences(), ConversationState.needsClarification() |
| U017 | 3e: ngoài phạm vi hỗ trợ | ParsedIntent.outOfScope |
| U017 | 4, 4a, 4b: tìm kiếm qua tác nhân | ToolGateway.invoke(), SearchService.search(origin = AGENT) |
| U017 | 5, 5a: lưu hội thoại | Conversation.appendTurn() theo mã yêu cầu |
| U018 | 2, 3, 2b, 2c: tìm ảnh và lập đề xuất | ProposalService.createAlbumProposal() |
| U018 | 4, 4a, 4b: sửa, hủy, bỏ hết ảnh | CreateAlbumProposal.rename(), addPhotos(), removePhotos(), isEmpty(); ProposalService.cancel() |
| U018 | 5, 5a: kiểm tra lại trước khi thực hiện | ProposalService.confirm(), AlbumService.validateName(), filterAvailablePhotos() |
| U018 | 6, 6a, 6b: tạo album, thêm một phần, mất mạng | AlbumService.createAlbumWithPhotos() trong một giao dịch, RequestRecord.markPartial(), ProposalService.getResult() |
| U019 | 2, 3, 3c: danh sách, mở hội thoại, ảnh không còn | ConversationService.list(), open(); Conversation.loadMessages(); PhotoUrlSigner.sign() |
| U019 | 4, 5a: tiếp tục hội thoại, xác nhận cũ | ConversationState, ActionProposal.isConfirmable() |
| U019 | 3d, 3e: xóa hội thoại | ConversationService.delete() |

:::

#### 3.2.9. Sơ đồ lớp tài khoản và hồ sơ

![Hình 3.10. Sơ đồ lớp tài khoản và hồ sơ](images/diagrams/03-so-do-lop-tai-khoan.png){width=16cm}

AuthService điều phối các luồng U001–U005 qua AuthGateway. BackendAuthAdapter quản lý thông tin xác thực, mã xác minh và phiên trong PostgreSQL; User chỉ giữ hồ sơ nghiệp vụ. GoogleIdTokenVerifier xác minh bằng chứng Google bằng thư viện tin cậy. AndroidSessionManager xóa token, cache theo tài khoản và ngắt SSE khi đăng xuất, kể cả lúc mất mạng.

#### 3.2.10. Sơ đồ lớp thư viện và xử lý ảnh

![Hình 3.11. Sơ đồ lớp thư viện và xử lý ảnh](images/diagrams/03-so-do-lop-thu-vien.png){width=16cm}

UploadService giữ chỗ quota trước khi lưu từng tệp, ghi thông tin ảnh và tạo việc nền sau khi lưu thành công. PhotoService dùng cùng StorageQuotaService khi xóa; worker chỉ xử lý dữ liệu tìm kiếm và không cộng/trừ dung lượng. Các hình chi tiết chỉ liệt kê thành viên chính; chữ ký và ràng buộc đầy đủ nằm ở §3.3.

#### 3.2.12. Hợp đồng xác thực và cấu hình triển khai ban đầu

**Phương án xác thực.** Backend quản lý tài khoản, challenge và phiên, dùng Supabase PostgreSQL/Storage cho lưu trữ. Lý do là U002 bắt buộc xác thực tài khoản hiện có trước khi liên kết Google, trong khi Supabase Auth tự liên kết các danh tính cùng email. Cách này giữ nguyên hành vi Template1 và dùng bộ bảng login_credentials, email_verifications, sessions của mục 4. Đề xuất kiến trúc ở §3.1 cần đổi phần Supabase Auth/Auth SDK thành BackendAuthAdapter và Google Identity trên Android khi leader duyệt phương án này; đây là thay đổi liên phần cụ thể, không phải một bước chờ nhóm thống nhất.

GoogleIdTokenVerifier dùng thư viện Google để kiểm tra chữ ký, issuer, audience đã cấu hình và expiry. Tra tài khoản bằng google_sub: đã liên kết thì dùng đúng userId; chưa liên kết và email đã có thì trả LINK_REQUIRED cùng challenge ngắn hạn, chưa cấp phiên mới. Chỉ linkIdentity() có bằng chứng tài khoản hiện có mới ghi google_sub duy nhất trong một giao dịch. Hủy hoặc chứng minh thất bại giữ nguyên tài khoản và thư viện. Email chưa có chỉ tạo hồ sơ sau khi bằng chứng Google hợp lệ; không dùng email do Android tự khai.

Mật khẩu được băm bằng thư viện Argon2id với salt do thư viện tạo; cấu hình khởi đầu m = 19.456 KiB, t = 2, p = 1 và đo lại trên máy demo. Mã email gồm sáu chữ số sinh ngẫu nhiên an toàn, lưu HMAC/hash kèm bí mật máy chủ, hết hạn sau năm phút, tối đa năm lần nhập sai/challenge; gửi lại cách ít nhất 60 giây và vô hiệu mã trước. Challenge gắn email, mục đích và yêu cầu; dùng mã và đổi mật khẩu phải được ghi nguyên tử. Các con số này là cấu hình thiết kế ban đầu, không phải kết quả kiểm thử.

Backend cấp access token dạng opaque ngẫu nhiên tối thiểu 256 bit, hạn 15 phút, và refresh token hạn bảy ngày được xoay khi dùng; chỉ hash token được lưu trong Session. Kiểm tra mỗi API theo phiên còn hạn/chưa thu hồi và userId, không tự tin trường ownerId trong payload. Đăng xuất online thu hồi phiên; offline xóa token/cache và ngắt SSE ngay trên Android. Đổi/khôi phục mật khẩu thu hồi các phiên còn lại; phiên cũ không truy cập được bằng token đã thu hồi.

**Các lựa chọn đã đề xuất để triển khai.** Tên album trim đầu/cuối, phân biệt hoa/thường, tối đa 255 ký tự; quota tính ảnh gốc, không tính thumbnail/avatar. Backend tạo thumbnail và giữ chỗ quota, Worker chỉ phân tích tệp. Worker giữ lease 120 giây, heartbeat mỗi 30 giây; hết lease mới cho nhận lại, kết quả từ lease cũ bị từ chối. Thử tự động tối đa ba lần cho lỗi tạm thời; sau đó lưu FAILED và cho người dùng yêu cầu thử lại, không chạy lại phần đã thành công.

Giới hạn tìm kiếm, hỏi lại, ngữ cảnh và thời hạn đề xuất được nêu đủ ở §3.2.11. ContextBuilder lấy tối đa 4.000 token nhưng luôn chừa ít nhất 512 token cho phản hồi và không vượt cửa sổ mô hình; ưu tiên trạng thái và câu mới, không cắt mất điều kiện nghiệp vụ. Giới hạn gói và kích thước tệp được đọc từ StoragePlan/cấu hình, không viết cứng vào các lớp.

**Căn cứ kỹ thuật:** [Supabase Identity Linking](https://supabase.com/docs/guides/auth/auth-identity-linking), [Google ID token verification](https://developers.google.com/identity/gsi/web/guides/verify-google-id-token), [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html). Các quy tắc và con số riêng của đồ án ở trên là đề xuất thiết kế cho leader duyệt.

### 3.3. Đặc tả lớp

Mục này đặc tả các lớp thuộc nhóm tìm kiếm, tác nhân và album. Các lớp hỗ trợ có trách nhiệm hẹp được mô tả gộp ở mục 3.3.16.

<!-- Thứ tự: lớp thực thể trước, lớp dịch vụ sau, theo từng nhóm. Kiểu dữ liệu ghi sau dấu hai chấm. -->

#### 3.3.1. Lớp Photo

Lớp thực thể đại diện cho một ảnh trong thư viện. Trạng thái metadata, OCR và embedding được theo dõi riêng; ảnh chỉ tham gia tìm kiếm khi cả ba bước đã xử lý thành công theo U006 và §3.1. Metadata không có trong tệp vẫn có thể là kết quả xử lý thành công với giá trị rỗng; không được suy đoán ngày chụp hoặc GPS.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | photoId: UUID | private | Khóa, Not Null | Mã ảnh. |
| 2 | ownerId: UUID | private | Not Null, tham chiếu User | Tài khoản sở hữu ảnh. |
| 3 | name: String | private | Not Null, không rỗng | Tên ảnh hiển thị. |
| 4 | fileSize: long | private | > 0 | Kích thước tệp (byte), dùng tính dung lượng. |
| 5 | storageKey: String | private | Not Null, Unique | Vị trí tệp trong kho ảnh. Không lưu URL có thời hạn. |
| 6 | uploadedAt: DateTime | private | Not Null | Thời điểm tải lên. |
| 7 | takenAt: DateTime | private | Có thể rỗng | Thời gian chụp từ metadata. Không thay bằng thời điểm tải lên. |
| 8 | location: GeoPoint | private | Có thể rỗng | Tọa độ GPS. Không suy ra từ cảnh vật. |
| 9 | metadataStatus, embeddingStatus, ocrStatus: ProcessingStatus | private | Chờ, đang xử lý, thành công, thất bại | Trạng thái xử lý của từng phần. |
| 10 | isFavorite: boolean | private | Mặc định false | Ảnh được đánh dấu yêu thích. |
| 11 | storageState: StorageState | private | ACTIVE, DELETING hoặc DELETED | Ngăn ảnh đang xóa xuất hiện lại hoặc bị worker cập nhật. |
| 12 | thumbnailKey, format: String; width, height: int | private | Kích thước > 0; thumbnailKey có thể rỗng | Thông tin hiển thị ảnh; chi tiết ánh xạ cột tại mục 4. |
| 13 | ocrText, ocrNormalized: String; embedding: Vector | private | Có thể rỗng trước xử lý | Văn bản OCR, dạng chuẩn hóa và vector 1.024 chiều. |
| 14 | modelName, modelVersion: String | private | Đi cùng embedding | Chỉ so khớp vector tương thích với checkpoint bộ mã hóa truy vấn. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | belongsTo(userId): boolean | public | - | Kiểm tra ảnh thuộc tài khoản. |
| 2 | isSearchableBy(mode): boolean | public | - | Trả true khi ảnh đang hoạt động, metadata/OCR/embedding đều thành công và dữ liệu bắt buộc cho mode có sẵn. Thiếu GPS hoặc ngày chụp thì không đạt bộ lọc đó. |
| 3 | rename(newName): void | public | Tên không rỗng, không trùng | Đổi tên ảnh. Không chạy lại OCR, embedding. |

:::

#### 3.3.2. Lớp Album

Lớp thực thể đại diện cho một album của tài khoản. Quan hệ với ảnh đi qua AlbumPhoto, nên một ảnh có thể thuộc nhiều album mà không nhân bản tệp.

Tên album được so khớp không phân biệt chữ hoa, chữ thường, sau khi bỏ khoảng trắng ở đầu, cuối và gộp các khoảng trắng liên tiếp; dấu tiếng Việt được giữ nguyên. Ví dụ, “Biển 2026” trùng với “biển  2026” nhưng không trùng với “Bien 2026”. Người dùng thường coi hai cách viết hoa khác nhau là cùng một album, và cũng hay gọi tên album bằng chữ thường khi trò chuyện với tác nhân. Dấu được giữ vì nếu bỏ dấu, nhiều tên khác nghĩa sẽ bị coi là trùng.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | albumId: UUID | private | Khóa, Not Null | Mã album. |
| 2 | ownerId: UUID | private | Not Null, tham chiếu User | Tài khoản sở hữu album. |
| 3 | name: String | private | Not Null, 1–100 ký tự sau khi bỏ khoảng trắng đầu cuối | Tên album hiển thị. |
| 4 | normalizedName: String | private | Unique trong tài khoản | Tên đã chuẩn hóa, dùng để kiểm tra trùng. |
| 5 | createdAt, updatedAt: DateTime | private | Not Null | Thời điểm tạo và cập nhật. |
| 6 | photos: List\<AlbumPhoto\> | private | Không lặp ảnh | Các ảnh trong album. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | belongsTo(userId): boolean | public | - | Kiểm tra album thuộc tài khoản. |
| 2 | addPhotos(photoIds): AddResult | public | Ảnh thuộc cùng tài khoản | Thêm ảnh, bỏ qua ảnh đã có. Trả danh sách đã thêm và đã bỏ qua. |
| 3 | removePhotos(photoIds): void | public | - | Gỡ ảnh khỏi album, giữ nguyên ảnh gốc. |
| 4 | rename(newName): void | public | Tên hợp lệ | Đổi tên album. |

:::

#### 3.3.3. Lớp AlbumService

Lớp dịch vụ xử lý nghiệp vụ album. Thao tác trực tiếp trên giao diện và thao tác qua tác nhân (sau xác nhận) đều gọi lớp này, nên kiểm tra quyền, tên và ảnh chỉ cài đặt một lần.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | albumRepository | private | Not Null | Truy cập dữ liệu album, AlbumPhoto. |
| 2 | photoRepository | private | Not Null | Kiểm tra ảnh còn tồn tại và thuộc tài khoản. |
| 3 | idempotencyGuard: IdempotencyGuard | private | Not Null | Đọc, ghi RequestRecord theo mã yêu cầu; gửi lại cùng mã không thực hiện lại thao tác. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | validateName(ownerId, name): NameCheck | public | - | Chuẩn hóa tên theo quy tắc ở mục 3.3.2, kiểm tra độ dài và không trùng album khác của tài khoản. |
| 2 | filterAvailablePhotos(ownerId, photoIds): PhotoCheck | public | - | Tách ảnh còn khả dụng và ảnh đã xóa hoặc không thuộc tài khoản. Ảnh chưa xử lý xong vẫn khả dụng, vì album không phụ thuộc việc ảnh đã sẵn sàng cho tìm kiếm hay chưa. |
| 3 | createAlbum(ownerId, name, requestId): Album | public | Tên hợp lệ | Tạo album rỗng (U011, U021). Gửi lại cùng mã không tạo album thứ hai. |
| 4 | createAlbumWithPhotos(ownerId, name, photoIds, requestId): ExecutionResult | public | Gọi sau khi đề xuất được xác nhận; tối đa 100 ảnh | Tạo album và thêm ảnh trong một giao dịch, ghi RequestRecord. Ảnh không còn khả dụng lúc ghi được bỏ qua và trả về trong kết quả. |
| 5 | addPhotos(ownerId, albumId, photoIds, requestId): ExecutionResult | public | Album, ảnh thuộc tài khoản | Thêm ảnh vào album có sẵn trong một giao dịch, bỏ qua ảnh đã có. Dùng cho U013, U023. |

:::

#### 3.3.4. Lớp SearchCriteria

Lớp giá trị chứa điều kiện của một lượt tìm. Dùng chung cho tìm trực tiếp, lịch sử tìm kiếm và trạng thái hội thoại, nhờ đó yêu cầu nối tiếp chỉ thay đúng điều kiện được nêu.

Mô tả nội dung và từ khóa chữ trong ảnh được tách thành hai thuộc tính vì cách xử lý khác nhau: mô tả được dịch sang tiếng Anh để tạo vector, còn từ khóa phải giữ nguyên để đối chiếu với văn bản OCR. Nếu dịch cả từ khóa, các tên quán hay chữ trên biển hiệu sẽ bị biến đổi và không còn khớp.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | contentText: String | private | Có thể rỗng; tối đa 32 token sau dịch | Mô tả nội dung ảnh. |
| 2 | ocrKeyword: String | private | Có thể rỗng | Chữ cần tìm trong ảnh. Giữ nguyên, không dịch. |
| 3 | timeType: TimeType | private | CAPTURED hoặc UPLOADED; mặc định UPLOADED | Loại thời gian áp dụng cho bộ lọc ngày. |
| 4 | dateFrom, dateTo: Date | private | Có thể rỗng; dateFrom ≤ dateTo | Từ đầu ngày bắt đầu đến hết ngày kết thúc, múi giờ Việt Nam. |
| 5 | provinceCode: String | private | Có thể rỗng; thuộc danh mục hỗ trợ | Tỉnh/thành cần lọc. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | validate(): ValidationResult | public | - | Có ít nhất một điều kiện; khoảng ngày hợp lệ. Trả trường cần sửa. |
| 2 | isFilterOnly(): boolean | public | - | Không có mô tả và từ khóa: bỏ qua dịch, embedding; xếp ảnh mới đến cũ. |
| 3 | mergeWith(changes): SearchCriteria | public | - | Tạo điều kiện mới chỉ thay các trường được nêu, giữ timeType trừ khi được yêu cầu đổi. |
| 4 | describe(): String | public | - | Mô tả điều kiện đang áp dụng để hiển thị cho người dùng. |

:::

#### 3.3.5. Lớp SearchService

Lớp dịch vụ điều phối một lượt tìm. Chọn các luồng cần chạy, chuẩn bị vector truy vấn khi có mô tả nội dung và tổng hợp kết quả. Không kiểm tra giới hạn gửi; việc này thực hiện ở lớp API trước khi gọi.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | matchers: List\<SearchMatcher\> | private | Ít nhất một phần tử | Các luồng chấm điểm: nội dung, chữ, metadata. |
| 2 | translator: QueryTranslator | private | Not Null | Dịch mô tả tiếng Việt sang tiếng Anh. |
| 3 | textEncoder: TextEncoder | private | Not Null | Đếm token, tạo vector truy vấn. |
| 4 | ranker: ResultRanker | private | Not Null | Tổng hợp và xếp hạng kết quả. |
| 5 | historyService: SearchHistoryService | private | Not Null | Lưu lịch sử tìm trực tiếp. |
| 6 | maxQueryTokens: int | private | Mặc định 32 | Giới hạn token của mô tả sau dịch. |
| 7 | maxResults: int | private | Mặc định 100 | Số ảnh tối đa trả về trong một lượt tìm. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | search(ownerId, criteria, origin): SearchResult | public | criteria hợp lệ; đã qua giới hạn gửi và kiểm tra mã yêu cầu | Chạy các luồng trong phạm vi bộ lọc, tổng hợp kết quả. origin là DIRECT thì lưu SearchRecord; AGENT thì không. |
| 2 | prepareQueryVector(contentText): Vector | private | Chỉ gọi khi có mô tả nội dung | Dịch nếu cần, kiểm tra token, tạo vector 1.024 chiều. Báo lỗi riêng khi quá dài hoặc tạo vector lỗi, không trả kết quả rỗng. |
| 3 | selectMatchers(criteria): List\<SearchMatcher\> | private | - | Chỉ chọn luồng cần thiết theo điều kiện có trong criteria. |

:::

#### 3.3.6. Lớp SearchRecord

Lớp thực thể lưu một lượt tìm trực tiếp theo search_id để người dùng xem lại mà không chạy lại tìm kiếm.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | searchId: UUID | private | Khóa, Not Null | Mã lượt tìm. |
| 2 | ownerId: UUID | private | Not Null, tham chiếu User | Tài khoản thực hiện. |
| 3 | criteria: SearchCriteria | private | Not Null | Truy vấn và bộ lọc đã dùng. |
| 4 | status: SearchStatus | private | Not Null | Hoàn tất, chưa đầy đủ, không có ảnh hoặc lỗi. |
| 5 | photoIds: List\<UUID\> | private | Có thứ tự, có thể rỗng | Kết quả theo thứ tự xếp hạng. Không lưu URL. |
| 6 | createdAt: DateTime | private | Not Null | Thời điểm tìm. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | toRetryCriteria(): SearchCriteria | public | - | Nạp lại điều kiện để tìm lại, giữ khoảng ngày đã lưu. Lượt tìm lại có search_id mới. |

:::

#### 3.3.7. Lớp Conversation

Lớp thực thể đại diện cho một cuộc hội thoại với tác nhân. Gom tin nhắn, trạng thái và danh sách ảnh của phản hồi mới nhất theo conversation_id.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | conversationId: UUID | private | Khóa, Not Null | Mã hội thoại. |
| 2 | ownerId: UUID | private | Not Null, tham chiếu User | Tài khoản sở hữu. |
| 3 | title: String | private | Có thể rỗng | Tiêu đề hiển thị trong danh sách. |
| 4 | state: ConversationState | private | Not Null; rỗng khi tạo mới | Trạng thái hiện tại của hội thoại. |
| 5 | latestPhotoIds: List\<UUID\> | private | Có thứ tự, có thể rỗng | Ảnh của phản hồi mới nhất. Rỗng nếu phản hồi đó không trả ảnh. |
| 6 | createdAt, updatedAt: DateTime | private | Not Null | Dùng để sắp xếp lịch sử hội thoại. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | belongsTo(userId): boolean | public | - | Kiểm tra hội thoại thuộc tài khoản. |
| 2 | appendTurn(userMessage, reply, newState, photoIds, requestId): void | public | Mã yêu cầu chưa được ghi; nếu đã ghi thì không ghi lại | Lưu tin nhắn, phản hồi, trạng thái mới và thay danh sách ảnh mới nhất. |
| 3 | loadMessages(page): List\<Message\> | public | - | Tải tin nhắn theo từng phần, theo thứ tự thời gian. |

:::

#### 3.3.8. Lớp Message

Lớp thực thể lưu một tin nhắn của người dùng hoặc phản hồi của tác nhân. Loại tin nhắn giúp ứng dụng hiển thị đúng câu hỏi lại, kết quả tìm hoặc đề xuất.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | messageId: UUID | private | Khóa, Not Null | Mã tin nhắn. |
| 2 | conversationId: UUID | private | Not Null, tham chiếu Conversation | Hội thoại chứa tin nhắn. |
| 3 | role: MessageRole | private | USER hoặc AGENT | Người gửi. |
| 4 | kind: MessageKind | private | Not Null | Văn bản, câu hỏi lại, kết quả tìm, đề xuất, kết quả thực hiện hoặc lỗi. |
| 5 | content: String | private | Not Null | Nội dung tin nhắn. |
| 6 | requestId: UUID | private | Not Null | Mã yêu cầu của lượt; chống lưu trùng. |
| 7 | proposalId: UUID | private | Có thể rỗng | Đề xuất gắn với tin nhắn, nếu có. |
| 8 | createdAt: DateTime | private | Not Null | Thời điểm tạo. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | toContextLine(): String | public | - | Rút gọn nội dung khi đưa vào ngữ cảnh gửi mô hình ngôn ngữ. |

:::

#### 3.3.9. Lớp ConversationState

Lớp giá trị lưu những gì tác nhân đã hiểu trong hội thoại. Nhờ lớp này, yêu cầu nối tiếp chỉ thay đổi điều kiện được nêu, câu trả lời cho câu hỏi lại được dùng để hoàn thiện tác vụ đang chờ, và không cần gửi toàn bộ lịch sử cho mô hình ngôn ngữ.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | currentTask: TaskType | private | Mặc định NONE | Tác vụ đang thực hiện: tìm ảnh, tạo album từ kết quả, xem thông tin... |
| 2 | criteria: SearchCriteria | private | Có thể rỗng | Điều kiện tìm hiện tại. |
| 3 | selectedPhotoIds: List\<UUID\> | private | Có thể rỗng | Ảnh người dùng đang chọn trên giao diện. |
| 4 | selectedAlbumId: UUID | private | Có thể rỗng | Album đang được nhắc tới. |
| 5 | missingInfo: List\<MissingField\> | private | Có thể rỗng | Thông tin còn thiếu, cần hỏi lại. |
| 6 | pendingProposalId: UUID | private | Có thể rỗng; tối đa một | Đề xuất đang chờ xác nhận. |
| 7 | clarificationCount: int | private | Từ 0 đến 2 | Số lần đã hỏi lại cho tác vụ hiện tại. Khi đạt 2, chuyển sang bổ sung trên giao diện. |
| 8 | focusPhotoIds: List\<UUID\> | private | Có thứ tự, có thể rỗng | Danh sách ảnh đang được bàn tới, dùng để hiểu tham chiếu như “ảnh thứ 3”. Giữ nguyên qua các lượt hỏi lại (mục 3.2.6). |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | empty(): ConversationState | public static | - | Trạng thái rỗng cho hội thoại mới; không lấy từ hội thoại khác. |
| 2 | applyIntent(intent): ConversationState | public | Tham chiếu trong intent đã được ánh xạ | Tạo trạng thái mới, chỉ thay trường được nêu. Đổi tác vụ thì đề xuất đang chờ hết hiệu lực. |
| 3 | needsClarification(): boolean | public | - | Trả true khi còn thông tin thiếu. |
| 4 | clarificationQuestion(): String | public | needsClarification() là true | Câu hỏi cho phần còn thiếu, nêu rõ các điều kiện đã giữ lại. |
| 5 | toContext(): String | public | - | Dạng rút gọn của trạng thái để đưa vào ngữ cảnh. |

:::

#### 3.3.10. Lớp AgentService

Lớp dịch vụ điều phối một lượt hội thoại. Tác vụ chỉ đọc được thực hiện và trả kết quả ngay; tác vụ thay đổi dữ liệu chỉ tạo đề xuất, không thực thi.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | intentParser: IntentParser | private | Not Null | Hiểu yêu cầu tiếng Việt. |
| 2 | contextBuilder: ContextBuilder | private | Not Null | Tạo ngữ cảnh trong giới hạn token. |
| 3 | toolGateway: ToolGateway | private | Not Null | Gọi các chức năng được cấp phép. |
| 4 | proposalService: ProposalService | private | Not Null | Tạo đề xuất thay đổi dữ liệu. |
| 5 | conversationRepository | private | Not Null | Đọc, lưu hội thoại. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | handleMessage(ownerId, conversationId, text, requestId): AgentReply | public | Đã qua giới hạn gửi và kiểm tra mã yêu cầu; hội thoại thuộc tài khoản | Xử lý một lượt theo mục 3.2.6, trả câu hỏi lại, kết quả, đề xuất hoặc thông báo giới hạn. |
| 2 | resolveReferences(intent, conversation): ParsedIntent | private | - | Ánh xạ tham chiếu vào ảnh, album trong cùng hội thoại: ưu tiên đối tượng đang chọn trên giao diện, sau đó đến focusPhotoIds của trạng thái (mục 3.2.6). Chưa rõ thì thêm vào thông tin còn thiếu. |
| 3 | dispatch(state, ownerId, requestId): AgentReply | private | Đủ thông tin | Tác vụ chỉ đọc thì gọi ToolGateway; tác vụ thay đổi dữ liệu thì gọi ProposalService. |

:::

#### 3.3.11. Lớp IntentParser

Giao diện (interface) chuyển câu tiếng Việt và ngữ cảnh thành ý định có cấu trúc. Tách thành giao diện để thay mô hình ngôn ngữ mà không đổi AgentService, vì mô hình chưa được chốt. Lớp này không truy cập cơ sở dữ liệu hay kho ảnh.

- **Kế thừa từ:** Không. Được hiện thực bởi LlmIntentParser.

**Danh sách thuộc tính**

Không có (giao diện).

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | parse(context): ParsedIntent | public | Ngữ cảnh trong giới hạn token | Trả loại tác vụ, phần điều kiện thay đổi, tham chiếu, thông tin còn thiếu và cờ ngoài phạm vi. Chữ người dùng muốn tìm trong ảnh, thường đặt trong ngoặc kép hoặc đứng sau cụm “có chữ”, được đưa vào từ khóa chữ thay vì mô tả nội dung. |

:::

#### 3.3.12. Lớp ActionProposal

Lớp trừu tượng cho mọi đề xuất thay đổi dữ liệu qua tác nhân. Xác nhận gắn với đúng mã và phiên bản đề xuất, nên sửa đề xuất hoặc mở lại hội thoại cũ không làm xác nhận cũ có hiệu lực.

- **Kế thừa từ:** Không. Lớp con: CreateAlbumProposal và các đề xuất cho U022–U024.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | proposalId: UUID | protected | Khóa, Not Null | Mã đề xuất. |
| 2 | conversationId: UUID | protected | Not Null | Hội thoại tạo ra đề xuất. |
| 3 | ownerId: UUID | protected | Not Null | Tài khoản sở hữu. |
| 4 | version: int | protected | ≥ 1, tăng sau mỗi lần sửa | Phiên bản người dùng đang xem. Mỗi lần sửa cũng đặt lại thời hạn. |
| 5 | status: ProposalStatus | protected | Not Null | Đang chờ, đã hủy, hết hiệu lực, đang thực hiện, đã thực hiện, một phần, thất bại. |
| 6 | createdAt: DateTime | protected | Not Null | Thời điểm tạo. |
| 7 | expiresAt: DateTime | protected | 30 phút sau lần tạo hoặc sửa gần nhất | Sau thời điểm này không xác nhận được (mục 3.2.7). |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | describeChanges(): String | public abstract | - | Nội dung hiển thị trước khi xác nhận: thao tác, đối tượng, thay đổi. |
| 2 | isConfirmable(version, now): boolean | public | - | Trả true khi đang chờ, đúng phiên bản và chưa hết hạn. |
| 3 | cancel(): void | public | Đang chờ | Hủy đề xuất, không thay đổi dữ liệu. |
| 4 | supersede(): void | public | Đang chờ | Đánh dấu hết hiệu lực khi người dùng chuyển tác vụ hoặc có đề xuất mới. |

:::

#### 3.3.13. Lớp CreateAlbumProposal

Đề xuất tạo album từ ảnh tìm được (U018). Người dùng sửa tên, thêm hoặc bỏ ảnh trước khi xác nhận.

- **Kế thừa từ:** ActionProposal.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | albumName: String | private | Not Null, đã bỏ khoảng trắng đầu cuối | Tên album dự kiến. |
| 2 | photoIds: List\<UUID\> | private | Có thứ tự, không lặp, tối đa 100 | Ảnh dự kiến thêm vào album. |
| 3 | basedOnPartialSearch: boolean | private | Mặc định false | Đề xuất được lập từ kết quả tìm chưa đầy đủ (U018 kịch bản 2b). |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | rename(newName): void | public | Đang chờ | Đổi tên dự kiến, tăng phiên bản. |
| 2 | addPhotos(photoIds), removePhotos(photoIds): void | public | Đang chờ; tổng số ảnh không quá 100 | Thêm ảnh từ bộ chọn thư viện hoặc từ kết quả tìm thêm, hoặc bỏ ảnh; loại ảnh trùng và tăng phiên bản. |
| 3 | isEmpty(): boolean | public | - | Danh sách ảnh rỗng thì cho chọn thêm ảnh hoặc chuyển U021. |
| 4 | describeChanges(): String | public | - | Tên album, số ảnh và danh sách ảnh sẽ thêm. |

:::

#### 3.3.14. Lớp ProposalService

Lớp dịch vụ quản lý vòng đời đề xuất: tạo, sửa, hủy, xác nhận, thực thi và tra cứu kết quả. Là nơi duy nhất chuyển đề xuất đã xác nhận thành thao tác thay đổi dữ liệu.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | proposalRepository | private | Not Null | Đọc, lưu đề xuất. |
| 2 | albumService: AlbumService | private | Not Null | Kiểm tra lại và thực thi thao tác album. |
| 3 | idempotencyGuard: IdempotencyGuard | private | Not Null | Trả kết quả cũ khi xác nhận được gửi lại. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | createAlbumProposal(conversation, name, photoIds): CreateAlbumProposal | public | Hội thoại thuộc tài khoản | Tạo đề xuất phiên bản 1; đề xuất đang chờ trước đó hết hiệu lực. |
| 2 | editProposal(proposalId, changes): ActionProposal | public | Đề xuất đang chờ | Áp dụng thay đổi của người dùng, trả phiên bản mới. |
| 3 | confirm(ownerId, proposalId, version, requestId): ExecutionResult | public | isConfirmable() là true | Kiểm tra lại quyền, tên, ảnh. Nếu nội dung phải đổi thì cập nhật đề xuất và yêu cầu xác nhận lại; ngược lại thực thi qua AlbumService. Gửi lại cùng mã trả kết quả cũ. |
| 4 | cancel(proposalId): void | public | Đề xuất đang chờ | Hủy đề xuất. |
| 5 | getResult(requestId): ExecutionResult | public | - | Tra kết quả của một lần xác nhận sau khi mất kết nối, để ứng dụng biết album đã được tạo hay chưa trước khi cho thử lại. |

:::

#### 3.3.15. Lớp RequestRecord

Lớp thực thể lưu trạng thái của từng mã yêu cầu do ứng dụng tạo. Dùng để trả kết quả cũ khi gửi trùng, kiểm tra kết quả sau mất kết nối và báo lại phần không thực hiện được.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | requestId: UUID | private | Khóa, Not Null | Mã yêu cầu, giữ nguyên khi ứng dụng gửi lại. |
| 2 | ownerId: UUID | private | Not Null | Tài khoản gửi yêu cầu. |
| 3 | operation: OperationType | private | Not Null | Tìm ảnh, gửi tin nhắn, tạo album, thêm ảnh... |
| 4 | status: RequestStatus | private | Not Null | Đang xử lý, thành công, thất bại hoặc một phần. |
| 5 | resultRef: String | private | Có thể rỗng | Mã kết quả: search_id, album_id hoặc message_id. |
| 6 | completedItems, skippedItems: List\<UUID\> | private | Có thể rỗng | Đối tượng đã xử lý và đối tượng bị bỏ qua vì không còn khả dụng. |
| 7 | createdAt, updatedAt: DateTime | private | Not Null | Thời điểm tạo và cập nhật. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | markSucceeded(resultRef): void | public | Đang xử lý | Ghi thành công và mã kết quả. |
| 2 | markPartial(done, skipped): void | public | Đang xử lý | Ghi phần đã xong và phần bị bỏ qua. |
| 3 | markFailed(reason): void | public | Đang xử lý | Ghi thất bại. Không có dữ liệu nào bị thay đổi nên có thể gửi lại cùng mã yêu cầu. |

:::

#### 3.3.16. Các lớp hỗ trợ

<!-- Nếu giảng viên yêu cầu mỗi lớp một bảng đặc tả đầy đủ, tách từng dòng dưới đây thành một mục theo khung 3.3.1. -->

::: {.spec-table .class-list}

| Lớp | Nhóm | Trách nhiệm và phương thức chính | Use Case liên quan |
|---|---|---|---|
| SearchController, AgentController | Tìm kiếm, Tác nhân | Nhận yêu cầu, xác thực, gọi RateLimiter và IdempotencyGuard trước khi chuyển cho lớp dịch vụ. | U016–U019 |
| RateLimiter | Dùng chung | check(ownerId, kind): giới hạn ban đầu 10 yêu cầu mới/phút/tài khoản, một lượt tìm đang chạy; vượt thì trả HTTP 429 kèm thời gian chờ. Lượt gọi nội bộ từ tác nhân không tính thêm. | U016, U017 |
| IdempotencyGuard | Dùng chung | begin(requestId), lookup(requestId), complete(requestId, result): đọc, ghi RequestRecord; gửi trùng thì trả trạng thái hoặc kết quả đã có. Yêu cầu đã thất bại thì cho thực hiện lại với cùng mã. | U016–U019 |
| AndroidSessionManager | Android | logoutLocal(): xóa token và cache theo tài khoản, dừng SSE, hủy yêu cầu hiển thị; hoạt động khi mất mạng. Đổi tài khoản không dùng cache của tài khoản cũ. | U002, U004 |
| BackendAuthAdapter | Tài khoản | Hiện thực AuthGateway bằng login_credentials, email_verifications, sessions; dùng thư viện Argon2id và xác minh Google, không tự viết thuật toán mật mã. | U001–U005 |
| GoogleIdTokenVerifier | Tài khoản | verify(idToken): xác minh chữ ký/issuer/audience/expiry theo thư viện Google, trả googleSub và email để đối chiếu; email không thay thế định danh sub. | U002, U005 |
| LoginCredential, VerificationChallenge, Session | Tài khoản | Credential giữ userId, passwordHash tùy chọn và googleSub duy nhất; challenge giữ email/purpose, hash mã, hạn dùng, số lần thử, dữ liệu đăng ký chờ đã băm và trạng thái; session giữ userId, hash access/refresh token, hạn dùng và trạng thái thu hồi. | U001–U005 |
| StorageGateway | Lưu trữ | put(), read(), delete(), sign(): truy cập Storage riêng tư bằng khóa tệp. Không lưu URL có thời hạn như dữ liệu bền vững. | U005–U010 |
| StoragePlan, StorageUsage | Thư viện | Gói có planId, tên và limitBytes; kết quả dung lượng gồm usedBytes, remainingBytes, limitBytes, photoCount. | U006, U015 |
| UploadResult, UploadItem | Thư viện | itemId ổn định, tên đã lưu, photoId, trạng thái và lý do lỗi từng tệp; phân biệt lưu tệp thành công với xử lý nền. | U006 |
| ExecutionResult, OperationItemResult | Dùng chung | requestId, resultRef, trạng thái; từng đối tượng có targetId, trạng thái, lỗi và canRetry. Kết quả lưu bền vững để tra cứu hoặc tiếp tục phần chưa xong. | U010–U014, U018, U021–U024 |
| PhotoUrlSigner | Dùng chung | sign(ownerId, photoId): kiểm tra quyền rồi cấp URL có thời hạn; không lưu URL. | U016, U019 |
| SearchMatcher | Tìm kiếm | Lớp trừu tượng. match(ownerId, criteria, queryVector): chấm điểm theo mã ảnh, chỉ trên ảnh đã xử lý thành công cho luồng đó. | U016 |
| VectorMatcher | Tìm kiếm | Kế thừa SearchMatcher. So sánh cosine giữa vector truy vấn và vector ảnh cùng checkpoint; giữ ảnh có độ tương đồng từ minVectorScore (mặc định 0,20) trở lên. | U016 |
| OcrMatcher | Tìm kiếm | Kế thừa SearchMatcher. Đối chiếu văn bản OCR đã chuẩn hóa, hỗ trợ gõ không dấu. | U016 |
| MetadataFilter | Tìm kiếm | Kế thừa SearchMatcher. Lọc thời gian, tỉnh/thành; ảnh thiếu dữ liệu không đạt bộ lọc. Là điều kiện bắt buộc, không tham gia chấm điểm. | U016 |
| QueryTranslator | Tìm kiếm | translate(text): dịch mô tả tiếng Việt sang tiếng Anh; bỏ qua nếu đã là tiếng Anh. | U016 |
| TextEncoder | Tìm kiếm | countTokens(text), encode(text): đếm token và tạo vector truy vấn 1.024 chiều. | U016 |
| ResultRanker | Tìm kiếm | rank(lists, criteria): gộp các danh sách bằng Reciprocal Rank Fusion (k = 60) và giữ tối đa 100 ảnh; chỉ lọc thì xếp mới đến cũ (mục 3.2.5). | U016 |
| SearchResult | Tìm kiếm | Kết quả một lượt: trạng thái, danh sách ảnh và điểm, số ảnh chưa xử lý, nguồn bị lỗi. Phân biệt không có ảnh với lỗi. | U016–U018 |
| SearchHistoryService | Tìm kiếm | save(), list(), delete(): giữ tối đa 10 lượt; chỉ xóa mục cũ nhất sau khi lưu lượt mới thành công. | U016 |
| ContextBuilder | Tác nhân | build(state, text, recentMessages): ưu tiên trạng thái và câu mới, rồi thêm các tin nhắn gần nhất; tối đa 4.000 token và 10 tin nhắn. | U017, U019 |
| ConversationService | Tác nhân | list(ownerId), open(ownerId, conversationId), delete(ownerId, conversationIds): xem, mở và xóa hội thoại sau xác nhận. Xóa tin nhắn, trạng thái và đề xuất của hội thoại, không xóa ảnh hoặc album. | U019 |
| ParsedIntent | Tác nhân | Kết quả của IntentParser: loại tác vụ, điều kiện thay đổi, tham chiếu, thông tin thiếu, cờ ngoài phạm vi. | U017–U024 |
| LlmIntentParser | Tác nhân | Hiện thực IntentParser bằng mô hình ngôn ngữ được chọn ở mục 3.1. | U017–U024 |
| ToolGateway | Tác nhân | invoke(tool, ownerId, args): chỉ gọi chức năng trong danh sách cấp phép (allowedTools), luôn dùng tài khoản hiện tại, không truy cập trực tiếp cơ sở dữ liệu. | U017–U024 |
| AlbumPhoto | Thư viện | Quan hệ ảnh–album: albumId, photoId, addedAt; cặp (albumId, photoId) không lặp. | U013, U018, U023 |
| RenameProposal, AlbumPhotosProposal, DeleteProposal | Tác nhân | Kế thừa ActionProposal cho đổi tên ảnh hoặc album, thêm hoặc loại ảnh khỏi album, xóa ảnh hoặc album. [Bổ sung thuộc tính khi đặc tả chi tiết U022–U024] | U022–U024 |

:::

#### 3.3.17. Lớp User

Thực thể hồ sơ ứng dụng và chủ sở hữu dữ liệu (U001–U005). Danh tính được xác thực bởi AuthGateway và ánh xạ trực tiếp tới userId; User không lưu mật khẩu, mã xác minh hay token.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | userId: UUID | private | Khóa, Not Null | Mã chủ sở hữu thống nhất cho mọi cách đăng nhập đã liên kết; AuthPrincipal.userId ánh xạ trực tiếp vào mã này, không có authSubject riêng. |
| 2 | email, displayName: String | private | Not Null | Email duy nhất; tên bỏ khoảng trắng đầu cuối, không rỗng. Email không được đổi qua cập nhật hồ sơ. |
| 3 | avatarKey: String | private | Có thể rỗng | Khóa tệp ảnh đại diện riêng tư; không lưu URL có thời hạn. |
| 4 | planId: UUID; usedBytes: long | private | Not Null; usedBytes ≥ 0 | Gói dung lượng và số byte của ảnh đã lưu hoàn tất. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | updateProfile(displayName, avatarKey): void | public | Tên hợp lệ | Chỉ thay tên và ảnh đại diện; không sửa hồ sơ Google hay email đăng nhập. |
| 2 | belongsTo(principalUserId): boolean | public | Danh tính đã xác minh | Đối chiếu userId của hồ sơ với mã chủ thể do Backend xác thực, không tin userId do ứng dụng tự khai. |

:::



#### 3.3.18. Lớp AuthService

Điều phối đăng ký, đăng nhập, khôi phục, liên kết danh tính và mật khẩu (U001–U005). AuthGateway tách nghiệp vụ khỏi cơ chế xác thực; BackendAuthAdapter quản lý xác thực ứng dụng và dùng GoogleIdTokenVerifier cho Google. Supabase phục vụ PostgreSQL/Storage; không dùng Supabase Auth trong phương án này. Backend kiểm tra phiên và quyền cho mọi API nghiệp vụ.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | authGateway: AuthGateway | private | Not Null | Đi qua BackendAuthAdapter: băm mật khẩu, xác minh Google, quản lý challenge và phiên của ứng dụng; chỉ có một nguồn dữ liệu xác thực. |
| 2 | userRepository, quotaService | private | Not Null | Khởi tạo hoặc lấy lại đúng hồ sơ và hạn mức; thao tác khởi tạo có thể gửi lại an toàn. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | register(input): VerificationChallenge | public | Tên hợp lệ; email đúng dạng; mật khẩu ≥ 8 ký tự, có hoa, thường, số và xác nhận khớp | Băm mật khẩu trước và giữ pendingRegistration gồm tên, email và passwordHash trong challenge ngắn hạn; không giữ mật khẩu thô. Chỉ tạo tài khoản sau xác minh; gửi lại mã vô hiệu mã trước, hủy/hết hạn dọn dữ liệu chờ. |
| 2 | verifyRegistration(challengeId, code): AuthResult | public | Mã đúng email/mục đích, còn hạn, chưa dùng | Hoàn tất xác minh rồi bảo đảm đúng một hồ sơ và thư viện; lỗi khởi tạo được báo và có thể tiếp tục an toàn. |
| 3 | loginEmail(email, password): AuthResult | public | Dữ liệu hợp lệ | Lỗi chung Email hoặc mật khẩu không đúng; không ghi bí mật vào log. |
| 4 | loginGoogle(identityProof): AuthResult | public | Bằng chứng Google được xác minh qua AuthGateway | Danh tính đã liên kết dùng cùng userId. Email trùng chưa liên kết phải chứng minh quyền tài khoản hiện có, không tự gộp chỉ theo email. |
| 5 | linkIdentity(ownerId, identityProof, reauthProof): AuthResult | public | Xác thực lại cả tài khoản hiện tại và danh tính cần liên kết | Hủy liên kết không tạo hồ sơ, thư viện hoặc phiên mới. |
| 6 | requestPasswordReset(email), resetPassword(challengeId, code, newPassword): AuthResult | public | Tài khoản có mật khẩu; mã đúng mục đích, một lần | Chỉ thay mật khẩu sau xác minh và kiểm tra hợp lệ; lỗi giữ mật khẩu cũ. Thiết lập mật khẩu cho tài khoản Google dùng challenge riêng của U005. |
| 7 | changePassword(ownerId, currentProof, newPassword): AuthResult | public | Xác thực lại; mật khẩu mới hợp lệ | Cập nhật password_hash trong login_credentials; không thay mật khẩu Google. |
| 8 | logout(session): void | public | Phiên hiện tại | Thu hồi phiên ứng dụng trong sessions; AndroidSessionManager luôn xóa phiên và dữ liệu cá nhân trên thiết bị kể cả khi mất mạng. |
| 9 | setInitialPassword(ownerId, challengeId, code, newPassword): AuthResult | public | Chủ tài khoản Google đã đăng nhập; mã thiết lập gửi đúng email của tài khoản | Xác minh mã và mật khẩu mới trước khi gọi AuthGateway.setPassword(); chỉ thêm phương thức mật khẩu vào cùng tài khoản. |

:::


#### 3.3.19. Lớp AuthGateway

Giao diện xác thực ứng dụng, hiện thực bởi BackendAuthAdapter. Adapter dùng các repository của login_credentials, email_verifications và sessions; mật khẩu được băm bằng thư viện Argon2id. GoogleIdTokenVerifier kiểm tra chữ ký, issuer, audience và hạn dùng, dùng sub làm định danh Google. Trùng email chỉ tạo trạng thái cần liên kết, chưa cấp phiên hoặc gắn google_sub cho đến khi người dùng chứng minh quyền tài khoản hiện có.

- **Kế thừa từ:** Giao diện (interface).

Giao diện không giữ trạng thái. Adapter và thư viện xác minh chạy trên máy chủ; bí mật băm/mã xác minh, khóa gửi email và token không được đưa vào LLM hoặc nhật ký.

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | verifySession(bearerToken): AuthPrincipal | public | Token phiên còn hiệu lực, chưa thu hồi | Băm bearer token, tìm phiên hợp lệ và trả AuthPrincipal gồm userId/sessionId; kiểm tra quyền bằng userId. |
| 2 | beginChallenge(email, purpose), verifyChallenge(id, code): VerifiedChallenge | public | Mã gắn email, mục đích và yêu cầu | Phân biệt đăng ký, khôi phục và thiết lập mật khẩu; mã cũ vô hiệu khi gửi mã mới. |
| 3 | signInEmail(), verifyGoogle(), linkIdentity(): AuthResult | public | Theo hợp đồng AuthService | Backend đối chiếu password_hash; Google được xác minh bằng thư viện, tra google_sub trước rồi mới xét email và bước liên kết có xác thực lại. |
| 4 | setPassword(), revokeSession(): AuthResult | public | Bằng chứng phù hợp thao tác | Cập nhật hash mật khẩu hoặc thu hồi phiên nguyên tử; token phiên chỉ lưu dạng hash. Không lưu raw token vào RequestRecord. |

:::


#### 3.3.20. Lớp UserService

Đọc và cập nhật hồ sơ ứng dụng theo U005. Không đổi email đăng nhập hoặc hồ sơ Google.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | userRepository, storageGateway | private | Not Null | Lưu hồ sơ và ảnh đại diện. |
| 2 | authService: AuthService | private | Not Null | Chuyển các yêu cầu thiết lập/đổi mật khẩu sang luồng xác thực lại. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | getProfile(ownerId): UserProfile | public | Phiên hợp lệ | Chỉ trả hồ sơ của tài khoản hiện tại. |
| 2 | updateDisplayName(ownerId, name): UserProfile | public | Tên sau trim không rỗng | Chỉ trả tên mới khi đã lưu; hủy hoặc lỗi giữ tên cũ. |
| 3 | updateAvatar(ownerId, file, requestId): UserProfile | public | Tệp PNG/JPG/JPEG mở được | Lưu tệp mới trước, cập nhật khóa hồ sơ rồi thu hồi tệp cũ; lỗi ghi hồ sơ dọn tệp mới và giữ khóa cũ. |

:::



#### 3.3.21. Lớp PhotoService

Nghiệp vụ thư viện ảnh dùng chung cho giao diện và tác nhân (U007–U010, U020, U022, U024).

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | photoRepository, albumRepository | private | Not Null | Đọc, ghi ảnh và liên kết trong phạm vi ownerId. |
| 2 | storageGateway, quotaService, idempotencyGuard | private | Not Null | Quản lý tệp, dung lượng và tiến độ thao tác có thể gửi lại. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | list(ownerId, filter, page): PhotoPage | public | Có phân trang | Danh sách thư viện hoặc yêu thích; không tải toàn bộ ảnh gốc. |
| 2 | getDetail(ownerId, photoId): PhotoDetail | public | Kiểm tra lại chủ sở hữu | Trả tên, kích thước, ngày tải lên, ngày chụp/GPS nếu có. Thiếu metadata ghi chưa có thông tin, không thay bằng ngày tải lên. |
| 3 | listMemories(ownerId, localDate, page): PhotoPage | public | Mốc 1, 2, 5, 10 năm | Đối chiếu cùng ngày/tháng theo UTC+7, bỏ ảnh thiếu ngày chụp; không tự dùng ngày tải lên. |
| 4 | setFavorite(ownerId, photoId, value, requestId): Photo | public | Ảnh thuộc tài khoản | Ghi trạng thái đích thay vì lệnh đảo; gửi lại không đảo hai lần. Không đổi dung lượng. |
| 5 | rename(ownerId, photoId, name, requestId): Photo | public | Trim, không rỗng, không trùng ảnh khác; tối đa 255 ký tự | Chỉ đổi tên hiển thị, không đổi storageKey, OCR, embedding hoặc liên kết album. |
| 6 | delete(ownerId, photoIds, requestId): ExecutionResult | public | Đúng danh sách đã xác nhận | Đánh dấu đang xóa để chặn hiển thị và worker; xóa tệp, metadata và liên kết, cập nhật quota đúng một lần. Ghi tiến độ để tiếp tục bước còn lỗi; chỉ báo xong khi tất cả bước đã xong. |

:::


#### 3.3.22. Lớp UploadService

Điều phối U006 theo từng tệp, dùng mã mục tải ổn định trong mã yêu cầu. Một tệp lỗi không làm mất các ảnh đã lưu.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | storageGateway, photoRepository, jobRepository | private | Not Null | Lưu tệp, thông tin ảnh và tạo việc xử lý nền. |
| 2 | quotaService, idempotencyGuard | private | Not Null | Giữ chỗ dung lượng và tránh lưu lặp khi mất kết nối. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | validateFiles(ownerId, files): UploadPlan | public | Quyền truy cập tệp đã được Android cấp | Backend kiểm tra nội dung mở được, PNG/JPG/JPEG và kích thước; ảnh trùng tên được thêm (1), (2)… trước phần mở rộng, không ghi đè. |
| 2 | upload(ownerId, requestId, items): UploadResult | public | Mỗi itemId ổn định, đầu vào không đổi khi gửi lại | Backend tạo thumbnail khi chuẩn bị tệp, lưu tệp gốc/thumbnail trong Storage riêng tư; sau khi tệp gốc lưu thành công, ghi Photo, chuyển quota giữ chỗ sang đã dùng và tạo ImageJob trong một giao dịch DB. Lỗi thumbnail cho dùng ảnh xem trước thay thế và tạo lại sau; lỗi lưu ảnh gốc/DB phải dọn tệp tạm và hoàn trả giữ chỗ. Worker phân tích chỉ đọc tệp. |
| 3 | retryFailed(ownerId, requestId, itemIds): UploadResult | public | Chỉ các mục chưa lưu thành công | Tra kết quả trước; giữ photoId/tệp của mục đã xong, không tải lại hoặc cộng dung lượng lần nữa. |
| 4 | getResult(ownerId, requestId): UploadResult | public | Yêu cầu thuộc tài khoản | Trả tiến độ và lỗi riêng mỗi tệp, phân biệt đã lưu với đang phân tích. |

:::


#### 3.3.23. Lớp StorageQuotaService

Quản lý hạn mức theo byte của tệp ảnh gốc đã lưu cho U006, U010 và U015. Thumbnail và ảnh đại diện là dữ liệu dẫn xuất/hồ sơ, không cộng vào usedBytes của thư viện; chi phí lưu trữ thực tế có thể lớn hơn số hiển thị. Album chỉ chứa liên kết nên thêm/gỡ hoặc xóa album không đổi dung lượng.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | quotaRepository | private | Not Null | Số byte đã dùng và các giữ chỗ đang hiệu lực theo chủ sở hữu. |
| 2 | planRepository | private | Not Null | Giới hạn gói, cấu hình riêng; không có thanh toán trực tuyến. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | getUsage(ownerId): StorageUsage | public | Phiên hợp lệ | Trả usedBytes, remainingBytes, limitBytes và số ảnh đã lưu; giữ chỗ đang tải không được báo là ảnh đã lưu. |
| 2 | reserve(ownerId, itemId, bytes): Reservation | public | bytes > 0; used + reserved + bytes ≤ limit | Kiểm tra và giữ chỗ nguyên tử theo tài khoản; hai lượt tải đồng thời không vượt quota. |
| 3 | commitReservation(ownerId, itemId, photoId): void | public | Tệp và bản ghi ảnh đã lưu | Chuyển giữ chỗ sang usedBytes cùng giao dịch lưu Photo, đúng một lần theo itemId. |
| 4 | releaseReservation(ownerId, itemId), releaseDeletedPhoto(ownerId, photoId): void | public | Đã ghi nhận thất bại hoặc đã xóa tệp thành công | Hoàn trả giữ chỗ khi lỗi tải; chỉ trừ dung lượng ảnh khi đã xóa hoàn tất, không trừ lặp khi gửi lại. |

:::


#### 3.3.24. Lớp ImageJob

Thực thể công việc xử lý một bước metadata, OCR hoặc embedding của một ảnh đã lưu.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | jobId, photoId: UUID; jobType: ProcessingType | private | Not Null | Loại bước; không tạo hai công việc đang hoạt động cho cùng ảnh và bước. |
| 2 | status: ProcessingStatus; attemptCount: int | private | Not Null; attemptCount ≥ 0 | Chờ, đang xử lý, thành công hoặc thất bại. |
| 3 | leaseUntil: DateTime; lastError: String | private | Có thể rỗng | Thời hạn giữ việc và lỗi của lần xử lý; khôi phục việc nếu worker dừng giữa chừng. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | claim(now, leaseUntil): boolean | public | Chờ hoặc lease cũ hết hạn | Nhận việc nguyên tử; hai worker không đồng thời ghi kết quả cho cùng lần xử lý. |
| 2 | complete(result), fail(reason): void | public | Đúng lease và ảnh còn hoạt động | Ghi kết quả/trạng thái; không phục hồi ảnh đã xóa và không đổi quota. |

:::


#### 3.3.25. Lớp ImageProcessingWorker

Worker Python xử lý ảnh nền. Metadata thiếu là kết quả hợp lệ; xử lý thành công không đồng nghĩa phải có EXIF, GPS hay chữ OCR.

- **Kế thừa từ:** Không.

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | jobRepository, photoRepository, storageGateway | private | Not Null | Nhận việc, đọc tệp và ghi kết quả trong quyền được cấp; không tạo/xóa tệp người dùng. |
| 2 | metadataReader, ocrEngine, imageEncoder | private | Not Null | Pillow, PaddleOCR và PE-Core-L14-336; checkpoint tương thích bộ mã hóa truy vấn. |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | processNext(): JobResult | public | Có việc nhận được bằng lease | Chạy đúng jobType, ghi trạng thái phần đó; tên/phiên bản mô hình và vector 1.024 chiều đi cùng nhau. |
| 2 | retryFailed(photoId, jobType): void | public | Ảnh còn tồn tại; chỉ bước thất bại | Không tải lại ảnh hoặc chạy lại các bước đã thành công. |
| 3 | recoverExpiredLeases(now): int | public | Lease hết hạn | Đưa việc bị bỏ dở về trạng thái có thể nhận; kiểm tra trạng thái ảnh trước khi ghi kết quả. |

:::

## 4. Thiết kế dữ liệu

### 4.1. Sơ đồ dữ liệu

*Vẽ sơ đồ dữ liệu của hệ thống, xác định các thành phần dữ liệu cần lưu trữ và mối quan hệ giữa chúng (khóa chính, khóa ngoại, bản số).*

::: {.figure-placeholder}
[Hình 4.1. Sơ đồ dữ liệu — `images/diagrams/04-so-do-du-lieu.png`]
:::

### 4.2. Đặc tả dữ liệu

*Nếu dùng cơ sở dữ liệu, mô tả từng bảng: tên thuộc tính, kiểu dữ liệu, ràng buộc giá trị, ràng buộc khóa và diễn giải. Sao chép khung bên dưới cho từng bảng.*

#### 4.2.1. Bảng [ten_bang_1]

[Mô tả dữ liệu mà bảng lưu trữ.]

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | [ten_thuoc_tinh] | [kiểu] | [Not Null, Auto Increment…] | [Ý nghĩa] |
| FK | [ten_thuoc_tinh] | [kiểu] | [Tham chiếu ten_bang.ten_cot] | [Ý nghĩa] |
|  | [ten_thuoc_tinh] | [kiểu] | [Ràng buộc] | [Ý nghĩa] |

:::

#### 4.2.2. Bảng [ten_bang_2]

[Mô tả dữ liệu mà bảng lưu trữ.]

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | [ten_thuoc_tinh] | [kiểu] | [Ràng buộc] | [Ý nghĩa] |

:::

#### 4.2.3. Dữ liệu lưu ngoài cơ sở dữ liệu

*Nếu lưu dữ liệu bằng tệp, kho lưu trữ đối tượng, chỉ mục tìm kiếm hoặc định dạng tự định nghĩa (JSON, XML…), mô tả cấu trúc, thuộc tính, ràng buộc kiểu dữ liệu và giá trị, kèm ví dụ nội dung. Xóa mục này nếu không áp dụng.*

**[Tên kho dữ liệu]**

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
|  | [ten_truong] | [kiểu] | [Ràng buộc] | [Ý nghĩa] |

:::

Ví dụ nội dung:

```json
{
  "[ten_truong]": "[giá trị ví dụ]"
}
```

## 5. Thiết kế giao diện người dùng

### 5.1. Sơ đồ màn hình

*Vẽ sơ đồ chuyển đổi giữa các màn hình và hộp thoại; ghi thao tác gây chuyển màn hình trên mũi tên. Danh sách màn hình lấy từ bản Figma của Template1.*

::: {.figure-placeholder}
[Hình 5.1. Sơ đồ màn hình — `images/diagrams/05-so-do-man-hinh.png`]
:::

::: {.spec-table .screen-list}

| STT | Màn hình | Mô tả | Use Case liên quan |
|---|---|---|---|
| 1 | [Tên màn hình] | [Mục đích của màn hình] | [U00x] |
| 2 | [Tên màn hình] | [Mục đích của màn hình] | [U00x] |

:::

### 5.2. Đặc tả màn hình

*Mỗi màn hình trong danh sách ở mục 5.1 có một mục đặc tả, đánh số theo cùng thứ tự. Sao chép khung bên dưới cho từng màn hình. Màn hình nhiều phần tử có thể chia bảng theo vùng (ví dụ: A. Thanh tiêu đề, B. Danh sách ảnh).*

#### 5.2.1. Màn hình [Tên màn hình 1]

::: {.figure-placeholder}
[Hình 5.2. Màn hình [Tên màn hình 1] — `images/screens/[nhom]/[ten-man-hinh].png`]
:::

**Thông tin chung**

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | [Tên màn hình] |
| Mô tả | [Mục đích và nội dung chính của màn hình] |
| Truy cập từ | [Màn hình hoặc thao tác dẫn tới màn hình này] |
| Use Case liên quan | [U00x] |

:::

**Danh sách phần tử**

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | [Tên phần tử] | [Button, Text Field, Image…] | [Dữ liệu hiển thị, kiểm tra hợp lệ, hành động khi chạm] |
| 2 | [Tên phần tử] | [Loại] | [Quy tắc] |

:::

#### 5.2.2. Màn hình [Tên màn hình 2]

::: {.figure-placeholder}
[Hình 5.3. Màn hình [Tên màn hình 2] — `images/screens/[nhom]/[ten-man-hinh].png`]
:::

**Thông tin chung**

::: {.spec-table .screen-info}

| Mục | Nội dung |
|---|---|
| Màn hình | [Tên màn hình] |
| Mô tả | [Mục đích và nội dung chính của màn hình] |
| Truy cập từ | [Màn hình hoặc thao tác dẫn tới màn hình này] |
| Use Case liên quan | [U00x] |

:::

**Danh sách phần tử**

::: {.spec-table .screen-elements}

| STT | Phần tử | Loại | Ràng buộc / Quy tắc xử lý |
|---|---|---|---|
| 1 | [Tên phần tử] | [Loại] | [Quy tắc] |

:::

## 6. Link Figma

[https://www.figma.com/design/wB7utfxWa1BQgDnc7TbQht](https://www.figma.com/design/wB7utfxWa1BQgDnc7TbQht)
