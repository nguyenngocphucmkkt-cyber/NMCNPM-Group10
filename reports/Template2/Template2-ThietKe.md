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

*Trình bày sơ đồ lớp của hệ thống, thể hiện thuộc tính, phương thức chính và quan hệ giữa các lớp (kế thừa, kết hợp, phụ thuộc).*

::: {.figure-placeholder}
[Hình 3.3. Sơ đồ lớp — `images/diagrams/03-so-do-lop.png`]
:::

### 3.3. Đặc tả lớp

*Mỗi lớp trong sơ đồ lớp có một mục đặc tả. Sao chép khung bên dưới cho từng lớp.*

#### 3.3.1. Lớp [TênLớp1]

[Mô tả vai trò của lớp trong hệ thống.]

- **Kế thừa từ:** [Tên lớp cha hoặc Không].

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | [tenThuocTinh] | [private] | [Not Null, Unique…] | [Ý nghĩa của thuộc tính] |
| 2 | [tenThuocTinh] | [private] | [Ràng buộc] | [Ý nghĩa của thuộc tính] |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | [tenPhuongThuc(thamSo)] | [public] | [Điều kiện gọi hoặc -] | [Chức năng, đầu vào, đầu ra] |
| 2 | [tenPhuongThuc(thamSo)] | [public] | [Điều kiện gọi hoặc -] | [Chức năng, đầu vào, đầu ra] |

:::

#### 3.3.2. Lớp [TênLớp2]

[Mô tả vai trò của lớp trong hệ thống.]

- **Kế thừa từ:** [Tên lớp cha hoặc Không].

**Danh sách thuộc tính**

::: {.spec-table .class-attributes}

| STT | Thuộc tính | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | [tenThuocTinh] | [private] | [Ràng buộc] | [Ý nghĩa của thuộc tính] |

:::

**Danh sách phương thức chính**

::: {.spec-table .class-methods}

| STT | Phương thức | Phạm vi | Ràng buộc | Mô tả |
|---|---|---|---|---|
| 1 | [tenPhuongThuc(thamSo)] | [public] | [Điều kiện gọi hoặc -] | [Chức năng, đầu vào, đầu ra] |

:::

## 4. Thiết kế dữ liệu

### 4.1. Sơ đồ dữ liệu

Các hình dưới đây thể hiện đủ 20 bảng cùng tên cột, khóa chính và khóa ngoại. Kiểu dữ liệu và ràng buộc chi tiết nằm ở mục 4.2.

![Hình 4.1a1. Quản lý tài khoản và xác minh email](images/diagrams/04-erd-tai-khoan.png)

![Hình 4.1a2. Phiên và xoay refresh token](images/diagrams/04-erd-phien.png)

![Hình 4.1b1. Ảnh, album và địa điểm](images/diagrams/04-erd-thu-vien.png)

![Hình 4.1b2. Tải ảnh và công việc xử lý nền](images/diagrams/04-erd-tai-anh.png)

![Hình 4.1c. Lịch sử tìm kiếm](images/diagrams/04-erd-tim-kiem.png)

![Hình 4.1d1. Hội thoại, tin nhắn và kết quả ảnh](images/diagrams/04-erd-hoi-thoai.png)

![Hình 4.1d2. Đề xuất và yêu cầu thực hiện](images/diagrams/04-erd-de-xuat.png)

**Chú giải chung**

- `PK` là khóa chính. `FK` là khóa ngoại. Chân quạ biểu thị nhiều, vòng tròn biểu thị tùy chọn, vạch đứng biểu thị một.
- Ký hiệu cạnh cột thay cho các đường nối lặp hoặc nối sang hình khác: `U` tới `users.user_id`, `P` tới `photos.photo_id`, `G` tới `provinces.province_code`.
- Các tham chiếu còn lại: `C` tới `conversations.conversation_id`, `M` tới `messages.message_id`, `A` tới `action_proposals.proposal_id`, `R` tới `processing_requests(owner_id, request_id)`. Dấu `?` cho biết FK có thể NULL.
- FK từ processing_requests tới action_proposals gồm `(owner_id, proposal_id)`. Đường nối đặt tại cột proposal_id, không nối proposal_version tới version hiện tại của đề xuất.
- Tham chiếu `R` tại upload_items gồm `(owner_id, request_id)`. Tham chiếu `R?` tại photos gồm `(owner_id, deletion_request_id)`. Cả hai cùng tới khóa `(owner_id, request_id)` của processing_requests ở hình 4.1d2.
- `photo_id` trong search_results, conversation_results và upload_items dùng `ON DELETE SET NULL`. Các cột `photo_id_history` và `target_id_history` giữ mã lịch sử, không phải FK.

### 4.2. Đặc tả dữ liệu

`PK` là khóa chính, `FK` là khóa ngoại. Trong các bảng, `TIMESTAMP` được ghi gọn cho kiểu thời gian có múi giờ. Toàn bộ thời gian dùng UTC+7. Ngày chụp thiếu múi giờ được hiểu là UTC+7.

#### 4.2.1. Bảng storage_plans

Lưu các gói dung lượng.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | plan_id | UUID | NOT NULL | Định danh duy nhất của gói dung lượng. |
|  | name | VARCHAR | NOT NULL, UNIQUE, tối đa 255 ký tự | Tên của gói dung lượng. |
|  | limit_bytes | BIGINT | NOT NULL, > 0 | Dung lượng tối đa của gói, tính bằng byte. |

:::

#### 4.2.2. Bảng users

Lưu hồ sơ và quyền sở hữu dữ liệu.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | user_id | UUID | NOT NULL | Định danh duy nhất của tài khoản người dùng. |
|  | email | VARCHAR | NOT NULL, UNIQUE, tối đa 254 ký tự | Địa chỉ email của người dùng. |
|  | display_name | VARCHAR | NOT NULL, không toàn khoảng trắng, tối đa 100 ký tự | Tên hiển thị của người dùng. |
|  | avatar_key | VARCHAR | Tối đa 1024 ký tự | Đường dẫn lưu ảnh đại diện. |
| FK | plan_id | UUID | NOT NULL tham chiếu storage_plans.plan_id | Định danh của gói dung lượng. |
|  | used_bytes | BIGINT | NOT NULL, mặc định 0, ≥ 0 | Tổng số byte ảnh gốc đã lưu, không tính thumbnail/avatar. Chỉ trừ khi xóa ảnh hoàn tất. |

:::

#### 4.2.3. Bảng login_credentials

Lưu mật khẩu đã băm và định danh Google của tài khoản.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK, FK | user_id | UUID | NOT NULL tham chiếu users.user_id, ON DELETE CASCADE | Tài khoản được xác thực. |
|  | password_hash | VARCHAR | Tối đa 255 ký tự | Mật khẩu được băm bằng thư viện Argon2id, gồm salt và tham số của thư viện. |
|  | google_sub | VARCHAR | UNIQUE, tối đa 255 ký tự | Định danh Google đã được Backend xác minh và liên kết. |

:::

**Ràng buộc chung**

- Tài khoản phải có `password_hash`, `google_sub` hoặc cả hai.

#### 4.2.4. Bảng email_verifications

