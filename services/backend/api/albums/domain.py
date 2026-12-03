from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
import json
from uuid import UUID


class AlbumError(Exception):
    def __init__(self, code: str, message: str, status: int, retryable: bool = False):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status
        self.retryable = retryable

    def as_dict(self) -> dict:
        return {"code": self.code, "message": self.message, "retryable": self.retryable}


def normalize_name(name: str) -> str:
    return name.strip()


def request_fingerprint(operation_input: dict) -> str:
    return sha256(json.dumps(operation_input, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")).encode("utf-8")).hexdigest()


def validate_name(name: str) -> None:
    if not name or len(name) > 255 or "\x00" in name:
        raise AlbumError("INVALID_ALBUM_NAME", "Tên album phải có 1–255 ký tự sau trim.", 422)


def validate_photo_selection(photo_ids, *, allow_empty: bool) -> None:
    """Danh sách ảnh không lặp; thêm/gỡ ảnh (U013) cần ít nhất một ảnh."""
    if len(photo_ids) != len(set(photo_ids)):
        raise AlbumError("INVALID_PHOTO_SELECTION", "Danh sách ảnh bị lặp.", 422)
    if not photo_ids and not allow_empty:
        raise AlbumError("INVALID_PHOTO_SELECTION", "Cần chọn ít nhất một ảnh.", 422)


@dataclass(frozen=True)
class Album:
    album_id: UUID
    owner_id: UUID
    name: str
    created_at: datetime

    def belongs_to(self, owner_id: UUID) -> bool:
        return self.owner_id == owner_id


@dataclass(frozen=True)
class AlbumPhoto:
    album_id: UUID
    photo_id: UUID
    added_at: datetime


@dataclass(frozen=True)
class AlbumSummary:
    album: Album
    photo_count: int
    cover_photo_id: UUID | None

    def as_dict(self) -> dict:
        return {
            "albumId": str(self.album.album_id), "name": self.album.name,
            "createdAt": self.album.created_at.isoformat(), "photoCount": self.photo_count,
            "coverPhotoId": str(self.cover_photo_id) if self.cover_photo_id else None,
        }

