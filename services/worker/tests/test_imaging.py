import io
from datetime import datetime, timedelta, timezone

import pytest
from PIL import Image

from image_worker import imaging
from image_worker.errors import IMAGE_CORRUPT, IMAGE_TOO_LARGE, IMAGE_UNSUPPORTED, ProcessingError

LIMIT = 64_000_000


def test_full_exif_with_offset_and_gps(image_factory):
    data = image_factory(
        taken="2025:08:15 10:30:00",
        offset="+09:00",
        gps=((21.0, 1.0, 30.0), "N", (105.0, 51.0, 0.0), "E"),
    )
    meta = imaging.decode(data, max_pixels=LIMIT).metadata
    assert meta.captured_at == datetime(2025, 8, 15, 10, 30, tzinfo=timezone(timedelta(hours=9)))
    assert meta.timezone_source == "EXIF_OFFSET"
    assert meta.latitude == pytest.approx(21.025)
    assert meta.longitude == pytest.approx(105.85)
    assert (meta.format, meta.width, meta.height) == ("JPEG", 64, 32)


def test_missing_offset_uses_t2_convention_and_says_so(image_factory):
    meta = imaging.decode(image_factory(taken="2024:01:02 03:04:05"), max_pixels=LIMIT).metadata
    assert meta.captured_at == datetime(2024, 1, 2, 3, 4, 5, tzinfo=timezone(timedelta(hours=7)))
    assert meta.timezone_source == "ASSUMED_UTC+7_T2"


def test_missing_exif_is_success_with_nulls(image_factory):
    meta = imaging.decode(image_factory(), max_pixels=LIMIT).metadata
    assert meta.captured_at is None and meta.timezone_source is None
    assert meta.latitude is None and meta.longitude is None
    assert meta.orientation == 1


def test_png_without_exif(image_factory):
    meta = imaging.decode(image_factory(fmt="PNG"), max_pixels=LIMIT).metadata
    assert meta.format == "PNG" and meta.captured_at is None


@pytest.mark.parametrize("raw", ["0000:00:00 00:00:00", "2025:13:40 10:00:00", "khong-phai-ngay"])
def test_invalid_capture_date_is_ignored(image_factory, raw):
    assert imaging.decode(image_factory(taken=raw), max_pixels=LIMIT).metadata.captured_at is None


def test_southern_western_gps_and_bad_ref(image_factory):
    data = image_factory(gps=((10.0, 30.0, 0.0), "S", (20.0, 0.0, 36.0), "W"))
    meta = imaging.decode(data, max_pixels=LIMIT).metadata
    assert meta.latitude == pytest.approx(-10.5)
    assert meta.longitude == pytest.approx(-20.01)
    bad = image_factory(gps=((10.0, 0.0, 0.0), "X", (20.0, 0.0, 0.0), "E"))
    meta = imaging.decode(bad, max_pixels=LIMIT).metadata
    assert (meta.latitude, meta.longitude) == (None, None)  # Không trả nửa cặp tọa độ.


def test_out_of_range_gps_is_dropped(image_factory):
    data = image_factory(gps=((95.0, 0.0, 0.0), "N", (20.0, 0.0, 0.0), "E"))
    meta = imaging.decode(data, max_pixels=LIMIT).metadata
    assert (meta.latitude, meta.longitude) == (None, None)


def test_orientation_is_applied_before_analysis(image_factory):
    decoded = imaging.decode(image_factory(size=(64, 32), orientation=6), max_pixels=LIMIT)
    assert decoded.metadata.orientation == 6
    assert decoded.rgb.size == (32, 64)  # Xoay 90°: ảnh cho OCR đúng hướng người dùng thấy.
    payload, content_type = imaging.bytes_for_encoder(b"original", decoded)
    assert content_type == "image/png" and payload.startswith(b"\x89PNG")


def test_upright_image_sends_original_bytes(image_factory):
    data = image_factory()
    decoded = imaging.decode(data, max_pixels=LIMIT)
    assert imaging.bytes_for_encoder(data, decoded) == (data, "image/jpeg")


def test_corrupt_and_truncated_files_are_not_retryable(image_factory):
    with pytest.raises(ProcessingError) as error:
        imaging.decode(b"\xff\xd8\xff\xe0 khong phai jpeg", max_pixels=LIMIT)
    assert error.value.code == IMAGE_CORRUPT and error.value.retryable is False
    truncated = image_factory(size=(300, 300))[:200]
    with pytest.raises(ProcessingError) as error:
        imaging.decode(truncated, max_pixels=LIMIT)
    assert error.value.code == IMAGE_CORRUPT and not error.value.retryable
    with pytest.raises(ProcessingError):
        imaging.decode(b"", max_pixels=LIMIT)


def test_unsupported_format(image_factory):
    with pytest.raises(ProcessingError) as error:
        imaging.decode(image_factory(fmt="GIF"), max_pixels=LIMIT)
    assert error.value.code == IMAGE_UNSUPPORTED and not error.value.retryable


def test_pixel_limit_checked_before_decoding(image_factory):
    with pytest.raises(ProcessingError) as error:
        imaging.decode(image_factory(size=(200, 200)), max_pixels=10_000)
    assert error.value.code == IMAGE_TOO_LARGE and not error.value.retryable


def _noise_jpeg(size, orientation):
    # Nhiễu gần như không nén được, giống trường hợp xấu nhất của ảnh nhiều chi tiết.
    image = Image.effect_noise(size, 100).convert("RGB")
    exif = Image.Exif()
    exif[0x0112] = orientation
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", exif=exif, quality=60)
    return buffer.getvalue()


def test_phone_photos_fit_model_service_limits():
    for size, orientation in (((4032, 3024), 6), ((8000, 6000), 1)):
        data = _noise_jpeg(size, orientation)
        decoded = imaging.decode(data, max_pixels=64_000_000)
        payload, content_type = imaging.bytes_for_encoder(data, decoded)
        sent = Image.open(io.BytesIO(payload))
        assert content_type == "image/png"
        assert len(payload) <= 20 * 1024 * 1024
        assert max(sent.size) == 2048
        assert (sent.height > sent.width) == (orientation == 6)


def test_phone_jpeg_with_embedded_second_image_is_processed_as_jpeg():
    buffer = io.BytesIO()
    Image.new("RGB", (64, 32), "white").save(
        buffer, "MPO", save_all=True, append_images=[Image.new("RGB", (16, 8), "black")]
    )
    data = buffer.getvalue()
    assert Image.open(io.BytesIO(data)).format == "MPO"
    decoded = imaging.decode(data, max_pixels=LIMIT)
    assert (decoded.metadata.format, decoded.rgb.size) == ("JPEG", (64, 32))
    assert decoded.rgb.getpixel((0, 0)) == (255, 255, 255)
    assert imaging.bytes_for_encoder(data, decoded) == (data, "image/jpeg")