Lưu các lượt xác minh cho đăng ký, khôi phục, thiết lập mật khẩu và liên kết Google. Dữ liệu chờ được lưu theo từng mục đích trong `payload`.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | verification_id | UUID | NOT NULL | Định danh của lượt xác minh (challenge). |
| FK | user_id | UUID | tham chiếu users.user_id, ON DELETE CASCADE | Tài khoản cần xác minh. Trống khi đăng ký, bắt buộc với các mục đích còn lại. |
|  | email | VARCHAR | NOT NULL, tối đa 254 ký tự; khớp email của user_id nếu có | Email gắn với lượt xác minh. |
|  | purpose | VARCHAR | NOT NULL<br>Giá trị: đăng ký, khôi phục, thiết lập mật khẩu, liên kết Google | Mục đích sử dụng. |
|  | request_id | UUID | NOT NULL, duy nhất theo email và purpose | Mã yêu cầu khởi tạo, giữ nguyên khi gửi lại mã. |
|  | payload | JSONB | NOT NULL, mặc định {}, phải là object theo cấu trúc bên dưới | Dữ liệu chờ cần lưu cho từng mục đích. |
|  | code_hash | VARCHAR | Tối đa 255 ký tự; bắt buộc với đăng ký, khôi phục và thiết lập mật khẩu khi is_invalidated = false | HMAC của mã, verification_id và purpose bằng bí mật ở Backend. Liên kết Google có thể để NULL. |
|  | failed_attempts | INTEGER | NOT NULL, mặc định 0, từ 0 đến 5 | Số lần nhập sai mã, không đặt lại khi gửi lại. Đủ 5 lần thì vô hiệu challenge. |
|  | last_sent_at | TIMESTAMP | Bắt buộc khi có code_hash | Lần gửi mã gần nhất. Được gửi lại từ thời điểm này cộng 60 giây. |
|  | expires_at | TIMESTAMP | NOT NULL, sau created_at | Thời điểm hết hạn xác minh. Với mã email, bằng last_sent_at cộng 5 phút. Với liên kết Google, không muộn hơn thời điểm hết hạn của Google ID token đã được kiểm tra. |
|  | is_invalidated | BOOLEAN | NOT NULL, mặc định false | Cho biết lượt xác minh đã dùng hoặc bị vô hiệu. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm tạo lượt xác minh. |

:::

**Cấu trúc payload theo mục đích**

::: {.spec-table .data-table}

| Mục đích | Cấu trúc payload | Ràng buộc dữ liệu |
|---|---|---|
| đăng ký | pending_registration: object gồm display_name: string, password_hash: string | display_name không trống, tối đa 100 ký tự. password_hash là chuỗi Argon2id, tối đa 255 ký tự. |
| khôi phục | {} | Không cần dữ liệu bổ sung. Tài khoản được xác định bằng user_id và có mật khẩu. |
| thiết lập mật khẩu | {} | Không cần dữ liệu bổ sung. Tài khoản được xác định bằng user_id, đã liên kết Google và chưa có mật khẩu. |
| liên kết Google | google_sub: string, google_email: string, google_verified_at: string, proof_expires_at: string | google_sub không trống, tối đa 255 ký tự. google_email khớp email của challenge, tối đa 254 ký tự. Hai trường thời gian dùng ISO 8601 với UTC+7, google_verified_at trước proof_expires_at. |

:::

Payload chỉ nhận các trường đúng kiểu theo mục đích. Dữ liệu Google lấy từ kết quả xác minh của Backend. Không lưu mật khẩu, mã xác thực, ID token hoặc bằng chứng xác thực lại ở dạng thô. Khi challenge hết hạn, đã dùng hoặc bị hủy, đặt `is_invalidated = true`, `payload = {}` và `code_hash = NULL`, giữ các thông tin trạng thái còn lại. Ràng buộc trường bắt buộc trong payload chỉ áp dụng khi challenge chưa bị vô hiệu.

**Ràng buộc chung**

- Chỉ mục duy nhất trên `(email, purpose) WHERE is_invalidated = false` bảo đảm mỗi email có tối đa một lượt xác minh còn hiệu lực cho từng mục đích. Lượt đã hết hạn phải được vô hiệu trước khi tạo lượt mới.
- Gửi lại mã thay `code_hash` và cập nhật `last_sent_at`, `expires_at`, giữ nguyên `request_id` và `failed_attempts`. Mã mới phải khác mã trước. Khoảng chờ gửi lại tính theo email và mục đích, kể cả khi tạo lượt mới. Lượt đã đủ số lần nhập sai không được mở lại bằng cách gửi lại mã.
- Thứ tự khóa là tài khoản nếu có, cặp email và mục đích, rồi lượt xác minh. Sau khi khóa, kiểm tra lại email, purpose, request_id và hiệu lực của lượt. Số lần nhập sai vẫn phải được lưu khi từ chối xác minh.
- Thay đổi dữ liệu tài khoản và vô hiệu lượt xác minh phải được ghi trong cùng giao dịch. Nếu lưu thất bại, mã còn hợp lệ vẫn dùng được. Với liên kết Google, việc kiểm tra thông tin đăng nhập hiện tại và ghi `google_sub` cũng phải nằm trong cùng giao dịch.
- Thêm phương thức đăng nhập phải vô hiệu các lượt xác minh còn lại của tài khoản trong cùng giao dịch. Thay đổi mật khẩu và thu hồi phiên thực hiện theo mục 4.2.5.

#### 4.2.5. Bảng sessions

Lưu thông tin và thời hạn của từng phiên đăng nhập. Refresh token của phiên được lưu riêng trong bảng `session_refresh_tokens`.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | session_id | UUID | NOT NULL | Định danh phiên, giữ nguyên khi cấp lại token. |
| FK | user_id | UUID | NOT NULL tham chiếu users.user_id, ON DELETE CASCADE | Tài khoản đăng nhập. |
|  | access_token_hash | VARCHAR | NOT NULL, UNIQUE, tối đa 255 ký tự | Access token hiện tại đã được băm. |
|  | access_expires_at | TIMESTAMP | NOT NULL, sau created_at, không sau refresh_expires_at | Thời điểm access token hết hạn, tối đa 15 phút từ lần cấp gần nhất. |
|  | refresh_expires_at | TIMESTAMP | NOT NULL, sau created_at | Thời điểm phiên hết hạn, tối đa 7 ngày từ khi tạo phiên. Cấp lại token không kéo dài mốc này. |
|  | is_revoked | BOOLEAN | NOT NULL, mặc định false | Cho biết phiên đã bị thu hồi. |
|  | revoked_at | TIMESTAMP | Bắt buộc khi is_revoked = true, để NULL khi is_revoked = false | Thời điểm thu hồi phiên. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm tạo phiên đăng nhập. |

:::

**Ràng buộc chung**

- Đổi hoặc thiết lập mật khẩu: giữ phiên hiện tại còn hiệu lực của đúng tài khoản, thu hồi các phiên khác.
- Khôi phục mật khẩu: thu hồi toàn bộ phiên của tài khoản.
- Ghi `password_hash`, vô hiệu các lượt xác minh còn lại và cập nhật `is_revoked`, `revoked_at` cho các phiên cần thu hồi trong cùng giao dịch. Kiểm tra lại phiên được giữ khi thực hiện giao dịch này.
- Cấp phiên cũng khóa cùng bản ghi users để tránh tạo phiên bằng thông tin đăng nhập vừa bị thay thế.

#### 4.2.6. Bảng session_refresh_tokens

Lưu hash của các refresh token đã cấp cho một phiên, gồm cả token đã sử dụng. Giữ các bản ghi này đến khi phiên hết hạn để phát hiện việc dùng lại token cũ.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | refresh_token_id | UUID | NOT NULL | Định danh refresh token. |
| FK | session_id | UUID | NOT NULL tham chiếu sessions.session_id, ON DELETE CASCADE | Phiên đăng nhập sử dụng token. |
|  | token_hash | VARCHAR | NOT NULL, UNIQUE, tối đa 255 ký tự | Refresh token đã được băm. |
|  | expires_at | TIMESTAMP | NOT NULL, sau created_at, không sau sessions.refresh_expires_at | Thời điểm refresh token hết hạn. |
|  | used_at | TIMESTAMP | Để NULL khi chưa dùng; khi có phải từ created_at đến expires_at | Thời điểm token đã được dùng để cấp token mới. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm cấp refresh token. |

