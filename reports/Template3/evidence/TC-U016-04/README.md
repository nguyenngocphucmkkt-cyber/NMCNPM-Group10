# TC-U016-04 — Mô tả vượt 32 token sau khi dịch

| Field | Specification |
|---|---|
| Test case | TC-U016-04 |
| Related Use case | U016 |
| Context | Dịch vụ mô hình đang chạy. |
| Input Data | Mô tả 32 token và 33 token. |
| Expected Output | 32 token được nhận; 33 token bị yêu cầu rút gọn, không tự cắt. |
| Actual Output | Mô tả 32 token được nhận (HTTP 200). Mô tả 33 token bị từ chối với yêu cầu rút gọn (HTTP 422 QUERY_TOO_LONG). Hai máy RTX 2050 và RTX 3050 cho kết quả như nhau. |
| Result | Passed |
| SHA đã chạy | `ceaa222` |
| Ngày chạy (UTC+7) | 08/12/2026 |
| Profile / phụ thuộc | PE-Core và bộ tách token thật trên RTX 2050 và RTX 3050; câu dịch cố định. |

## Test steps

1. Tìm với hai mô tả.
2. So phản hồi.

### Đối chiếu của Huy trên RTX 3050, 08/12/2026

Đã thử mã tìm kiếm tại `ceaa222` lúc 22:45 (UTC+7). PE-Core-L14-336 và tokenizer chạy thật trên RTX 3050 Laptop 6 GB, revision `bafb0f76541d399057e980a25947f67acec76575`. Router tìm kiếm dùng PostgreSQL/pgvector thử. Bộ dịch được cố định theo từng từ để tái tạo chính xác hai đầu vào sau dịch.

| Mô tả gửi tới Search | Đầu vào sau dịch | Số token do model đếm (gồm đầu và cuối) | Phản hồi Search |
|---|---|---:|---|
| “biển” lặp 30 lần | “beach” lặp 30 lần | 32 | HTTP 200 |
| “biển” lặp 31 lần | “beach” lặp 31 lần | 33 | HTTP 422, `QUERY_TOO_LONG` |

Đường xử lý từ router tìm kiếm tới model đạt biên 32/33 trên máy Huy. Xem [cách chạy lại cả hai phép thử](../TC-U016-01/README.md).

Phúc đo trên RTX 2050 cùng ngày, với câu dịch cố định “cat” lặp 30 và 31 lần, cho cùng kết quả: 32 token trả HTTP 200, 33 token trả HTTP 422 `QUERY_TOO_LONG`. Xem [bản ghi](../pe-core/20261208T074738Z_274ec308.json). Còn phải chạy với bản dịch thật và ghi thông báo rút gọn trên Android. Khi dùng bộ dịch thật, số từ tiếng Việt đầu vào có thể khác số token sau dịch.
