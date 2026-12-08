from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timezone
from typing import Callable, Sequence
from uuid import UUID, uuid4

from .domain import (Album, AlbumError, normalize_name, request_fingerprint, validate_name,
                     validate_photo_selection)
from .ports import AlbumRepository, PhotoReadPort, RequestStore, UnitOfWork


PAGE_SIZE = 30


class AlbumService:
    def __init__(self, repository: AlbumRepository, photos: PhotoReadPort,
                 requests: RequestStore, uow: UnitOfWork, *,
                 clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
                 new_id: Callable[[], UUID] = uuid4):
        self.repository = repository
        self.photos = photos
        self.requests = requests
        self.uow = uow
        self.clock = clock
        self.new_id = new_id

    def create_album(self, owner_id: UUID, name: str, request_id: UUID,
                     photo_ids: Sequence[UUID] = ()) -> dict:
        name = _input_name(name)
        ids = tuple(photo_ids)
        operation = {"action_type": "CREATE_ALBUM", "parameters": {"album_name": name},
                     "targets": _photo_targets(ids), "proposal": None}
        return self._execute(owner_id, request_id, operation, 201,
                             lambda transaction: self._create(owner_id, name, request_id, ids, transaction))

    def rename_album(self, owner_id: UUID, album_id: UUID, name: str, request_id: UUID) -> dict:
        """U012 luồng 2: cùng quy tắc tên như U011; chỉ đổi tên, giữ ảnh và liên kết."""
        name = _input_name(name)
        operation = {"action_type": "RENAME_ALBUM", "parameters": {"new_name": name},
                     "targets": _album_targets(album_id), "proposal": None}

        def rename(transaction):
            validate_name(name)
            if not self.repository.rename(owner_id, album_id, name, transaction):
                raise _album_not_found()
            return {"requestId": str(request_id),
                    "album": self._get(owner_id, album_id, 1, transaction)}

        return self._execute(owner_id, request_id, operation, 200, rename)

    def delete_album(self, owner_id: UUID, album_id: UUID, request_id: UUID) -> dict:
        """U014: xóa album và liên kết; ảnh gốc, album khác và dung lượng giữ nguyên."""
        operation = {"action_type": "DELETE_ALBUM", "parameters": {},
                     "targets": _album_targets(album_id), "proposal": None}

        def delete(transaction):
            if not self.repository.delete(owner_id, album_id, transaction):
                raise _album_not_found()
            return {"requestId": str(request_id), "albumId": str(album_id)}

        return self._execute(owner_id, request_id, operation, 200, delete)

    def add_photos(self, owner_id: UUID, album_id: UUID, photo_ids: Sequence[UUID],
                   request_id: UUID) -> dict:
        """U013 luồng 1: mọi ảnh phải khả dụng, nếu không thì từ chối toàn bộ; ảnh đã có được bỏ qua."""
        ids = tuple(photo_ids)
        operation = {"action_type": "ADD_PHOTOS", "parameters": {"album_id": str(album_id)},
                     "targets": _photo_targets(ids), "proposal": None}

        def add(transaction):
            validate_photo_selection(ids, allow_empty=False)
            if not self.repository.lock_album(owner_id, album_id, transaction):
                raise _album_not_found()
            self.photos.require_available(owner_id, ids, transaction)
            now = self._now()
            added, skipped = [], []
            for photo_id in ids:
                linked = self.repository.add_photo(owner_id, album_id, photo_id, now, transaction)
                (added if linked else skipped).append(str(photo_id))
            return {"requestId": str(request_id), "addedPhotoIds": added, "skippedPhotoIds": skipped,
                    "album": self._get(owner_id, album_id, 1, transaction)}

        return self._execute(owner_id, request_id, operation, 200, add)

    def remove_photos(self, owner_id: UUID, album_id: UUID, photo_ids: Sequence[UUID],
                      request_id: UUID) -> dict:
        """U013 luồng 2: chỉ gỡ liên kết; ảnh không có trong album được bỏ qua."""
        ids = tuple(photo_ids)
        operation = {"action_type": "REMOVE_PHOTOS", "parameters": {"album_id": str(album_id)},
                     "targets": _photo_targets(ids), "proposal": None}

        def remove(transaction):
            validate_photo_selection(ids, allow_empty=False)
            if not self.repository.lock_album(owner_id, album_id, transaction):
                raise _album_not_found()
            removed, skipped = [], []
            for photo_id in ids:
                unlinked = self.repository.remove_photo(owner_id, album_id, photo_id, transaction)
                (removed if unlinked else skipped).append(str(photo_id))
            return {"requestId": str(request_id), "removedPhotoIds": removed,
                    "skippedPhotoIds": skipped, "album": self._get(owner_id, album_id, 1, transaction)}

        return self._execute(owner_id, request_id, operation, 200, remove)

    def _execute(self, owner_id, request_id, operation, success_status, work):
        """Chạy work trong savepoint dưới khóa (owner, requestId) rồi lưu kết quả hoặc lỗi.

        Gửi lại cùng đầu vào trả snapshot đã lưu, không thực hiện lại; khác đầu vào trả 409.
        """
        fingerprint = request_fingerprint(operation)
        failure = None
        with self.uow.transaction() as transaction:
            record = self.requests.begin(owner_id, request_id, operation, transaction)
            if record.fingerprint != fingerprint or record.operation_input != operation:
                raise AlbumError("IDEMPOTENCY_CONFLICT", "requestId đã dùng cho đầu vào khác.", 409)
            if record.result is not None:
                result = deepcopy(record.result)
                if record.http_status != success_status:
                    failure = AlbumError(result["code"], result["message"],
                                         record.http_status, result["retryable"])
            else:
                try:
                    with self.uow.savepoint(transaction):
                        result = work(transaction)
                except AlbumError as error:
                    failure = error
                    result = error.as_dict()
                self.requests.save(replace(record, result=result,
                                           http_status=failure.status if failure else success_status),
                                   transaction)
        # Raising inside the transaction would roll back the durable error record.
        if failure:
            raise failure
        return deepcopy(result)

    def _now(self):
        now = self.clock()
        if now.tzinfo is None or now.utcoffset() is None:
            raise ValueError("Album clock must return a timezone-aware datetime")
        return now

    def _create(self, owner_id, name, request_id, ids, transaction):
        validate_name(name)
        validate_photo_selection(ids, allow_empty=True)
        if self.repository.name_exists(owner_id, name, transaction):
            raise AlbumError("ALBUM_NAME_EXISTS", "Tên album đã tồn tại.", 409)
        self.photos.require_available(owner_id, ids, transaction)
        now = self._now()
        album = Album(self.new_id(), owner_id, name, now)
        self.repository.insert(album, transaction)
        for photo_id in ids:
            self.repository.add_photo(owner_id, album.album_id, photo_id, now, transaction)
        return {"requestId": str(request_id),
                "album": self._get(owner_id, album.album_id, 1, transaction)}

    def list(self, owner_id: UUID, page: int = 1) -> dict:
        self._validate_page(page)
        with self.uow.transaction(read_only=True) as transaction:
            rows = self.repository.list(owner_id, (page - 1) * PAGE_SIZE, PAGE_SIZE + 1, transaction)
            return {"items": [row.as_dict() for row in rows[:PAGE_SIZE]], "page": page,
                    "pageSize": PAGE_SIZE, "hasMore": len(rows) > PAGE_SIZE}

    def validate_proposal_name(self, owner_id, name, transaction):
        name = normalize_name(name)
        validate_name(name)
        if self.repository.name_exists(owner_id, name, transaction):
            raise AlbumError("ALBUM_NAME_EXISTS", "Tên album đã tồn tại.", 409)
        return name

    def start_confirmed_album(self, owner_id, name, transaction):
        """Caller persists resultRef in this same unit transaction (U018)."""
        name = self.validate_proposal_name(owner_id, name, transaction)
        album = Album(self.new_id(), owner_id, name, self.clock())
        self.repository.insert(album, transaction)
        return album.album_id

    def add_confirmed_photo(self, owner_id, album_id, photo_id, transaction):
        """Caller persists item progress in this same unit transaction."""
        self.photos.require_available(owner_id, [photo_id], transaction)
        self.repository.add_photo(owner_id, album_id, photo_id, self.clock(), transaction)

    def get(self, owner_id: UUID, album_id: UUID, page: int = 1) -> dict:
        self._validate_page(page)
        with self.uow.transaction(read_only=True) as transaction:
            return self._get(owner_id, album_id, page, transaction)

    def _get(self, owner_id, album_id, page, transaction):
        summary = self.repository.get(owner_id, album_id, transaction)
        if summary is None:
            raise _album_not_found()
        ids = self.repository.photo_ids(owner_id, album_id, (page - 1) * PAGE_SIZE,
                                       PAGE_SIZE + 1, transaction)
        return {**summary.as_dict(), "photoIds": [str(photo_id) for photo_id in ids[:PAGE_SIZE]],
                "page": page, "pageSize": PAGE_SIZE, "hasMore": len(ids) > PAGE_SIZE}

    @staticmethod
    def _validate_page(page):
        if type(page) is not int or page < 1:
            raise AlbumError("INVALID_INPUT", "Trang phải là số nguyên dương.", 422)


def _input_name(name):
    name = normalize_name(name)
    if "\x00" in name:
        # PostgreSQL text/jsonb không lưu được NUL nên không thể ghi đầu vào vào RequestStore.
        # Lỗi chỉ phụ thuộc đầu vào nên từ chối trước khi giữ requestId vẫn cho cùng kết quả.
        validate_name(name)
    return name


def _album_not_found():
    # Album của owner khác và album không tồn tại trả cùng một lỗi 404.
    return AlbumError("ALBUM_NOT_FOUND", "Không tìm thấy album.", 404)


def _photo_targets(photo_ids):
    # Giữ thứ tự ảnh đầu vào trong hash theo T2 §4.2.18.
    return [{"target_type": "photo", "target_id_history": str(photo_id)} for photo_id in photo_ids]


def _album_targets(album_id):
    return [{"target_type": "album", "target_id_history": str(album_id)}]