:::

**Ràng buộc chung**

- Chỉ mục duy nhất trên `session_id WHERE used_at IS NULL` giới hạn mỗi phiên có một refresh token chưa dùng.
- Xoay token phải khóa phiên và token cũ, kiểm tra hạn dùng, `is_revoked` và `used_at`. Việc ghi `used_at`, tạo refresh token mới và thay access token phải hoàn tất trong cùng giao dịch. Chỉ trả token mới sau khi lưu thành công. Nếu giao dịch lỗi, token cũ vẫn chưa được đánh dấu đã dùng.
- Gửi lại refresh token đã có `used_at` làm phiên bị thu hồi. Trạng thái thu hồi phải được lưu dù API trả lỗi. Hai yêu cầu dùng cùng token không được cùng thành công.

#### 4.2.7. Bảng provinces

Danh mục tỉnh/thành dùng chung để lọc địa điểm.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | province_code | VARCHAR | NOT NULL, tối đa 20 ký tự | Mã tỉnh hoặc thành phố. |
|  | name | VARCHAR | NOT NULL, tối đa 255 ký tự | Tên tỉnh hoặc thành phố. |
|  | boundary | geometry(MultiPolygon, 4326) | Hình học hợp lệ, hệ tọa độ WGS 84 | Ranh giới địa lý tỉnh hoặc thành phố, lưu bằng PostGIS để lọc ảnh theo vị trí. |

:::

#### 4.2.8. Bảng photos

Lưu thông tin ảnh và dữ liệu phục vụ tìm kiếm. Ảnh đã lưu được xem trong thư viện, nhưng chỉ tham gia tìm kiếm khi metadata, OCR và embedding đều xử lý thành công, theo U006 và §3.2.10. Thiếu EXIF/GPS hoặc không có chữ vẫn có thể là xử lý thành công với giá trị rỗng; không tự suy diễn ngày chụp hay địa điểm.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | photo_id | UUID | NOT NULL | Định danh duy nhất của ảnh. |
| FK | owner_id | UUID | NOT NULL tham chiếu users.user_id | Tài khoản sở hữu dữ liệu. |
|  | lifecycle | VARCHAR | NOT NULL, mặc định đang hoạt động<br>Giá trị: đang hoạt động, đang xóa | Trạng thái lưu trữ, độc lập với metadata/OCR/embedding. |
| FK | deletion_request_id | UUID | Tham chiếu ghép cùng owner_id tới processing_requests(owner_id, request_id), ON DELETE RESTRICT; bắt buộc khi đang xóa, còn lại NULL | Yêu cầu xóa ảnh có mã ảnh này trong input.targets. |
|  | delete_progress | JSONB | Object khi đang xóa, còn lại NULL | Gồm original_deleted: boolean, thumbnail_deleted: boolean và error_code: string hoặc null. Ban đầu hai cờ false. |
|  | name | VARCHAR | NOT NULL, duy nhất theo owner_id, phân biệt chữ hoa và chữ thường, tối đa 255 ký tự | Tên hiển thị của ảnh. Ảnh tải lên trùng tên được thêm (1), (2)… trước phần mở rộng. |
|  | storage_key | VARCHAR | NOT NULL, UNIQUE, tối đa 1024 ký tự | Đường dẫn lưu tệp ảnh gốc. |
|  | thumbnail_key | VARCHAR | Tối đa 1024 ký tự | Đường dẫn lưu ảnh thu nhỏ. |
|  | format | VARCHAR | NOT NULL, png/jpg/jpeg, tối đa 10 ký tự | Định dạng của tệp ảnh. |
|  | size_bytes | BIGINT | NOT NULL, > 0 | Dung lượng tệp ảnh, tính bằng byte. |
|  | width | INTEGER | NOT NULL, > 0 | Chiều rộng ảnh, tính bằng pixel. |
|  | height | INTEGER | NOT NULL, > 0 | Chiều cao ảnh, tính bằng pixel. |
|  | uploaded_at | TIMESTAMP | NOT NULL | Thời điểm ảnh được tải lên thành công. |
|  | captured_at | TIMESTAMP |  | Ngày giờ chụp ảnh. |
|  | latitude | DOUBLE PRECISION | từ −90 đến 90 | Vĩ độ nơi chụp ảnh. Dựng điểm PostGIS từ longitude, latitude với SRID 4326 khi lọc tỉnh/thành. |
|  | longitude | DOUBLE PRECISION | từ −180 đến 180, có hoặc thiếu cùng latitude | Kinh độ nơi chụp ảnh. |
| FK | province_code | VARCHAR | tham chiếu provinces.province_code, tối đa 20 ký tự | Mã tỉnh hoặc thành phố. |
|  | is_favorite | BOOLEAN | NOT NULL, mặc định false | Cho biết ảnh có được đánh dấu yêu thích hay không. |
|  | ocr_text | TEXT | Chuỗi rỗng nếu xử lý thành công nhưng không có chữ | Văn bản gốc nhận dạng được trong ảnh. |
|  | ocr_normalized | TEXT |  | Văn bản trong ảnh đã được chuẩn hóa để tìm kiếm. |
|  | embedding | vector(1024) | Đúng 1.024 chiều; có thể thiếu khi chưa xử lý thành công | Vector pgvector để tìm theo độ tương đồng; model_name và model_version phải khớp bộ mã hóa truy vấn. |
|  | model_name | VARCHAR | Tối đa 255 ký tự | Tên mô hình tạo vector ảnh. |
|  | model_version | VARCHAR | Tối đa 255 ký tự | Phiên bản mô hình tạo vector ảnh. |
|  | metadata_status | VARCHAR | NOT NULL, mặc định chờ xử lý<br>Giá trị: chờ xử lý, đang xử lý, thành công, thất bại | Trạng thái trích xuất thông tin ảnh. |
|  | ocr_status | VARCHAR | NOT NULL, mặc định chờ xử lý<br>Giá trị: chờ xử lý, đang xử lý, thành công, thất bại | Trạng thái nhận dạng chữ trong ảnh. |
|  | embedding_status | VARCHAR | NOT NULL, mặc định chờ xử lý<br>Giá trị: chờ xử lý, đang xử lý, thành công, thất bại | Trạng thái tạo vector ảnh. |

:::

**Ràng buộc chung**

- Ghi `lifecycle = đang xóa`, `deletion_request_id` và `delete_progress` trong cùng giao dịch, theo thứ tự khóa users, processing_requests, photos. Không thay yêu cầu đã nhận xóa bằng yêu cầu khác. Ảnh đang xóa không được hiển thị hoặc cấp URL mới.
- Cùng lúc đánh dấu xóa, chuyển các job còn hoạt động sang thất bại với `error_code = PHOTO_DELETING`, `retryable = false`. Đặt `lease_token`, `lease_until` và `next_attempt_at` về NULL. Quy tắc khóa và kiểm tra kết quả Worker nằm ở mục 4.2.20.
- `delete_progress` lưu riêng việc xóa ảnh gốc và ảnh thu nhỏ. Tệp đã không còn được coi là xóa xong. Không có `thumbnail_key` thì đặt `thumbnail_deleted = true`. Khi lỗi, giữ đường dẫn tệp, `size_bytes` và tiến độ đã lưu.
- Khi cả hai tệp đã được dọn, xóa bản ghi ảnh và dữ liệu liên quan, trừ `used_bytes` theo `size_bytes`, rồi ghi kết quả mục thành công trong cùng giao dịch. Chỉ thực hiện khi bản ghi ảnh còn thuộc yêu cầu xóa này. Nếu giao dịch lỗi, giữ nguyên dữ liệu để tiếp tục. Ảnh đã bị xóa khỏi DB thì không trừ dung lượng lần nữa.

