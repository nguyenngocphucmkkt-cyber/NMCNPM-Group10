from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timezone
from typing import Callable, Sequence
from uuid import UUID, uuid4

from .domain import Album, AlbumError, normalize_name, request_fingerprint, validate_name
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
        name = normalize_name(name)
        ids = tuple(photo_ids)
        operation = {"action_type": "CREATE_ALBUM", "parameters": {"album_name": name},
                     "targets": [{"target_type": "photo", "target_id_history": str(photo_id)}
                                 for photo_id in ids], "proposal": None}
        fingerprint = request_fingerprint(operation)
        failure = None
        with self.uow.transaction() as transaction:
            record = self.requests.begin(owner_id, request_id, operation, transaction)
            if record.fingerprint != fingerprint or record.operation_input != operation:
                raise AlbumError("IDEMPOTENCY_CONFLICT", "requestId đã dùng cho đầu vào khác.", 409)
            if record.result is not None:
                result = deepcopy(record.result)
                if record.http_status != 201:
                    failure = AlbumError(result["code"], result["message"],
                                         record.http_status, result["retryable"])
            else:
                try:
                    with self.uow.savepoint(transaction):
                        result = self._create(owner_id, name, request_id, ids, transaction)
                except AlbumError as error:
                    failure = error
                    result = error.as_dict()
                self.requests.save(replace(record, result=result,
                                           http_status=failure.status if failure else 201), transaction)
        # Raising inside the transaction would roll back the durable error record.
        if failure:
            raise failure
        return deepcopy(result)

    def _create(self, owner_id, name, request_id, ids, transaction):
        validate_name(name)
        if len(ids) != len(set(ids)):
            raise AlbumError("INVALID_PHOTO_SELECTION", "Danh sách ảnh bị lặp.", 422)
        if self.repository.name_exists(owner_id, name, transaction):
            raise AlbumError("ALBUM_NAME_EXISTS", "Tên album đã tồn tại.", 409)
        self.photos.require_available(owner_id, ids, transaction)
        now = self.clock()
        if now.tzinfo is None or now.utcoffset() is None:
            raise ValueError("Album clock must return a timezone-aware datetime")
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
            raise AlbumError("ALBUM_NOT_FOUND", "Không tìm thấy album.", 404)
        ids = self.repository.photo_ids(owner_id, album_id, (page - 1) * PAGE_SIZE,
                                       PAGE_SIZE + 1, transaction)
        return {**summary.as_dict(), "photoIds": [str(photo_id) for photo_id in ids[:PAGE_SIZE]],
                "page": page, "pageSize": PAGE_SIZE, "hasMore": len(ids) > PAGE_SIZE}

    @staticmethod
    def _validate_page(page):
        if type(page) is not int or page < 1:
            raise AlbumError("INVALID_INPUT", "Trang phải là số nguyên dương.", 422)

