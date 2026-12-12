# Cơ sở dữ liệu

Supabase PostgreSQL với pgvector và PostGIS. Thiết kế bảng ở [Template2 §4](../reports/Template2/Template2-ThietKe.md).

```text
db/
  migrate.py         runner (Cương)
  migrations/        NNN_<mo-ta>.sql
  seed/              dữ liệu chạy lại được cho môi trường test/demo
```

## Thứ tự migration

Cương cấp số trước khi chia nhánh. Chủ của từng số viết file tương ứng.

| Số | Nội dung | Chủ |
|---|---|---|
| `001` | Extension, plans/users, credentials/challenge/session | Cương |
| `002` | Yêu cầu xử lý và idempotency | Cương |
| `003` | provinces kèm seed tỉnh, photos, upload_items, image_jobs | Phúc (chiều vector theo `contracts/model.yaml`) |
| `004` | albums, album_photos | Quân |
| `005` | search_records, search_results | Huy |
| `006` | conversations, messages, conversation_results, action_proposals, proposal_items | Quân |
| `007` | FK liên miền sau khi đủ bảng | Cương |
| `008` | Giữ đường dẫn schema cho hàm kiểm đề xuất khi phục hồi từ pg_dump | Tích hợp |

## Quy ước

- Không sửa migration đã merge; thay đổi tiếp theo dùng số mới do Cương cấp.
- Runner ghi sổ bản đã áp dụng, chạy trong giao dịch và khóa để chỉ một tiến trình migrate.
- Seed chạy lại được, chỉ chứa hai tài khoản tổng hợp và dữ liệu có quyền sử dụng. Script dọn dữ liệu chỉ chạy trên môi trường test.
- Chuỗi kết nối, mật khẩu và chứng chỉ CA không đưa vào Git.