#### 4.2.9. Bảng albums

Lưu thông tin album.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | album_id | UUID | NOT NULL | Định danh duy nhất của album. |
| FK | owner_id | UUID | NOT NULL tham chiếu users.user_id | Tài khoản sở hữu dữ liệu. |
|  | name | VARCHAR | NOT NULL, duy nhất theo owner_id, phân biệt chữ hoa và chữ thường, tối đa 255 ký tự, không trống hoặc toàn khoảng trắng | Tên của album. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm tạo album, dùng để sắp xếp album theo thời gian tạo. |

:::

#### 4.2.10. Bảng album_photos

Liên kết ảnh và album. Ảnh và album phải cùng chủ sở hữu.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK, FK | album_id | UUID | NOT NULL tham chiếu albums.album_id, ON DELETE CASCADE | Định danh của album. |
| PK, FK | photo_id | UUID | NOT NULL tham chiếu photos.photo_id, ON DELETE CASCADE | Định danh của ảnh. |
|  | added_at | TIMESTAMP | NOT NULL | Thời điểm ảnh được thêm vào album, dùng để sắp xếp ảnh theo thời gian thêm. |

:::

#### 4.2.11. Bảng search_records

Lưu tối đa 10 lượt tìm trực tiếp gần nhất mỗi tài khoản. Không lưu thêm lượt tìm do trợ lý gọi.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | search_id | UUID | NOT NULL | Định danh duy nhất của lượt tìm kiếm. |
| FK | owner_id | UUID | NOT NULL tham chiếu users.user_id | Tài khoản sở hữu dữ liệu. |
|  | query_text | TEXT |  | Mô tả nội dung ảnh cần tìm. |
|  | ocr_keyword | TEXT |  | Từ khóa cần tìm trong văn bản của ảnh. |
|  | filters | JSONB | NOT NULL, mặc định {}, phải là object theo cấu trúc bên dưới | Bộ lọc thời gian và địa điểm đã dùng cho lượt tìm. |
|  | status | VARCHAR | NOT NULL<br>Giá trị: hoàn tất, một phần, rỗng, lỗi | Trạng thái của lượt tìm kiếm. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm thực hiện tìm kiếm. |

:::

`filters` thống nhất với SearchCriteria và `state.criteria` ở mục 4.2.13, gồm:

- `time_type`: chụp hoặc tải lên, mặc định tải lên.
- `date_from`, `date_to`: ngày YYYY-MM-DD hoặc null. Khi có đủ hai mốc, ngày bắt đầu không sau ngày kết thúc.
- `province_code`: mã tỉnh/thành trong danh mục hỗ trợ hoặc null.

Trường ngày và địa điểm không có trong object nhận giá trị null. Khoảng ngày tính theo UTC+7, giữ nguyên khi mở lịch sử hoặc tìm lại.

#### 4.2.12. Bảng search_results

Lưu kết quả theo thứ tự để mở lại lịch sử mà không tìm lại.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK, FK | search_id | UUID | NOT NULL tham chiếu search_records.search_id, ON DELETE CASCADE | Định danh của lượt tìm kiếm. |
| PK | position | INTEGER | NOT NULL, > 0 | Thứ tự ảnh trong kết quả tìm kiếm. |
| FK | photo_id | UUID | tham chiếu photos.photo_id, cho phép NULL, ON DELETE SET NULL, ảnh cùng chủ sở hữu với lượt tìm | Ảnh trong kết quả. Khi ảnh bị xóa, giá trị chuyển thành NULL, giữ nguyên mục kết quả và thứ tự. |
|  | photo_id_history | UUID | NOT NULL, không thay đổi; photo_id nếu có phải bằng giá trị này | Mã ảnh lúc lưu kết quả, giữ lại sau khi ảnh bị xóa. |

:::

#### 4.2.13. Bảng conversations

Lưu hội thoại và ngữ cảnh hiện tại. Nội dung trong `state` được đặc tả riêng, không dùng thay danh sách ảnh hiển thị trong `conversation_results`.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | conversation_id | UUID | NOT NULL | Định danh hội thoại. |
| FK | owner_id | UUID | NOT NULL tham chiếu users.user_id | Tài khoản sở hữu hội thoại. |
|  | title | VARCHAR | Tối đa 255 ký tự | Tiêu đề hiển thị trong lịch sử. |
|  | state | JSONB | NOT NULL, mặc định {}, phải là object theo cấu trúc bên dưới | Ngữ cảnh đang dùng để hiểu yêu cầu tiếp theo. |
|  | state_version | BIGINT | NOT NULL, mặc định 0, ≥ 0 | Tăng sau mỗi lần lưu lượt hội thoại hoặc đánh dấu xóa, tránh hai lượt ghi đè nhau. |
| FK | latest_reply_id | UUID | tham chiếu messages.message_id, ON DELETE SET NULL, thuộc cùng hội thoại và có role = assistant | Phản hồi mới nhất. |
|  | deleted_at | TIMESTAMP | Để NULL khi chưa xóa, nếu có không trước created_at và không đặt lại NULL | Thời điểm đánh dấu xóa hội thoại. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm tạo hội thoại. |
|  | updated_at | TIMESTAMP | NOT NULL, không trước created_at | Lần cập nhật gần nhất. |

:::

**Cấu trúc state**

Các khóa không có trong object mới `{}` nhận giá trị mặc định dưới đây. UUID trong JSONB được lưu dưới dạng chuỗi; thời gian dùng ISO 8601 với UTC+7.

::: {.spec-table .data-table}

| Trường | Kiểu và giá trị mặc định | Ràng buộc dữ liệu |
|---|---|---|
| current_task | string, mặc định không có | Giá trị: không có, tìm ảnh, tạo album, đổi tên, thêm ảnh, gỡ ảnh, xóa, xem thông tin. |
| criteria | object hoặc null, mặc định null | Gồm content_text và ocr_keyword: string hoặc null; time_type: chụp hoặc tải lên, mặc định tải lên; date_from và date_to: ngày YYYY-MM-DD hoặc null; province_code: string hoặc null. Ngày bắt đầu không sau ngày kết thúc, tỉnh thuộc danh mục hỗ trợ. |
| selected_photo_ids | array các UUID, mặc định [] | Ảnh người dùng chọn, không lặp. |
| selected_album_id | UUID hoặc null, mặc định null | Album đang được nhắc đến. |
| focus_photo_ids | array các UUID có thứ tự, mặc định [] | Ảnh đang được bàn tới để hiểu “ảnh thứ 3”. Giữ qua lượt hỏi lại, không thay bằng danh sách kết quả rỗng của phản hồi mới. |
| missing_info | array các string, mặc định [] | Giá trị: mô tả, tên mới, ảnh, album, thời gian, địa điểm. Không lặp. |
| pending_proposal_id | UUID hoặc null, mặc định null | Tối đa một đề xuất đang chờ, cùng tài khoản và hội thoại. |
| clarification_count | integer, mặc định 0 | Từ 0 đến 2, đếm lượt hỏi lại của tác vụ hiện tại. |

:::

**Ràng buộc chung**

- Tin nhắn, `state`, `state_version`, `latest_reply_id` và conversation_results phải được ghi cùng giao dịch. Điều kiện ghi là `deleted_at` còn NULL và `state_version` khớp bản đã đọc. Nếu khác phiên bản, phải đọc lại trạng thái trước khi cập nhật.
- Mã ảnh và album trong `state` không bị xóa theo đối tượng gốc. Các mã này lưu ngữ cảnh, không thay thế việc kiểm tra quyền khi truy cập.
- Xóa hội thoại phải khóa bản ghi, ghi `deleted_at` và tăng `state_version` cùng giao dịch với việc dọn nội dung và vô hiệu đề xuất chưa xác nhận. Dọn cả `processing_requests.result.turn` của các yêu cầu thuộc hội thoại, giữ nguyên kết quả và tiến độ nghiệp vụ. Hội thoại đã đánh dấu xóa không nhận lượt mới hoặc phản hồi muộn.
- Giữ bản ghi đánh dấu xóa khi còn tác vụ đang chạy. Khi dọn bản ghi, các liên kết từ action_proposals và processing_requests chuyển NULL. Yêu cầu đã xác nhận và tiến độ vẫn được giữ, không tạo lại hội thoại đã xóa.

