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

Các hình 4.1a1–4.1d là các phần của cùng sơ đồ dữ liệu, thể hiện đầy đủ bảng, cột, kiểu dữ liệu, khóa chính và khóa ngoại theo mục 4.2.

![Hình 4.1a1. Hồ sơ và thông tin đăng nhập](images/diagrams/04-erd-tai-khoan.png)

![Hình 4.1a2. Challenge xác thực](images/diagrams/04-erd-xac-minh.png)

![Hình 4.1a3. Phiên và xoay refresh token](images/diagrams/04-erd-phien.png)

![Hình 4.1b. Dữ liệu thư viện ảnh](images/diagrams/04-erd-thu-vien.png)

![Hình 4.1c. Dữ liệu lịch sử tìm kiếm](images/diagrams/04-erd-tim-kiem.png)

![Hình 4.1d. Dữ liệu hội thoại và thao tác đề xuất](images/diagrams/04-erd-hoi-thoai.png)

**Chú giải chung**

- `PK` là khóa chính. `FK` là khóa ngoại. Chân quạ biểu thị nhiều, vòng tròn biểu thị tùy chọn, vạch đứng biểu thị một.
- Ký hiệu cạnh cột là tham chiếu dùng chung: `U` tới `users.user_id` (0..1 ở email_verifications, 1 ở các bảng khác), `M` tới `messages.message_id` (0..1), `P` tới `photos.photo_id` (0..1).
- Ở hai bảng kết quả, `photo_id` dùng `ON DELETE SET NULL`: xóa ảnh vẫn giữ mục kết quả và thứ tự.
- `email_verifications` dùng chung cho các mục đích xác minh, đăng ký chưa tạo tài khoản nên user_id có thể trống. Thời gian dùng UTC+7.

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
|  | used_bytes | BIGINT | NOT NULL, mặc định 0, ≥ 0 | Tổng dung lượng ảnh đã lưu, tính bằng byte. |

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

Ràng buộc chung: `password_hash` và `google_sub` không được đồng thời NULL.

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

- Mỗi cặp email và purpose có tối đa một challenge chưa vô hiệu, bảo vệ bằng chỉ mục duy nhất có điều kiện `WHERE is_invalidated = false`. Vô hiệu challenge hết hạn trước khi tạo bản mới.
- Mã email gồm sáu chữ số ngẫu nhiên an toàn. Gửi lại sau ít nhất 60 giây tính từ lần gửi gần nhất của cùng email và purpose, kể cả khi tạo challenge mới. Mã mới phải khác mã trước; thay code_hash, cập nhật last_sent_at và expires_at, giữ request_id và failed_attempts. Challenge đủ 5 lần sai không được gửi lại để mở khóa.
- Các thao tác tạo, gửi lại và xác minh được thực hiện tuần tự theo tài khoản đích nếu có, sau đó theo cặp email và purpose và bản ghi challenge. Khi xác minh, kiểm tra lại email, purpose, request_id, hạn dùng và is_invalidated sau khi lấy khóa. Số lần nhập sai phải được ghi nhận kể cả khi xác minh thất bại.
- Khi mã hoặc bằng chứng hợp lệ, ghi thay đổi nghiệp vụ và vô hiệu challenge trong cùng giao dịch. Lỗi ghi nghiệp vụ không được làm mất quyền dùng mã còn hợp lệ. Với liên kết Google, xác thực lại bằng thông tin đăng nhập hiện tại trong giao dịch này, không dùng kết quả xác minh cũ từ giao dịch trước. Đổi mật khẩu hoặc thêm phương thức đăng nhập phải vô hiệu các challenge còn lại của tài khoản trong cùng giao dịch. Thu hồi phiên khi thay đổi mật khẩu được đặc tả ở mục 4.2.5.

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

Ràng buộc chung:

- Phiên đã bị thu hồi hoặc quá refresh_expires_at không được dùng để truy cập hay cấp lại token. Access token còn phải khớp access_token_hash và chưa quá access_expires_at.
- Khi đổi, khôi phục hoặc thiết lập mật khẩu, cập nhật password_hash, vô hiệu các challenge còn lại và thu hồi các phiên cũ trong cùng giao dịch. Việc cấp phiên cũng khóa cùng bản ghi tài khoản để không tạo phiên bằng thông tin đăng nhập vừa bị thay thế. Nếu cần duy trì đăng nhập, cấp phiên mới sau khi thay đổi thành công.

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

Ràng buộc chung:

