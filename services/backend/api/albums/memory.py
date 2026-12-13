"""Transactional fakes for isolated tests, not a persistent application backend."""

from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass, field, replace
from threading import Lock
from uuid import UUID

from .domain import Album, AlbumError, AlbumPhoto, AlbumSummary, request_fingerprint
from .ports import RequestRecord


@dataclass
class MemoryState:
    albums: dict[UUID, Album] = field(default_factory=dict)
    links: dict[tuple[UUID, UUID], AlbumPhoto] = field(default_factory=dict)
    requests: dict[tuple[UUID, UUID], RequestRecord] = field(default_factory=dict)


class MemoryUnitOfWork:
    def __init__(self):
        self.state = MemoryState()
        self._lock = Lock()

    @contextmanager
    def transaction(self, *, read_only=False):
        with self._lock:
            working = deepcopy(self.state)
            yield working
            self.state = working

    @contextmanager
    def savepoint(self, transaction):
        before = deepcopy(transaction)
        try:
            yield
        except Exception:
            transaction.albums = before.albums
            transaction.links = before.links
            transaction.requests = before.requests
            raise


class MemoryRequestStore:
    def begin(self, owner_id, request_id, operation_input, transaction):
        fingerprint = request_fingerprint(operation_input)
        key = (owner_id, request_id)
        record = transaction.requests.get(key)
        if record is None:
            record = RequestRecord(owner_id, request_id, fingerprint, deepcopy(operation_input))
            transaction.requests[key] = record
        elif record.fingerprint == fingerprint and record.result is None:
            raise AlbumError("REQUEST_IN_PROGRESS", "Yêu cầu chưa hoàn tất.", 409, True)
        if record.fingerprint != fingerprint or record.operation_input != operation_input:
            raise AlbumError("IDEMPOTENCY_CONFLICT", "requestId đã dùng cho đầu vào khác.", 409)
        return deepcopy(record)

    def save(self, record, transaction):
        key = (record.owner_id, record.request_id)
        existing = transaction.requests[key]
        if (existing.fingerprint != record.fingerprint or
                existing.operation_input != record.operation_input or existing.result is not None):
            raise AlbumError("IDEMPOTENCY_CONFLICT", "Kết quả yêu cầu đã được lưu.", 409)
        transaction.requests[key] = deepcopy(record)


class MemoryAlbumRepository:
    def name_exists(self, owner_id, name, transaction):
        return any(a.owner_id == owner_id and a.name == name for a in transaction.albums.values())

    def insert(self, album, transaction):
        if self.name_exists(album.owner_id, album.name, transaction):
            raise AlbumError("ALBUM_NAME_EXISTS", "Tên album đã tồn tại.", 409)
        if album.album_id in transaction.albums:
            raise AlbumError("ALBUM_STORAGE_ERROR", "Không thể tạo album.", 503, True)
        transaction.albums[album.album_id] = album

    def add_photo(self, owner_id, album_id, photo_id, added_at, transaction):
        if self.get(owner_id, album_id, transaction) is None:
            raise AlbumError("ALBUM_NOT_FOUND", "Không tìm thấy album.", 404)
        if (album_id, photo_id) in transaction.links:
            return False
        transaction.links[(album_id, photo_id)] = AlbumPhoto(album_id, photo_id, added_at)
        return True

    def _owned(self, owner_id, album_id, transaction):
        album = transaction.albums.get(album_id)
        return album if album is not None and album.belongs_to(owner_id) else None

    def lock_album(self, owner_id, album_id, transaction):
        # MemoryUnitOfWork đã tuần tự hóa cả giao dịch bằng một khóa.
        return self._owned(owner_id, album_id, transaction) is not None

    def rename(self, owner_id, album_id, name, transaction):
        album = self._owned(owner_id, album_id, transaction)
        if album is None:
            return False
        if any(other.album_id != album_id and other.owner_id == owner_id and other.name == name
               for other in transaction.albums.values()):
            raise AlbumError("ALBUM_NAME_EXISTS", "Tên album đã tồn tại.", 409)
        transaction.albums[album_id] = replace(album, name=name)
        return True

    def delete(self, owner_id, album_id, transaction):
        if self._owned(owner_id, album_id, transaction) is None:
            return False
        del transaction.albums[album_id]
        for key in [key for key in transaction.links if key[0] == album_id]:
            del transaction.links[key]
        return True

    def remove_photo(self, owner_id, album_id, photo_id, transaction):
        if self._owned(owner_id, album_id, transaction) is None:
            return False
        return transaction.links.pop((album_id, photo_id), None) is not None

    def _photos(self, album_id, transaction):
        return sorted((p for p in transaction.links.values() if p.album_id == album_id),
                      key=lambda p: (p.added_at, p.photo_id))

    def get(self, owner_id, album_id, transaction):
        album = transaction.albums.get(album_id)
        if album is None or not album.belongs_to(owner_id):
            return None
        photos = self._photos(album_id, transaction)
        return AlbumSummary(album, len(photos), photos[0].photo_id if photos else None)

    def list(self, owner_id, offset, limit, transaction):
        albums = sorted((a for a in transaction.albums.values() if a.owner_id == owner_id),
                        key=lambda a: (-a.created_at.timestamp(), a.album_id))
        return [self.get(owner_id, a.album_id, transaction) for a in albums[offset:offset + limit]]

    def photo_ids(self, owner_id, album_id, offset, limit, transaction):
        if self.get(owner_id, album_id, transaction) is None:
            return []
        return [p.photo_id for p in self._photos(album_id, transaction)[offset:offset + limit]]

