"""Fixture dùng chung. Mọi ảnh test được tạo bằng code, không dùng ảnh cá nhân."""

import io
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

SERVICE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVICE_ROOT))


def make_image(
    *,
    fmt: str = "JPEG",
    size: tuple[int, int] = (64, 32),
    orientation: int | None = None,
    taken: str | None = None,
    offset: str | None = None,
    gps: tuple[tuple, str, tuple, str] | None = None,
    text: str | None = None,
) -> bytes:
    """Ảnh tổng hợp kèm EXIF tùy chọn. gps = (lat_dms, 'N'|'S', lon_dms, 'E'|'W')."""
    image = Image.new("RGB", size, "white")
    if text:
        ImageDraw.Draw(image).text((2, 2), text, fill="black")
    exif = Image.Exif()
    if orientation is not None:
        exif[0x0112] = orientation
    if taken is not None:
        sub = exif.get_ifd(0x8769)
        sub[0x9003] = taken
        if offset is not None:
            sub[0x9011] = offset
    if gps is not None:
        lat, lat_ref, lon, lon_ref = gps
        ifd = exif.get_ifd(0x8825)
        ifd[1], ifd[2], ifd[3], ifd[4] = lat_ref, lat, lon_ref, lon
    buffer = io.BytesIO()
    if fmt == "JPEG":
        image.save(buffer, "JPEG", exif=exif)
    else:
        image.save(buffer, fmt, exif=exif) if len(exif) else image.save(buffer, fmt)
    return buffer.getvalue()


@pytest.fixture
def image_factory():
    return make_image
