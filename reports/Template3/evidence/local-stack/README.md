# Nghiệm thu trên stack cục bộ

`results.json` do `tests/e2e/acceptance.py` ghi khi chạy 25 ca qua HTTP trên `tests/e2e/local_stack.py`. Tệp ghi commit nền, có thay đổi chưa commit hay không, phiên bản CSDL, thành phần thật và thành phần thay thế.

| Thành phần | Trong lượt chạy này |
|---|---|
| API, PostgreSQL 001–007, worker, PaddleOCR, ranh giới tỉnh HDX | Thật |
| Storage | Thư mục trên đĩa, thay Supabase Storage |
| LLM | Mẫu câu cố định, thay OpenAI |
| Encoder | Vector theo màu, thay PE-Core-L14-336 |

- Passed ở đây xác nhận nghiệp vụ trong phạm vi trên. Không dùng để kết luận Supabase, OpenAI, PE-Core hay máy demo đã đạt; README của từng ca ghi môi trường đã chạy.
- TC-U016-01 và TC-U016-04 ghi “Chờ PE-Core”: đã chạy nhưng không kết luận ở đây; kết quả với PE-Core thật ở [reruns](../reruns/results.json).
- TC-U002-04 và TC-U002-05 chạy tay trên emulator API 36. Quan sát ở `ui.json`, ảnh màn hình ở `screens/`.

Chạy lại: xem [tests/e2e/README.md](../../../../tests/e2e/README.md).
