"""All adapters in one operation must use the same transaction.

For PostgreSQL, transaction is a psycopg Connection. RequestStore.begin must
reserve and serialize (owner, requestId), including an absent key, until commit.
PhotoReadPort must protect checked photos against concurrent deletion until that
commit. These guarantees belong to the adapters, not an API process local lock.
"""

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
                  added_at: datetime, transaction: Transaction) -> None: ...

    def get(self, owner_id: UUID, album_id: UUID,
            transaction: Transaction) -> AlbumSummary | None: ...

    def list(self, owner_id: UUID, offset: int, limit: int,
             transaction: Transaction) -> list[AlbumSummary]: ...

    def photo_ids(self, owner_id: UUID, album_id: UUID, offset: int, limit: int,
                  transaction: Transaction) -> list[UUID]: ...

