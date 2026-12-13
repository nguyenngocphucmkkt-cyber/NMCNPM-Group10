"""Kiểm tra byte ảnh tải lên và tạo thumbnail bằng Pillow.

Chạy đồng bộ; router gọi qua thread pool (run_in_threadpool) để không chặn event loop.
Chỉ tin nội dung đã giải mã, không tin Content-Type hay đuôi tệp.
"""

from __future__ import annotations

import io
import warnings
from dataclasses import dataclass
from typing import BinaryIO

from PIL import Image, ImageOps, UnidentifiedImageError

from .errors import invalid_image, unsupported_media

THUMBNAIL_EDGE = 512


@dataclass(frozen=True)
class CheckedImage:
    format: str  # "jpg" | "jpeg" | "png" theo cột photos.format
    content_type: str
    width: int
    height: int


def check_image(source: BinaryIO, *, declared_name: str, max_pixels: int) -> CheckedImage:
    source.seek(0)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(source) as image:
                kind = image.format
                # MPO là tệp JPEG kèm ảnh phụ (ảnh .jpg của nhiều điện thoại); dùng ảnh chính.
                if kind not in ("JPEG", "MPO", "PNG"):
                    raise unsupported_media()
                width, height = image.size
                if width <= 0 or height <= 0 or width * height > max_pixels:
                    raise invalid_image("Kích thước ảnh không hợp lệ hoặc vượt giới hạn pixel.")
                image.load()  # Giải mã toàn bộ: bắt tệp cắt cụt/hỏng trước khi lưu.
    except (UnidentifiedImageError, Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise invalid_image("Không nhận dạng được ảnh JPEG/PNG.") from None
    except (OSError, SyntaxError, ValueError):
        raise invalid_image("Ảnh hỏng hoặc bị cắt cụt.") from None
    finally:
        source.seek(0)
    if kind == "PNG":
        return CheckedImage("png", "image/png", width, height)
    suffix = "jpeg" if declared_name.lower().endswith(".jpeg") else "jpg"
    return CheckedImage(suffix, "image/jpeg", width, height)


def make_thumbnail(source: BinaryIO) -> bytes:
    """JPEG cạnh dài tối đa 512 px, đã xoay theo EXIF. Lỗi để caller lưu ảnh không thumbnail."""
    source.seek(0)
    try:
        with Image.open(source) as image:
            upright = ImageOps.exif_transpose(image).convert("RGB")
            upright.thumbnail((THUMBNAIL_EDGE, THUMBNAIL_EDGE))
            buffer = io.BytesIO()
            upright.save(buffer, "JPEG", quality=80, optimize=True)
            return buffer.getvalue()
    finally:
        source.seek(0)