#### 4.2.14. Bảng messages

Lưu nội dung tin nhắn và bản đề xuất đã hiển thị tại thời điểm gửi. Sửa đề xuất hiện tại không thay nội dung của tin nhắn cũ.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | message_id | UUID | NOT NULL | Định danh tin nhắn. |
| FK | conversation_id | UUID | NOT NULL tham chiếu conversations.conversation_id, ON DELETE CASCADE | Hội thoại chứa tin nhắn. |
|  | sequence_no | INTEGER | NOT NULL, > 0, duy nhất theo conversation_id | Thứ tự tin nhắn trong hội thoại. |
|  | request_id | UUID | NOT NULL, duy nhất theo conversation_id và role | Mã yêu cầu tạo lượt. Cùng một yêu cầu có thể có một tin người dùng và một phản hồi. |
|  | role | VARCHAR | NOT NULL<br>Giá trị: user, assistant | Người gửi tin nhắn. |
|  | kind | VARCHAR | NOT NULL<br>Giá trị: văn bản, hỏi lại, kết quả tìm, đề xuất, kết quả thực hiện, lỗi | Loại nội dung để hiển thị. |
|  | content | TEXT | NOT NULL | Nội dung tin nhắn. |
| FK | proposal_id | UUID | tham chiếu action_proposals.proposal_id, ON DELETE RESTRICT | Đề xuất gắn với tin nhắn, cùng tài khoản và hội thoại khi ghi. |
|  | proposal_version | INTEGER | > 0 khi có proposal_id | Phiên bản đã trình trong tin nhắn, không đổi theo phiên bản hiện tại. |
|  | proposal_snapshot | JSONB | Object theo cấu trúc bên dưới khi có proposal_id, còn lại NULL | Bản nội dung đề xuất đã hiển thị, không thay đổi sau khi lưu. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm gửi tin nhắn. |

:::

`proposal_id`, `proposal_version` và `proposal_snapshot` phải cùng có giá trị hoặc cùng NULL; tin nhắn có kind = đề xuất bắt buộc có đủ ba trường. Snapshot gồm proposal_id: UUID, version: integer > 0, action_type: string, parameters: object, targets: array có thứ tự và expires_at: thời gian ISO 8601. Mỗi phần tử targets gồm target_type: photo hoặc album và target_id_history: UUID. `parameters` sao chép toàn bộ payload của phiên bản đã trình, gồm tên cũ hoặc tác động xóa nếu có. Nội dung phải khớp đề xuất tại thời điểm ghi, không đọc payload hiện tại để dựng lại lịch sử.

`request_id` được đối chiếu với yêu cầu của chủ hội thoại khi ghi, không đặt FK riêng vì mã yêu cầu chỉ duy nhất trong từng tài khoản. Chỉ mục duy nhất `(conversation_id, request_id, role)` ngăn ghi lặp tin nhắn khi gửi lại hoặc thử lưu phản hồi sau lỗi.

#### 4.2.15. Bảng conversation_results

Lưu danh sách ảnh của phản hồi mới nhất. Kết quả rỗng vẫn thay danh sách cũ bằng danh sách rỗng, không xóa `focus_photo_ids` đang dùng cho lượt hỏi lại.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK, FK | conversation_id | UUID | NOT NULL tham chiếu conversations.conversation_id, ON DELETE CASCADE | Hội thoại hiển thị kết quả. |
| PK | position | INTEGER | NOT NULL, > 0 | Thứ tự ảnh trong kết quả. |
| FK | message_id | UUID | NOT NULL tham chiếu messages.message_id, ON DELETE CASCADE, là latest_reply_id của cùng hội thoại | Phản hồi trả danh sách ảnh. |
| FK | photo_id | UUID | tham chiếu photos.photo_id, cho phép NULL, ON DELETE SET NULL, cùng chủ sở hữu với hội thoại | Ảnh còn có thể truy cập sau khi kiểm tra quyền. |
|  | photo_id_history | UUID | NOT NULL, không thay đổi; photo_id nếu có phải bằng giá trị này | Mã ảnh lúc lưu kết quả, giữ lại khi photo_id chuyển thành NULL. |

:::

#### 4.2.16. Bảng action_proposals

Lưu phiên bản hiện tại của đề xuất. Bản đã hiển thị nằm trong tin nhắn; bản đã xác nhận được giữ trong đầu vào của yêu cầu xử lý.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | proposal_id | UUID | NOT NULL | Định danh đề xuất, giữ nguyên khi sửa nội dung. |
| FK | owner_id | UUID | NOT NULL tham chiếu users.user_id | Chủ sở hữu, giữ độc lập với hội thoại. |
| FK | conversation_id | UUID | tham chiếu conversations.conversation_id, ON DELETE SET NULL, cùng owner_id | Hội thoại khởi tạo đề xuất; có thể được dọn sau này. |
|  | version | INTEGER | NOT NULL, mặc định 1, > 0 | Tăng khi sửa đề xuất đang chờ. |
|  | action_type | VARCHAR | NOT NULL<br>Giá trị: tạo album từ kết quả, tạo album rỗng, đổi tên ảnh, đổi tên album, thêm ảnh vào album, gỡ ảnh khỏi album, xóa ảnh, xóa album | Loại thay đổi được đề xuất. |
|  | payload | JSONB | NOT NULL, mặc định {}, phải là object theo cấu trúc bên dưới | Các tham số của đề xuất. Đối tượng được chọn nằm trong proposal_items. |
|  | status | VARCHAR | NOT NULL<br>Giá trị: chờ xác nhận, hủy, hết hiệu lực, đang thực hiện, thành công, một phần, lỗi | Trạng thái hiện tại của đề xuất. |
|  | expires_at | TIMESTAMP | NOT NULL, sau created_at | Hết hạn chờ sau 30 phút từ lần tạo/sửa gần nhất, không ngắt thao tác đã bắt đầu. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm tạo đề xuất. |
|  | updated_at | TIMESTAMP | NOT NULL, không trước created_at | Lần cập nhật gần nhất. |

:::

**Cấu trúc payload**

::: {.spec-table .data-table}

| Loại đề xuất | Trường dữ liệu | Ràng buộc |
|---|---|---|
| tạo album từ kết quả | album_name: string, based_on_partial_search: boolean | Tên sau trim không trống, tối đa 255 ký tự. Cờ mặc định false. Có từ 1 đến 100 ảnh không lặp trong proposal_items của phiên bản hiện tại. |
| tạo album rỗng | album_name: string | Tên hợp lệ, không có mục ảnh đi kèm. |
| đổi tên ảnh hoặc album | old_name: string, new_name: string | old_name là tên đã trình, tối đa 255 ký tự. new_name sau trim không trống, tối đa 255 ký tự. Có đúng một đối tượng tương ứng. |
| thêm/gỡ ảnh khỏi album | album_id: UUID | Album thuộc owner_id; các mục là ảnh được chọn, không lặp. |
| xóa ảnh hoặc album | impact_snapshot: object gồm targets: array và effect: string | targets giữ tên và ảnh xem trước của từng đối tượng đã trình, khớp mã và thứ tự trong proposal_items.<br>Giá trị effect: xóa ảnh gốc và các liên kết, xóa album và giữ ảnh gốc. |

:::

