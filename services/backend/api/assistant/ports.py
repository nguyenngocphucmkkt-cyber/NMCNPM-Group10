"""Ports provided by other owners. All persistence uses the supplied transaction.

Request locks precede conversation locks. Never silently fall back to an empty
state when a read fails. pending_turns is recovered before accepting a new turn.
"""
from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from api.albums.ports import CurrentUser, PhotoReadPort, RequestRecord, RequestStore, UnitOfWork
from api.integrations.llm.models import IntentContext, ParsedIntent
from .domain import Conversation


class IntentParser(Protocol):
    def parse(self, context: IntentContext) -> ParsedIntent: ...


class TokenCounter(Protocol):
    def count(self, text: str) -> int: ...


class CriteriaValidator(Protocol):
    def validate(self, criteria: dict) -> None:
        """Validate supported province catalog and U016 business rules."""
        ...


class RateLimiter(Protocol):
    def acquire(self, owner_id: UUID): ...
    def release(self, permit) -> None: ...


@dataclass(frozen=True)
class SearchResult:
    status: str
    photo_ids: tuple[UUID, ...] = ()
    incomplete_sources: tuple[str, ...] = ()


class SearchPort(Protocol):
    def search(self, owner_id: UUID, criteria: dict, *, origin: str, permit) -> SearchResult:
        """AGENT uses the existing permit and never writes direct-search history."""
        ...


class PhotoAccessPort(PhotoReadPort, Protocol):
    def available_ids(self, owner_id: UUID, photo_ids, transaction) -> set[UUID]: ...


class ConversationRepository(Protocol):
    def get(self, owner_id, conversation_id, transaction, *, lock=False) -> Conversation | None: ...
    def insert(self, conversation: Conversation, transaction) -> None: ...
    def append_turn(self, owner_id, conversation_id, turn, transaction) -> None: ...


class AssistantRequestStore(RequestStore, Protocol):
    def get(self, owner_id, request_id, transaction) -> RequestRecord | None: ...
    def pending_turns(self, owner_id, conversation_id, transaction) -> list[RequestRecord]:
        """Return durable turn snapshots; repository append is idempotent."""
        ...


class ProposalPort(Protocol):
    def supersede(self, owner_id, conversation_id, transaction) -> None: ...
    def prepare(self, owner_id, conversation, state, intent, accept_partial,
                permit, transaction) -> tuple[dict, list[UUID]]: ...
