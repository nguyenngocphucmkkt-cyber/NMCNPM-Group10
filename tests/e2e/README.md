# Smoke hai tài khoản

Sau khi chủ module đã ghép auth, thư viện, worker và chat, chạy từ root bằng Python có httpx. Dùng tài khoản demo riêng, một ảnh mới có dòng chữ dễ nhận biết; script sẽ tạo ảnh và album thật trong tài khoản A.

~~~powershell
.\scripts\demo\smoke.ps1 -Profile live -BaseUrl https://TEN-MAY-DEMO/v1 -Image D:\demo\bien-bao.png -Ocr "HỘI AN"
~~~

Nhập email và mật khẩu A/B tại terminal. Kết quả in theo bước, mã thoát khác 0 khi sai. Trong profile test, truyền URL loopback của cả stack. Đổi URL bằng tham số, không ghi token vào log. Bước mô phỏng mất phản hồi bỏ kết quả lần xác nhận đầu và tra requestId trước khi phát lại. Cần diễn tập riêng trên Android với mạng bị ngắt thật.

Script dùng đúng DTO trong `contracts/`: PUT tải ảnh trả `photo.photoId`, tin nhắn trả `proposal.proposalId/version`, `GET /requests/{id}` trả `resultRef`. `python -m pytest tests/e2e -q` kiểm chính script bằng HTTP giả lập, gồm ca cố tình trả 200 cho B; kết quả đó chỉ đánh giá script.

## Stack cục bộ không cần GPU và khóa dịch vụ

`local_stack.py` chạy API, PostgreSQL 001–007, worker và PaddleOCR thật trên một máy. Storage ghi ra đĩa, LLM theo mẫu câu và encoder theo màu là bản thay thế trong `fixture_services.py`. Dùng để thử app Android và smoke trước khi có máy demo; không ghi kết quả là đã kiểm Supabase, OpenAI hay PE-Core.

~~~powershell
$env:LOCAL_STACK_DATABASE_URL = "postgresql://USER:PASS@127.0.0.1:5432/DB_RIENG"   # PostgreSQL có pgvector và PostGIS
$env:DEMO_ACCOUNT_A_PASSWORD = "..."; $env:DEMO_ACCOUNT_B_PASSWORD = "..."
services\backend\.venv\Scripts\python.exe tests\e2e\local_stack.py
adb reverse tcp:8000 tcp:8000   # Android gọi http://localhost:8000/v1/
~~~

## Chạy 25 ca nghiệm thu

Khi stack trên đang chạy, dùng lại ba biến môi trường đó:

~~~powershell
services\backend\.venv\Scripts\python.exe tests\e2e\acceptance.py   # ghi evidence/local-stack/results.json
python tools\template3_cases.py                                        # điền bảng vào Template3-KiemThu.md
python tools\build_report.py --template 3
~~~

TC-U002-04 và TC-U002-05 phải chạy tay trên điện thoại hoặc emulator; ghi quan sát vào `ui.json` cạnh `results.json` trước khi chạy script. TC-U016-01 và TC-U016-04 phụ thuộc PE-Core nên script không kết luận Passed. `tests/e2e/smoke.py` mới là bước kiểm trên máy demo với Supabase, OpenAI và PE-Core thật.

Thêm `--real-llm` để dùng `OPENAI_API_KEY` thật. `tests/contract/test_integration.py` dùng cùng các bản thay thế để kiểm luồng liên module tự động.