- Mỗi phiên có tối đa một refresh token chưa dùng, bảo vệ bằng chỉ mục duy nhất trên `session_id WHERE used_at IS NULL`. Chỉ lưu hash của access token và refresh token, không lưu token gốc.
- Khi cấp lại token, khóa phiên và refresh token, kiểm tra hạn dùng, is_revoked và used_at. Trong cùng giao dịch, ghi used_at cho token cũ, tạo refresh token mới và cập nhật access_token_hash/access_expires_at. Token mới không vượt refresh_expires_at của phiên. Chỉ trả token sau khi giao dịch thành công; access token cũ hết hiệu lực. Nếu giao dịch lỗi, token cũ vẫn chưa bị đánh dấu đã dùng.
- Nếu token đã có used_at bị gửi lại, ghi nhận thu hồi phiên rồi từ chối yêu cầu. Không hủy việc thu hồi khi trả lỗi. Hai yêu cầu dùng cùng refresh token không được cùng thành công.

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
|  | filters | TEXT | NOT NULL, mặc định {}, nội dung JSON hợp lệ | Các điều kiện lọc theo thời gian và địa điểm. (Tạm dùng JSON, cần chốt các trường.) |
|  | status | VARCHAR | NOT NULL<br>Giá trị: hoàn tất, một phần, rỗng, lỗi | Trạng thái của lượt tìm kiếm. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm thực hiện tìm kiếm. |

:::

#### 4.2.12. Bảng search_results

Lưu kết quả theo thứ tự để mở lại lịch sử mà không tìm lại.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK, FK | search_id | UUID | NOT NULL tham chiếu search_records.search_id | Định danh của lượt tìm kiếm. |
| PK | position | INTEGER | NOT NULL, > 0 | Thứ tự ảnh trong kết quả tìm kiếm. |
| FK | photo_id | UUID | tham chiếu photos.photo_id, cho phép NULL, ON DELETE SET NULL, ảnh cùng chủ sở hữu với lượt tìm | Ảnh trong kết quả. Khi ảnh bị xóa, giá trị chuyển thành NULL, giữ nguyên mục kết quả và thứ tự. |

:::

#### 4.2.13. Bảng conversations

Lưu cuộc hội thoại và ngữ cảnh. Theo §3.2.11, xóa hội thoại phải chặn phản hồi đến muộn, đồng thời giữ trạng thái thao tác đã xác nhận độc lập để tra cứu và tránh thực hiện lại; các cột và quan hệ cần đáp ứng quy tắc này.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | conversation_id | UUID | NOT NULL | Định danh duy nhất của cuộc hội thoại. |
| FK | owner_id | UUID | NOT NULL tham chiếu users.user_id | Tài khoản sở hữu dữ liệu. |
|  | state | TEXT | NOT NULL, mặc định {}, nội dung JSON hợp lệ | Thông tin trợ lý cần nhớ để tiếp tục hội thoại. (Cần chốt cấu trúc JSON.) |
| FK | latest_reply_id | UUID | tham chiếu messages.message_id, thuộc cùng hội thoại | Mã tin nhắn phản hồi mới nhất của trợ lý. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm tạo cuộc hội thoại. |
|  | updated_at | TIMESTAMP | NOT NULL | Thời điểm cập nhật cuộc hội thoại gần nhất. |

:::

#### 4.2.14. Bảng messages

Lưu tin nhắn trong từng hội thoại.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | message_id | UUID | NOT NULL | Định danh duy nhất của tin nhắn. |
| FK | conversation_id | UUID | NOT NULL tham chiếu conversations.conversation_id | Định danh của cuộc hội thoại. |
|  | sequence_no | INTEGER | NOT NULL, > 0, duy nhất theo conversation_id | Thứ tự tin nhắn trong cuộc hội thoại. |
|  | role | VARCHAR | NOT NULL<br>Giá trị: user, assistant | Vai trò của bên gửi tin nhắn. |
|  | content | TEXT | NOT NULL | Nội dung của tin nhắn. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm gửi tin nhắn. |

:::

#### 4.2.15. Bảng conversation_results

Chỉ giữ danh sách ảnh của phản hồi mới nhất. Phản hồi mới không có ảnh thì danh sách này trống.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK, FK | conversation_id | UUID | NOT NULL tham chiếu conversations.conversation_id | Định danh của cuộc hội thoại. |
| PK | position | INTEGER | NOT NULL, > 0 | Thứ tự ảnh trong phản hồi của trợ lý. |
| FK | message_id | UUID | NOT NULL tham chiếu messages.message_id, là phản hồi mới nhất của cùng hội thoại | Định danh của tin nhắn. |
| FK | photo_id | UUID | tham chiếu photos.photo_id, cho phép NULL, ON DELETE SET NULL, ảnh cùng chủ sở hữu với hội thoại | Ảnh trong kết quả. Khi ảnh bị xóa, giá trị chuyển thành NULL, giữ nguyên mục kết quả và thứ tự. |

:::

#### 4.2.16. Bảng action_proposals

