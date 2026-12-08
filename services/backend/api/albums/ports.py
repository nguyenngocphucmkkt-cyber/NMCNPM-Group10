"""All adapters in one operation must use the same transaction.

For PostgreSQL, transaction is a psycopg Connection. RequestStore.begin must
reserve and serialize (owner, requestId), including an absent key, until commit.
PhotoReadPort must protect checked photos against concurrent deletion until that
commit. These guarantees belong to the adapters, not an API process local lock.
"""

# AlbumRepository có phương thức tên `list`; hoãn đánh giá annotation để `list[UUID]` phía sau
# không trỏ nhầm vào phương thức đó trên Python 3.12/3.13.
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, ContextManager, Protocol, Sequence
from uuid import UUID

from .domain import Album, AlbumSummary


Transaction = Any


@dataclass(frozen=True)
class CurrentUser:
    owner_id: UUID


@dataclass(frozen=True)
class RequestRecord:
    owner_id: UUID
    request_id: UUID
    fingerprint: str
    operation_input: dict
    result: dict | None = None
    http_status: int | None = None


class UnitOfWork(Protocol):
    def transaction(self, *, read_only: bool = False) -> ContextManager[Transaction]: ...

    def savepoint(self, transaction: Transaction) -> ContextManager[None]:
        """Roll back business writes while retaining the outer request reservation."""
        ...


class RequestStore(Protocol):
    def begin(self, owner_id: UUID, request_id: UUID, operation_input: dict,
              transaction: Transaction) -> RequestRecord:
        """Reserve key or return existing record, even for another operation.

        Raise IDEMPOTENCY_CONFLICT for a different fingerprint. A committed
        incomplete record must raise REQUEST_IN_PROGRESS/409, not grant execution.
        Return a new incomplete record only for the transaction that reserved it.
        """
        ...

    def save(self, record: RequestRecord, transaction: Transaction) -> None: ...


class PhotoReadPort(Protocol):
    def require_available(self, owner_id: UUID, photo_ids: Sequence[UUID],
                          transaction: Transaction) -> None:
        """Require ACTIVE photos of owner; analysis status is irrelevant.

        Missing, foreign and deleting photos all raise PHOTO_UNAVAILABLE/404.
        """
        ...


class AlbumRepository(Protocol):
    def name_exists(self, owner_id: UUID, name: str, transaction: Transaction) -> bool: ...

    def insert(self, album: Album, transaction: Transaction) -> None: ...

    def add_photo(self, owner_id: UUID, album_id: UUID, photo_id: UUID,
                  added_at: datetime, transaction: Transaction) -> bool:
        """Trả True nếu tạo liên kết mới, False nếu ảnh đã có trong album (giữ addedAt cũ).

        Album không thuộc owner raise ALBUM_NOT_FOUND/404.
        """
        ...

    def lock_album(self, owner_id: UUID, album_id: UUID, transaction: Transaction) -> bool:
        """Khóa album của owner tới commit để thêm/gỡ ảnh không chạy xen với xóa album.

        Trả False khi album không tồn tại, đã bị xóa hoặc thuộc owner khác.
        """
        ...

    def rename(self, owner_id: UUID, album_id: UUID, name: str, transaction: Transaction) -> bool:
        """Chỉ đổi tên; trả False nếu không thấy album của owner.

        Tên trùng album khác của owner raise ALBUM_NAME_EXISTS/409, kể cả khi
        hai yêu cầu chạy đồng thời (ràng buộc duy nhất là căn cứ cuối).
        """
        ...

    def delete(self, owner_id: UUID, album_id: UUID, transaction: Transaction) -> bool:
        """Xóa album và mọi liên kết album_photos; không chạm ảnh gốc hay dung lượng."""
        ...

    def remove_photo(self, owner_id: UUID, album_id: UUID, photo_id: UUID,
                     transaction: Transaction) -> bool:
        """Gỡ đúng một liên kết; trả False nếu ảnh không có trong album của owner."""
        ...

    def get(self, owner_id: UUID, album_id: UUID,
            transaction: Transaction) -> AlbumSummary | None: ...

    def list(self, owner_id: UUID, offset: int, limit: int,
             transaction: Transaction) -> list[AlbumSummary]: ...

    def photo_ids(self, owner_id: UUID, album_id: UUID, offset: int, limit: int,
                  transaction: Transaction) -> list[UUID]: ...

