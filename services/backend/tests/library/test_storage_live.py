"""Kiểm thử THẬT với Supabase Storage, chỉ chạy khi bật rõ LIBRARY_LIVE_STORAGE=1.

Dùng bucket test (TEST_STORAGE_BUCKET, mặc định photos-test), ghi một PNG tổng hợp dưới tiền tố
library-live-test/<uuid>/, ký URL, tải về so byte rồi xóa. Không in khóa hay URL ký.
"""

import io
import os
from uuid import uuid4

import httpx
import pytest
from PIL import Image

from api.library.storage import SupabaseStorageGateway

pytestmark = pytest.mark.live_storage


@pytest.mark.skipif(os.environ.get("LIBRARY_LIVE_STORAGE") != "1", reason="Chưa bật LIBRARY_LIVE_STORAGE=1")
def test_put_sign_download_delete_on_test_bucket():
    url, key = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    bucket = os.environ.get("TEST_STORAGE_BUCKET", "photos-test")
    if not url or not key:
        pytest.skip("Thiếu SUPABASE_URL/SUPABASE_SERVICE_ROLE_KEY trong môi trường.")
    assert bucket != os.environ.get("STORAGE_BUCKET", "photos"), "Chỉ chạy trên bucket test."
    buffer = io.BytesIO()
    Image.new("RGB", (2, 2), "white").save(buffer, "PNG")
    data = buffer.getvalue()
    object_key = f"library-live-test/{uuid4()}/original.png"
    gateway = SupabaseStorageGateway(url, key, bucket)
    gateway.put(object_key, io.BytesIO(data), "image/png")
    try:
        signed = gateway.sign(object_key, 60)
        assert signed.startswith("https://")
        downloaded = httpx.get(signed, timeout=30)
        assert downloaded.status_code == 200 and downloaded.content == data
    finally:
        assert gateway.delete(object_key)