Mỗi mục trong `impact_snapshot.targets` gồm `target_type`: photo hoặc album, `target_id_history`: UUID, `name`: string tối đa 255 ký tự và `preview_photo_id_history`: UUID hoặc null. Mã ảnh xem trước là mã lịch sử, không lưu URL có thời hạn. Với ảnh, mã xem trước nếu có là chính ảnh đó. Với album, ảnh xem trước nếu có phải thuộc album tại thời điểm trình. Tác động xóa phải khớp loại đối tượng. Xóa album vẫn gỡ các liên kết trong album nhưng giữ tệp ảnh gốc.

**Ràng buộc chung**

- Khóa duy nhất `(owner_id, proposal_id)` dùng cho FK ghép từ processing_requests. Đề xuất phải cùng chủ sở hữu với hội thoại và không được xóa khi còn tin nhắn hoặc yêu cầu xử lý tham chiếu.
- Trước khi thực hiện đổi tên hoặc xóa, đối chiếu đối tượng hiện tại với tên cũ, phạm vi và tác động đã trình. Nếu thay đổi ảnh hưởng nội dung đã duyệt, trình lại đề xuất để xác nhận; đối tượng đã xóa không được thay bằng đối tượng khác.
- Chỉ sửa hoặc hủy đề xuất đang chờ xác nhận, chưa có yêu cầu thực hiện. Khi sửa, khóa đề xuất và kiểm tra phiên bản đã đọc. Ghi `payload`, các mục mới, `version` tăng một và `expires_at` cùng giao dịch. Giữ nguyên các mục và snapshot của phiên bản cũ.
- Chỉ mục duy nhất trên `conversation_id WHERE status = 'chờ xác nhận' AND conversation_id IS NOT NULL` giới hạn một đề xuất chờ cho mỗi hội thoại. Đề xuất cũ hết hiệu lực cùng giao dịch tạo đề xuất thay thế, đổi tác vụ hoặc xóa hội thoại, dưới khóa hội thoại. Trạng thái sau xác nhận phải khớp yêu cầu xử lý chính thức.

#### 4.2.17. Bảng proposal_items

Lưu phạm vi đối tượng theo từng phiên bản đề xuất. Tiến độ thực hiện từng mục nằm trong `processing_requests.result`, không lưu thêm một bản kết quả tại đây.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK, FK | proposal_id | UUID | NOT NULL tham chiếu action_proposals.proposal_id, ON DELETE CASCADE | Đề xuất chứa mục. |
| PK | proposal_version | INTEGER | NOT NULL, > 0 | Phiên bản chứa danh sách, giữ nguyên khi đề xuất chuyển phiên bản. |
| PK | position | INTEGER | NOT NULL, > 0 | Thứ tự đối tượng trong phiên bản. |
|  | target_type | VARCHAR | NOT NULL<br>Giá trị: photo, album | Loại đối tượng. |
|  | target_id_history | UUID | NOT NULL | Mã ảnh hoặc album đã được chọn, giữ nguyên nếu đối tượng bị xóa. |

:::

Mỗi bộ `(proposal_id, proposal_version, target_type, target_id_history)` chỉ xuất hiện một lần. Các mục phải thuộc cùng chủ đề xuất khi được thêm; việc sử dụng lại vẫn kiểm tra quyền hiện tại. Không đặt FK vào version hiện tại của action_proposals vì cần giữ danh sách của các phiên bản trước.

#### 4.2.18. Bảng processing_requests

Lưu yêu cầu thực hiện chính thức, đầu vào đã xác nhận và tiến độ từng mục. Một phiên bản đề xuất chỉ có một yêu cầu chính thức dù nhận các request_id khác nhau.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK, FK | owner_id | UUID | NOT NULL tham chiếu users.user_id | Tài khoản gửi yêu cầu. |
| PK | request_id | UUID | NOT NULL | Mã của yêu cầu thực hiện chính thức. |
| FK | conversation_id | UUID | tham chiếu conversations.conversation_id, ON DELETE SET NULL, cùng owner_id | Hội thoại liên quan, để NULL sau khi dọn hội thoại. |
| FK | proposal_id | UUID | Tham chiếu ghép cùng owner_id tới action_proposals(owner_id, proposal_id), ON DELETE RESTRICT | Đề xuất đã xác nhận; NULL với yêu cầu không qua đề xuất. |
|  | proposal_version | INTEGER | > 0 khi có proposal_id; hai trường cùng có giá trị hoặc cùng NULL | Phiên bản đã xác nhận, không thay đổi khi tra cứu hoặc tiếp tục. |
|  | request_type | VARCHAR | NOT NULL, tối đa 50 ký tự | Loại thao tác, khớp action_type trong input. |
|  | input | JSONB | NOT NULL, phải là object theo cấu trúc bên dưới | Bản đầu vào đã kiểm tra, không sửa khi thử lại. |
|  | input_hash | VARCHAR | NOT NULL, 64 ký tự | SHA-256 do Backend tính từ đầu vào đã chuẩn hóa, dùng phát hiện cùng mã nhưng khác nội dung. |
|  | result_type | VARCHAR | Có cùng result_ref hoặc cùng NULL<br>Giá trị: search, album, message | Loại kết quả tham chiếu. |
|  | result_ref | UUID | Để NULL khi chưa có kết quả, không đặt FK và không được xóa/đặt NULL sau khi đã ghi | Mã search_id, album_id hoặc message_id đã tạo; giữ lại dù đối tượng bị xóa. |
|  | result | JSONB | NOT NULL, mặc định object có items = [], error_code = null và turn = null | Kết quả, tiến độ và dữ liệu lượt hội thoại theo cấu trúc bên dưới. Mục tải ảnh đối chiếu upload_items bằng owner_id và item_id. |
|  | status | VARCHAR | NOT NULL<br>Giá trị: đang xử lý, thành công, thất bại, một phần | Trạng thái của lần thực hiện. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm nhận yêu cầu. |
|  | updated_at | TIMESTAMP | NOT NULL, không trước created_at | Lần cập nhật tiến độ gần nhất. |

:::

**Cấu trúc input và result**

::: {.spec-table .data-table}

| Trường | Kiểu dữ liệu | Ràng buộc dữ liệu |
|---|---|---|
| input.action_type | string | Khớp request_type. |
| input.targets | array các object có target_type: photo, album hoặc upload, target_id_history: UUID | Có thứ tự, không lặp. Qua đề xuất thì khớp các mục của phiên bản đã xác nhận; thao tác trực tiếp giữ đúng danh sách đã gửi. Với tải ảnh, target_type = upload và mã là item_id. Yêu cầu không có đối tượng dùng []. |
| input.parameters | object | Các tham số của thao tác; với đề xuất, sao chép toàn bộ payload ở đúng phiên bản đã xác nhận, gồm tên cũ hoặc tác động xóa nếu có. Tạo album phải có album_name. Tải ảnh có files: array các object gồm item_id: UUID, name: string tối đa 255 ký tự và size_bytes: integer > 0, khớp input.targets và upload_items.expected_bytes. |
| input.proposal | object gồm id: UUID, version: integer > 0 hoặc null | Khớp proposal_id/proposal_version. NULL khi không có đề xuất. |
| result.items | array các object gồm position: integer > 0, target_type: string, target_id_history: UUID, status: string, error_code: string hoặc null, can_retry: boolean | Có đúng một mục cho mỗi input.targets, giữ nguyên mã và thứ tự. status nhận: chờ xử lý, thành công, lỗi, không khả dụng. target_type khớp input.targets, gồm upload khi tải ảnh. Mục thành công/không khả dụng có can_retry = false; chờ xử lý/lỗi được đánh dấu khả năng thử lại theo dữ liệu hiện tại. |
| result.error_code | string hoặc null | Lỗi ở bước chung, như tạo album chưa thành công. Không chứa token, mật khẩu hoặc nội dung ngoài phạm vi đã duyệt. |
| result.turn | object hoặc null, mặc định null | Lượt hội thoại đã xử lý, giữ lại để thử lưu nếu ghi tin nhắn thất bại. NULL với yêu cầu không tạo lượt hội thoại hoặc sau khi nội dung được dọn. |
| result.turn.conversation_id, result.turn.expected_state_version | UUID và integer ≥ 0 | Hội thoại và phiên bản trạng thái đã dùng để xử lý lượt, khớp conversation_id của yêu cầu khi lưu. |
| result.turn.user_message | object gồm message_id: UUID, content: string và created_at: thời gian ISO 8601 với UTC+7 | Tin người dùng của lượt; mã và nội dung giữ nguyên khi thử lưu lại. |
| result.turn.assistant_message | object gồm message_id: UUID, kind: string, content: string, proposal_snapshot: object hoặc null và created_at: thời gian ISO 8601 với UTC+7 | Phản hồi đã tạo. kind và proposal_snapshot theo mục 4.2.14; proposal_id và proposal_version lấy từ snapshot nếu có. Không dựng lại phản hồi từ đề xuất hiện tại. |
| result.turn.state, result.turn.photo_ids | object và array UUID có thứ tự, không lặp | Trạng thái sau lượt theo mục 4.2.13 và mã ảnh lịch sử của danh sách phản hồi. Danh sách này có thể rỗng, độc lập với focus_photo_ids. Không lưu URL. |

