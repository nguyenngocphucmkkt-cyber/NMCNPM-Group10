"""Mở ảnh an toàn và đọc EXIF bằng Pillow.

Đầu vào: byte của tệp gốc đã lưu trong Storage (JPEG hoặc PNG).
Đầu ra: MetadataResult (ngày chụp, GPS, kích thước, hướng ảnh) và ảnh RGB đã xoay
đúng hướng cho bước OCR.

Quy tắc dữ liệu (T2 §3.3.1, §4.2):
- Thiếu ngày chụp hoặc GPS vẫn là thành công với giá trị None; không dùng ngày tải lên.
- Chỉ dùng DateTimeOriginal, rồi DateTimeDigitized. Thẻ DateTime ở IFD0 là thời điểm
  sửa tệp nên không được coi là ngày chụp.
- Có OffsetTimeOriginal/OffsetTimeDigitized thì dùng đúng offset đó. Thiếu offset thì
  hiểu là UTC+7 theo quy ước T2 §4.2 ("ngày chụp thiếu múi giờ được hiểu là UTC+7");
  timezone_source ghi rõ nguồn để không nhầm là múi giờ đọc được từ tệp.
- Kiểm tra số pixel trước khi giải nén để tránh ảnh "bom giải nén".
"""

from __future__ import annotations

import io
import math
import re
import warnings
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from PIL import Image, ImageOps, UnidentifiedImageError

from .errors import IMAGE_CORRUPT, IMAGE_TOO_LARGE, IMAGE_UNSUPPORTED, ProcessingError

# MPO là tệp JPEG kèm ảnh phụ (ảnh .jpg của nhiều điện thoại); chỉ dùng ảnh chính.
SUPPORTED_FORMATS = frozenset({"JPEG", "MPO", "PNG"})
ENCODER_MAX_PIXELS = 40_000_000
ENCODER_MAX_SIDE = 2048
VIETNAM_TZ = timezone(timedelta(hours=7))

# Mã thẻ EXIF chuẩn (CIPA DC-008).
_EXIF_IFD = 0x8769
_GPS_IFD = 0x8825
_ORIENTATION = 0x0112
_DATETIME_ORIGINAL = 0x9003
_DATETIME_DIGITIZED = 0x9004
_OFFSET_ORIGINAL = 0x9011
_OFFSET_DIGITIZED = 0x9012
_GPS_LAT_REF, _GPS_LAT, _GPS_LON_REF, _GPS_LON = 1, 2, 3, 4

_EXIF_DATETIME = re.compile(r"^(\d{4}):(\d{2}):(\d{2}) (\d{2}):(\d{2}):(\d{2})")
_EXIF_OFFSET = re.compile(r"^([+-])(\d{2}):(\d{2})$")


@dataclass(frozen=True)
class MetadataResult:
    format: str
    width: int
    height: int
    orientation: int
    captured_at: datetime | None
    timezone_source: str | None  # "EXIF_OFFSET", "ASSUMED_UTC+7_T2" hoặc None khi không có ngày
    latitude: float | None
    longitude: float | None


@dataclass(frozen=True)
class DecodedImage:
    metadata: MetadataResult
    rgb: Image.Image  # Đã áp dụng orientation, chế độ RGB.


