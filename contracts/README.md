# Hợp đồng giao tiếp

Nguồn duy nhất cho giao tiếp giữa Android, Backend, worker và dịch vụ mô hình. Quy ước dây (JSON camelCase, UUID, ISO 8601 có múi giờ, `requestId`, lỗi `{code,message,retryable}`) ở [bàn giao Template3 §4](../docs/TEMPLATE3-HANDOFF.md). Quân duyệt phiên bản `v1`.

| File | Chủ |
|---|---|
| `openapi/root.yaml`, `openapi/common.yaml`, `openapi/auth.yaml` | Cương |
| `openapi/library.yaml` | Phúc |
| `openapi/search.yaml`, `model.yaml` | Huy |
| `openapi/albums.yaml`, `openapi/assistant.yaml` | Quân |
| `examples/<miền>/` | Chủ của miền tương ứng |

## Quy ước

- Mỗi endpoint có ít nhất một ví dụ thành công và một ví dụ lỗi trong `examples/<miền>/`.
- Đổi trường thì cập nhật producer, consumer, fixture và test hợp đồng trong cùng đợt merge; báo chủ module phía bên kia trong PR.
- Fixture liên module dùng chung bộ UUID cố định (I, P, R1, R2, A1) như ví dụ ở §4.
- Harness kiểm tra hợp đồng nằm ở [tests/contract/](../tests/README.md) do Cương giữ.