:::

**Ràng buộc chung**

- Khóa duy nhất `(owner_id, proposal_id, proposal_version) WHERE proposal_id IS NOT NULL` bảo đảm mỗi phiên bản đề xuất đã xác nhận có một yêu cầu thực hiện. Tạo yêu cầu dưới khóa đề xuất, với `input` khớp nội dung và danh sách mục của phiên bản đó.
- Cùng `request_id` phải có cùng `input_hash` và `input`. Khác mã nhưng cùng đề xuất và phiên bản thì đối chiếu đầu vào và trả mã yêu cầu gốc cùng kết quả đã lưu. Bản ghi đã có vẫn tra cứu được khi đề xuất hết hạn hoặc không còn chờ xác nhận.
- Album mới và `result_type = album`, `result_ref` phải được ghi cùng giao dịch. Mỗi liên kết album_photos được ghi cùng kết quả mục tương ứng, dưới khóa yêu cầu và sau khi kiểm tra mục chưa thành công. Lỗi ở mục khác không làm mất phần đã lưu.
- `result.items` là nơi lưu tiến độ từng mục, không lưu thêm các danh sách kết quả trùng nhau. Chỉ ghi thất bại toàn bộ khi chưa có `result_ref` và chưa ghi dữ liệu nghiệp vụ. Đã có album hoặc mục thành công nhưng còn phần chưa xong thì ghi một phần. Chỉ ghi thành công khi bước chung và mọi mục đều hoàn tất.
- Chỉ tiếp tục yêu cầu đang thất bại hoặc một phần. Khóa yêu cầu gốc, giữ `input`, `result_ref` và các mục đã thành công. Nhận xử lý phần còn lại có `can_retry = true` và chuyển yêu cầu sang đang xử lý trong cùng giao dịch. Tra cứu không tự chạy lại. Album đã xóa hoặc phạm vi, quyền truy cập đã đổi phải được xác nhận lại, không tự tạo album thay thế.
- Kết quả nghiệp vụ, tiến độ và trạng thái action_proposals phải được ghi cùng giao dịch. Dữ liệu này không phụ thuộc việc lưu phản hồi hội thoại. Điều kiện ghi hoặc dọn hội thoại áp dụng theo mục 4.2.13.
- Ghi `result.turn` bền vững trước khi lưu lượt hội thoại, dưới khóa hội thoại và khi `deleted_at` còn NULL, `state_version` khớp `expected_state_version`. Đề xuất mới nếu có phải được ghi cùng bản phản hồi này. Nếu lưu tin nhắn thất bại, giữ bản đã ghi để chỉ thử lưu lại, không gọi lại mô hình hoặc thực hiện lại nghiệp vụ.
- Khi thử lưu lượt, dùng lại mã tin nhắn và ghi cặp tin nhắn, trạng thái, kết quả ảnh cùng giao dịch theo mục 4.2.13. Lượt đã lưu theo cùng `request_id` chỉ trả kết quả cũ, không ghi lại. Nếu chưa lưu, hội thoại phải còn tồn tại, chưa đánh dấu xóa và đúng phiên bản đã dùng để xử lý lượt. Ảnh đã xóa giữ mã lịch sử và có `photo_id = NULL` trong conversation_results. Chỉ ghi `result_ref` trỏ tin nhắn khi tin nhắn được lưu thành công. Nếu đã có mã album hoặc lượt tìm thì giữ nguyên mã đó.

#### 4.2.19. Bảng upload_items

Lưu từng tệp trong yêu cầu tải lên, số byte đang giữ chỗ và tiến độ dọn tệp khi lỗi. Tổng dung lượng giữ chỗ của tài khoản được tính từ `reserved_bytes` trong bảng này, không lưu thêm một bộ đếm tại users.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK, FK | owner_id | UUID | NOT NULL tham chiếu users.user_id | Tài khoản tải ảnh. |
| PK | item_id | UUID | NOT NULL | Mã mục tải ổn định, không đổi khi gửi lại. |
| FK | request_id | UUID | NOT NULL; tham chiếu ghép cùng owner_id tới processing_requests(owner_id, request_id), ON DELETE RESTRICT | Yêu cầu loại tải ảnh chứa mục, với item_id nằm trong input.targets. |
|  | expected_bytes | BIGINT | NOT NULL, > 0 | Số byte ảnh gốc cần giữ chỗ, khớp đầu vào của mục tải. |
|  | stored_bytes | BIGINT | Để NULL khi chưa lưu tệp, khi có phải > 0 | Kích thước tệp gốc thực tế do Backend kiểm tra. |
|  | reserved_bytes | BIGINT | NOT NULL, mặc định 0, ≥ 0 | Byte đang giữ cho mục; bằng 0 khi đã chuyển sang dung lượng dùng hoặc đã hoàn trả. |
|  | photo_id_history | UUID | NOT NULL, UNIQUE, không thay đổi | Mã ảnh được cấp trước khi tải, chưa đặt FK vì bản ghi photos có thể chưa được tạo. |
| FK | photo_id | UUID | UNIQUE, tham chiếu photos.photo_id, ON DELETE SET NULL; nếu có phải bằng photo_id_history và cùng owner_id | Ảnh đã được lưu thành công, để NULL trước khi lưu hoặc sau khi ảnh bị xóa. |
|  | stored_name | VARCHAR | NOT NULL, tối đa 255 ký tự | Tên sau xử lý trùng tên, khớp photos.name khi ghi ảnh. |
|  | storage_key | VARCHAR | NOT NULL, UNIQUE, tối đa 1024 ký tự | Khóa tệp gốc được cấp trước khi ghi Storage, giữ nguyên khi thử lại. |
|  | thumbnail_key | VARCHAR | UNIQUE, tối đa 1024 ký tự | Khóa ảnh thu nhỏ nếu có, dùng để dọn đúng tệp khi lỗi. |
|  | status | VARCHAR | NOT NULL<br>Giá trị: giữ chỗ, đang tải, đã lưu, chờ dọn, thất bại | Trạng thái lưu tệp, độc lập với các bước phân tích ảnh. |
|  | cleanup | JSONB | NOT NULL, mặc định object có original_deleted = false, thumbnail_deleted = false | Hai boolean cho biết các tệp cần dọn đã được xóa hoặc xác nhận không tồn tại. |
|  | last_error | TEXT |  | Lỗi lưu/dọn tệp gần nhất, không chứa thông tin xác thực. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm tạo mục tải. |
|  | updated_at | TIMESTAMP | NOT NULL, không trước created_at | Lần cập nhật trạng thái gần nhất. |

