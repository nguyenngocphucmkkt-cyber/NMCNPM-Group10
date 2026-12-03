# Nhật ký sử dụng AI – Template 3

Đọc [AGENTS.md](../../AGENTS.md) để biết quy tắc ghi log.

**Template:** T03 – Kiểm thử và demo

**Thời gian ghi nhận:** 02/12/2026 02:23:43 – 03/12/2026 15:48:08 (UTC+7)

## W07 – 30/11/2026 đến 06/12/2026

| ID prompt | Timestamp (UTC+7) | Đường dẫn file liên quan | Thành viên | Mục đích sử dụng AI |
|---|---|---|---|---|
| T03-20261202-001 | 02/12/2026 02:23:43 | `contracts/openapi/albums.yaml`<br>`contracts/openapi/assistant.yaml`<br>`contracts/examples/albums/`<br>`contracts/examples/assistant/`<br>`services/backend/api/albums/`<br>`services/backend/api/assistant/`<br>`services/backend/api/integrations/llm/`<br>`services/backend/tests/albums/`<br>`services/backend/tests/assistant/`<br>`db/migrations/004_albums.sql`<br>`db/migrations/006_assistant.sql`<br>`demo/fixtures/conversations/`<br>`reports/Template3/evidence/`<br>`.codex-night/` | Đông Quân | Hỗ trợ triển khai và kiểm thử module Album và Tác nhân theo Template2. |
| T03-20261202-002 | 02/12/2026 06:49:18 | `db/migrations/006_assistant.sql`<br>`services/backend/api/albums/README.md`<br>`services/backend/api/integrations/llm/README.md`<br>`services/backend/api/assistant/` | Đông Quân | Chạy kiểm thử các bản nháp module Album và Tác nhân trên PostgreSQL thử, sửa lỗi migration và tách commit theo giai đoạn. |
| T03-20261203-001 | 03/12/2026 14:29:35 | `services/backend/api/albums/`<br>`services/backend/tests/albums/`<br>`contracts/openapi/albums.yaml`<br>`contracts/examples/albums/`<br>`services/backend/api/assistant/`<br>`services/backend/tests/assistant/` | Đông Quân | Hỗ trợ lưu hội thoại và đề xuất vào PostgreSQL, bổ sung thao tác album trực tiếp, review và sửa lỗi luồng hội thoại và xác nhận đề xuất, có dùng subagent. |