Lưu thao tác dự kiến và phiên bản được người dùng xác nhận.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | proposal_id | UUID | NOT NULL | Định danh duy nhất của thao tác đề xuất. |
| FK | conversation_id | UUID | NOT NULL tham chiếu conversations.conversation_id | Định danh của cuộc hội thoại. |
|  | version | INTEGER | NOT NULL, mặc định 1, > 0 | Số phiên bản của đề xuất. |
|  | action_type | VARCHAR | NOT NULL, tối đa 50 ký tự | Loại thao tác được đề xuất. |
|  | payload | TEXT | NOT NULL, nội dung JSON hợp lệ | Nội dung thay đổi được đề xuất. (Cần chốt cấu trúc theo loại thao tác.) |
|  | status | VARCHAR | NOT NULL<br>Giá trị: chờ xác nhận, hủy, hết hiệu lực, đang thực hiện, thành công, một phần, lỗi | Trạng thái của đề xuất, theo ProposalStatus ở §3.3.12; chỉ sửa hoặc hủy khi còn chờ xác nhận. |
|  | expires_at | TIMESTAMP |  | Đề xuất chờ hết hạn sau 30 phút theo §3.2.7; hết hạn không ngắt thao tác đã bắt đầu thực hiện. |

:::

#### 4.2.17. Bảng proposal_items

Lưu các ảnh hoặc album nằm trong phạm vi đề xuất.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK, FK | proposal_id | UUID | NOT NULL tham chiếu action_proposals.proposal_id | Định danh của thao tác đề xuất. |
| PK | position | INTEGER | NOT NULL, > 0 | Thứ tự đối tượng trong đề xuất. |
|  | target_type | VARCHAR | NOT NULL<br>Giá trị: photo, album | Loại đối tượng được đề xuất thay đổi. |
|  | target_id_history | UUID | NOT NULL | Mã ảnh hoặc album được ghi nhận trong đề xuất. |
|  | result | TEXT | Nội dung JSON hợp lệ | Kết quả thực hiện đối với đối tượng trong đề xuất. (Cần chốt cách gắn với phiên bản đề xuất.) |

:::

#### 4.2.18. Bảng processing_requests

Lưu yêu cầu để tra cứu sau mất mạng và tránh thực hiện lại phần đã thành công.

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK, FK | owner_id | UUID | NOT NULL tham chiếu users.user_id | Tài khoản sở hữu dữ liệu. |
| PK | request_id | UUID | NOT NULL | Mã yêu cầu do ứng dụng gửi để theo dõi kết quả. |
| FK | conversation_id | UUID | tham chiếu conversations.conversation_id | Định danh của cuộc hội thoại. |
| FK | proposal_id | UUID | tham chiếu action_proposals.proposal_id | Định danh của thao tác đề xuất. |
|  | proposal_version | INTEGER | > 0 | Phiên bản đề xuất được người dùng xác nhận. |
|  | request_type | VARCHAR | NOT NULL, tối đa 50 ký tự | Loại yêu cầu cần xử lý. |
|  | input | TEXT | NOT NULL, nội dung JSON hợp lệ | Thông tin đầu vào của yêu cầu. |
|  | status | VARCHAR | NOT NULL<br>Giá trị: đang xử lý, thành công, thất bại, một phần | Trạng thái xử lý yêu cầu. |
|  | result | TEXT | Nội dung JSON hợp lệ | Kết quả đã ghi nhận của yêu cầu xử lý. |
|  | created_at | TIMESTAMP | NOT NULL | Thời điểm tiếp nhận yêu cầu. |

:::

#### 4.2.19. Bảng image_jobs

Hàng đợi cho Worker xử lý metadata, OCR và embedding. (Tạm tách khỏi yêu cầu người dùng.)

::: {.spec-table .data-table}

| Khóa | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Diễn giải |
|---|---|---|---|---|
| PK | job_id | UUID | NOT NULL | Định danh duy nhất của công việc xử lý ảnh. |
| FK | photo_id | UUID | NOT NULL tham chiếu photos.photo_id, ON DELETE CASCADE | Định danh của ảnh. |
|  | job_type | VARCHAR | NOT NULL<br>Giá trị: metadata, ocr, embedding | Bước xử lý ảnh cần thực hiện. |
|  | status | VARCHAR | NOT NULL, mặc định chờ xử lý<br>Giá trị: chờ xử lý, đang xử lý, thành công, thất bại | Trạng thái của công việc xử lý ảnh. |
|  | attempt_count | INTEGER | NOT NULL, mặc định 0, ≥ 0 | Số lần thực hiện công việc. |
|  | last_error | TEXT |  | Nội dung lỗi ở lần xử lý gần nhất. |

:::

#### 4.2.20. Dữ liệu lưu ngoài cơ sở dữ liệu

Tệp ảnh gốc, ảnh thu nhỏ và ảnh đại diện được lưu trong Storage riêng tư. Các cột `photos.storage_key`, `photos.thumbnail_key` và `users.avatar_key` lưu vị trí tệp. URL truy cập có thời hạn không được lưu cố định.

PostgreSQL dùng extension PostGIS cho geometry(MultiPolygon, 4326) và pgvector cho vector(1024); không lưu hai trường này dưới dạng TEXT/JSON. Trên ERD, nhãn geometry được viết gọn; kiểu và SRID đầy đủ được đặc tả ở bảng provinces. Định danh dùng UUID thống nhất giữa khóa chính và khóa ngoại. Tham chiếu: [pgvector](https://github.com/pgvector/pgvector) và [PostGIS](https://postgis.net/docs/using_postgis_dbmanagement.html).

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