:::

**Ràng buộc chung**

- Cấp, chuyển và hoàn trả giữ chỗ đều khóa bản ghi users của tài khoản. Kiểm tra hạn mức và ghi giữ chỗ trong cùng giao dịch. Chỉ cấp mới khi `used_bytes + SUM(reserved_bytes) + expected_bytes ≤ storage_plans.limit_bytes`, với tổng giữ chỗ tính trong cùng tài khoản.
- Khi giữ chỗ hoặc đang tải, `reserved_bytes = expected_bytes`. Khi đã lưu hoặc thất bại, `reserved_bytes = 0`. Mục chờ dọn vẫn giữ số byte chưa hoàn trả.
- Cùng `(owner_id, item_id)` phải khớp `request_id` và thông tin tệp ban đầu. Mục đã lưu giữ `photo_id_history` và kết quả cũ, không tải lại hoặc cộng dung lượng lần nữa.
- Chỉ ghi ảnh thành công khi `stored_bytes = expected_bytes` và không vượt `reserved_bytes`. Ghi photos, tăng `used_bytes`, đặt `reserved_bytes = 0`, chuyển mục sang đã lưu, ghi kết quả mục và tạo image_jobs trong cùng giao dịch.
- Lỗi trước khi lưu ảnh thành công chuyển mục sang chờ dọn. Giữ đường dẫn tệp và số byte giữ chỗ đến khi luồng tải đã dừng, các tệp đã được dọn và hai cờ `cleanup` đều true. Tệp không còn được coi là đã dọn, không có ảnh thu nhỏ thì `thumbnail_deleted = true`. Sau đó ghi `reserved_bytes = 0` và trạng thái thất bại cùng giao dịch. Thử lại phải giữ chỗ lại sau khi dọn xong.

#### 4.2.20. Bảng image_jobs

Lưu một công việc phân tích metadata, OCR hoặc embedding. Lease là thời hạn Worker được quyền xử lý; lease_token xác định lần nhận việc để từ chối kết quả từ lần nhận cũ.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | job_id | UUID | NOT NULL | Định danh công việc xử lý ảnh. |
| FK | photo_id | UUID | NOT NULL tham chiếu photos.photo_id, ON DELETE CASCADE | Ảnh được phân tích. |
|  | job_type | VARCHAR | NOT NULL<br>Giá trị: metadata, ocr, embedding | Bước xử lý. |
|  | status | VARCHAR | NOT NULL, mặc định chờ xử lý<br>Giá trị: chờ xử lý, đang xử lý, thành công, thất bại | Trạng thái của công việc. |
|  | attempt_count | INTEGER | NOT NULL, mặc định 0, từ 0 đến 3 | Số lần nhận việc trong đợt tự động hiện tại, gồm lần đầu và các lần thử lại. |
|  | lease_token | UUID | Bắt buộc khi đang xử lý, các trạng thái còn lại để NULL | Mã mới được cấp mỗi lần nhận việc. |
|  | lease_until | TIMESTAMP | Bắt buộc khi đang xử lý, bằng heartbeat_at cộng 120 giây; các trạng thái còn lại để NULL | Thời điểm hết quyền giữ việc. |
|  | heartbeat_at | TIMESTAMP | Bắt buộc khi đang xử lý | Lần Worker xác nhận còn hoạt động gần nhất, cập nhật mỗi 30 giây. |
|  | next_attempt_at | TIMESTAMP | Bắt buộc khi chờ xử lý, các trạng thái còn lại để NULL | Thời điểm sớm nhất được nhận việc, gồm cả thời gian chờ thử lại. |
|  | retryable | BOOLEAN | NOT NULL, mặc định false | Lỗi gần nhất có thể được thử lại sau khi kiểm tra điều kiện. |
|  | error_code | VARCHAR | Tối đa 64 ký tự | Mã lỗi dùng để xác định có thử lại tự động hay không. |
|  | last_error | TEXT |  | Mô tả lỗi gần nhất. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm tạo job. |
|  | updated_at | TIMESTAMP | NOT NULL, không trước created_at | Lần thay đổi trạng thái gần nhất. |

:::

**Ràng buộc chung**

- Chỉ mục duy nhất `(photo_id, job_type) WHERE status IN ('chờ xử lý', 'đang xử lý')` giới hạn một job còn hoạt động cho mỗi ảnh và bước xử lý.
- Các thao tác nhận việc, gia hạn, ghi kết quả và xóa ảnh khóa photos trước image_jobs. Thời gian kiểm tra hoặc gia hạn lease lấy từ DB sau khi khóa. Mỗi lần nhận việc tăng `attempt_count`, cấp `lease_token` mới, ghi `heartbeat_at`, `lease_until` và đặt `next_attempt_at = NULL` cùng giao dịch. Chỉ nhận khi ảnh đang hoạt động, job đang chờ, đã tới `next_attempt_at` và chưa đủ số lần thử.
- Gia hạn, ghi kết quả hoặc ghi lỗi phải kiểm tra trong cùng giao dịch rằng token khớp, job đang xử lý, lease chưa hết hạn và ảnh đang hoạt động. Không thỏa điều kiện thì không ghi gì, kể cả khi chưa có Worker khác nhận lại. Kết quả hoặc lỗi được ghi cùng dữ liệu ảnh và trạng thái bước, trạng thái job tương ứng.
- Job mới có `next_attempt_at = created_at`. Lỗi tạm thời có `retryable = true` thì chuyển về chờ và ghi `next_attempt_at` theo lịch tại mục 3.1.4, giữ nguyên `attempt_count`. Nếu `retryable = false` hoặc đã đủ số lần thử, chuyển thất bại và đặt `next_attempt_at = NULL`. Kết thúc lần xử lý phải xóa `lease_token` và `lease_until`.
- Khôi phục lease hết hạn phải khóa và kiểm tra lại job đang xử lý, hạn lease và ảnh còn hoạt động. Không thay đổi job đã hoàn tất hoặc đã được gia hạn hoặc nhận lại. Ghi `error_code = WORKER_LEASE_EXPIRED`, `retryable = true` và xóa token, hạn lease cũ. Áp dụng quy tắc thử lại ở trên, không đặt lại số lần thử.
- Khi người dùng yêu cầu thử lại sau khi đã kiểm tra và xử lý nguyên nhân, dùng lại job thất bại hiện có trên ảnh đang hoạt động. Giữ `job_id`, đặt `attempt_count = 0`, `next_attempt_at = giờ DB`, `lease_token = NULL` và `lease_until = NULL`. Chuyển job và bước tương ứng trong photos về chờ xử lý trong cùng giao dịch. Giữ nguyên kết quả các bước đã thành công và dung lượng ảnh.

#### 4.2.21. Dữ liệu lưu ngoài cơ sở dữ liệu

Tệp ảnh gốc, ảnh thu nhỏ và ảnh đại diện được lưu trong Storage riêng tư. Các cột `photos.storage_key`, `photos.thumbnail_key` và `users.avatar_key` lưu vị trí tệp. URL truy cập có thời hạn không được lưu cố định.

PostgreSQL dùng extension PostGIS cho geometry(MultiPolygon, 4326) và pgvector cho vector(1024); không lưu hai trường này dưới dạng TEXT/JSON. Định danh dùng UUID thống nhất giữa khóa chính và khóa ngoại. Tham chiếu: [pgvector](https://github.com/pgvector/pgvector) và [PostGIS](https://postgis.net/docs/using_postgis_dbmanagement.html).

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