def _open_checked(data: bytes, max_pixels: int) -> Image.Image:
    if not data:
        raise ProcessingError(IMAGE_CORRUPT, "Tệp rỗng.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            image = Image.open(io.BytesIO(data))
    except (UnidentifiedImageError, Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise ProcessingError(IMAGE_CORRUPT, "Không nhận dạng được ảnh.") from None
    except OSError:
        raise ProcessingError(IMAGE_CORRUPT, "Không đọc được phần đầu tệp ảnh.") from None
    if image.format not in SUPPORTED_FORMATS:
        raise ProcessingError(IMAGE_UNSUPPORTED, f"Định dạng {image.format} không được hỗ trợ.")
    width, height = image.size
    if width <= 0 or height <= 0:
        raise ProcessingError(IMAGE_CORRUPT, "Kích thước ảnh không hợp lệ.")
    if width * height > max_pixels:
        raise ProcessingError(IMAGE_TOO_LARGE, f"Ảnh {width}x{height} vượt giới hạn {max_pixels} pixel.")
    return image


def _rational(value) -> float:
    # Pillow trả IFDRational hoặc tuple (tử, mẫu) tùy phiên bản/tệp.
    if isinstance(value, tuple) and len(value) == 2:
        num, den = value
        if not den:
            raise ValueError("Mẫu số 0")
        return float(num) / float(den)
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("Giá trị không hữu hạn")
    return result


def _gps_coordinate(dms, ref, positive: str, negative: str, limit: float) -> float | None:
    try:
        degrees, minutes, seconds = (_rational(part) for part in dms)
    except (TypeError, ValueError, ZeroDivisionError):
        return None
    if isinstance(ref, bytes):
        ref = ref.decode("ascii", "ignore")
    ref = (ref or "").strip().upper()
    if ref not in (positive, negative):
        return None
    if not (0 <= minutes < 60 and 0 <= seconds < 60):
        return None
    value = degrees + minutes / 60 + seconds / 3600
    if ref == negative:
        value = -value
    if not math.isfinite(value) or abs(value) > limit:
        return None
    return round(value, 7)


def read_gps(exif: Image.Exif) -> tuple[float | None, float | None]:
    """Trả (latitude, longitude) hoặc (None, None); không bao giờ trả một nửa cặp."""
    try:
        gps = exif.get_ifd(_GPS_IFD)
    except Exception:  # noqa: BLE001 - IFD hỏng được coi như không có GPS.
        return None, None
    if not gps or _GPS_LAT not in gps or _GPS_LON not in gps:
        return None, None
    lat = _gps_coordinate(gps.get(_GPS_LAT), gps.get(_GPS_LAT_REF), "N", "S", 90)
    lon = _gps_coordinate(gps.get(_GPS_LON), gps.get(_GPS_LON_REF), "E", "W", 180)
    if lat is None or lon is None:
        return None, None
    return lat, lon


def _text(value) -> str | None:
    if value is None:
        return None
    if isinstance(value, bytes):
        value = value.decode("ascii", "ignore")
    return str(value).strip("\x00 ").strip() or None


def parse_exif_datetime(raw: str | None, offset: str | None) -> tuple[datetime | None, str | None]:
    """Chuyển chuỗi EXIF 'YYYY:MM:DD HH:MM:SS' thành datetime có múi giờ.

    Ngày toàn số 0 hoặc sai lịch được coi là không có ngày chụp.
    """
    if not raw:
        return None, None
    match = _EXIF_DATETIME.match(raw)
    if not match:
        return None, None
    try:
        local = datetime(*(int(part) for part in match.groups()))
    except ValueError:
        return None, None
    if offset:
        offset_match = _EXIF_OFFSET.match(offset)
        if offset_match:
            sign, hours, minutes = offset_match.groups()
            delta = timedelta(hours=int(hours), minutes=int(minutes))
            if delta <= timedelta(hours=14):
                tz = timezone(delta if sign == "+" else -delta)
                return local.replace(tzinfo=tz), "EXIF_OFFSET"
    return local.replace(tzinfo=VIETNAM_TZ), "ASSUMED_UTC+7_T2"


def read_captured_at(exif: Image.Exif) -> tuple[datetime | None, str | None]:
    try:
        sub = exif.get_ifd(_EXIF_IFD)
    except Exception:  # noqa: BLE001
        sub = {}
    for date_tag, offset_tag in (
        (_DATETIME_ORIGINAL, _OFFSET_ORIGINAL),
        (_DATETIME_DIGITIZED, _OFFSET_DIGITIZED),
    ):
        captured, source = parse_exif_datetime(_text(sub.get(date_tag)), _text(sub.get(offset_tag)))
        if captured is not None:
            return captured, source
    return None, None


def decode(data: bytes, *, max_pixels: int) -> DecodedImage:
    """Đọc metadata và giải mã ảnh. Ảnh hỏng/không hỗ trợ ném ProcessingError retryable=False."""
    image = _open_checked(data, max_pixels)
    try:
        exif = image.getexif()
    except Exception:  # noqa: BLE001 - EXIF hỏng không làm hỏng ảnh.
        exif = Image.Exif()
    orientation = exif.get(_ORIENTATION, 1)
    if not isinstance(orientation, int) or not 1 <= orientation <= 8:
        orientation = 1
    captured_at, timezone_source = read_captured_at(exif)
    latitude, longitude = read_gps(exif)
    try:
        image.load()
        upright = ImageOps.exif_transpose(image)
        rgb = upright.convert("RGB")
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        raise ProcessingError(IMAGE_CORRUPT, "Ảnh bị cắt cụt hoặc giải mã lỗi.") from None
    width, height = image.size  # Kích thước lưu trong tệp, khớp cột photos.width/height.
    metadata = MetadataResult(
        format="JPEG" if image.format == "MPO" else image.format,
        width=width,
        height=height,
        orientation=orientation,
        captured_at=captured_at,
        timezone_source=timezone_source,
        latitude=latitude,
        longitude=longitude,
    )
    return DecodedImage(metadata=metadata, rgb=rgb)


def bytes_for_encoder(data: bytes, decoded: DecodedImage) -> tuple[bytes, str]:
    """Byte gửi dịch vụ mô hình.

    Ảnh không cần xoay: gửi nguyên byte gốc như T2 §3.2.13. Ảnh có orientation 2–8:
    gửi PNG không mất dữ liệu của ảnh đã xoay để vector khớp hướng người dùng nhìn thấy,
    không phụ thuộc dịch vụ mô hình có đọc EXIF hay không.

    Dịch vụ mô hình từ chối ảnh trên 40 triệu điểm ảnh hoặc 20 MiB, mà PNG của ảnh điện thoại dễ
    vượt mức đó. Ảnh phải mã hóa lại được thu về cạnh dài 2048; mô hình chỉ dùng 336 điểm ảnh.
    """
    if decoded.metadata.orientation == 1 and decoded.rgb.width * decoded.rgb.height <= ENCODER_MAX_PIXELS:
        content_type = "image/png" if decoded.metadata.format == "PNG" else "image/jpeg"
        return data, content_type
    image = decoded.rgb.copy()
    image.thumbnail((ENCODER_MAX_SIDE, ENCODER_MAX_SIDE))
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue(), "image/png"
