# Dịch vụ PE-Core

Python 3.11, Windows, CUDA. Bắt đầu trong services/model. Trọng số và repo upstream đặt ngoài checkout. Dùng SDK upstream tại commit 3e352cca660658d4b5c90f42a7808b11469e4c66. Cả tokenizer và hai encoder dùng cùng revision. 32 token gồm cả hai token đầu/cuối của ngữ cảnh PE-Core.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cu128
.\.venv\Scripts\python -m pip install -r requirements.txt
git clone https://github.com/facebookresearch/perception_models "$env:TEMP/group10-pe"
git -C "$env:TEMP/group10-pe" checkout 3e352cca660658d4b5c90f42a7808b11469e4c66
$env:PYTHONPATH="$env:TEMP/group10-pe"
$env:MODEL_REVISION="bafb0f76541d399057e980a25947f67acec76575"
.\.venv\Scripts\python server.py --workers 1
~~~

Đo trên máy demo khi dịch vụ đã dừng để tránh nạp hai bản model. Chạy `.\.venv\Scripts\python benchmark.py anh-thu.jpg "a beach"` với cùng biến môi trường. peakCudaReservedMiB đo bộ nhớ do PyTorch giữ, khác tổng VRAM hệ thống. MODEL_CHECKPOINT có thể là đường dẫn tệp .pt đã tải, dịch vụ kiểm SHA-256 trước khi dùng. Lỗi CUDA được trả về cho caller. Khi dịch vụ đang chạy, mở terminal thứ hai, đặt cùng MODEL_REVISION và chạy `python verify_http.py` bằng venv của model để kiểm ảnh, văn bản và biên 32/33 token. Trong venv backend tại gốc repo, đặt TEST_DATABASE_URL, MODEL_SERVICE_URL và MODEL_REVISION; chạy `python -m services.backend.tests.search.verify_gpu` để gọi model thật và tìm lại ảnh qua PostgreSQL. Bản dịch trong phép thử này được cố định để kiểm riêng encoder và xếp hạng.
