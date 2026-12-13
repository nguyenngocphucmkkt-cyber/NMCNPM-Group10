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
    def ensure_idle(self, owner_id: UUID) -> None:
        """Từ chối sớm (429) khi tài khoản đang có lượt chạy, trước khi chờ khóa DB."""
        ...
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
    def get(self, owner_id, conversation_id, transaction, *, lock=False, message_limit=None, message_page=None) -> Conversation | None: ...
    def insert(self, conversation: Conversation, transaction) -> None: ...
    def append_turn(self, owner_id, conversation_id, turn, transaction) -> None: ...

    def update_state(self, conversation: Conversation, transaction) -> None:
        """CAS state_version; preserve message snapshots and displayed results.

        Lưu cả trường nội bộ focus_search_status/awaiting_conditions cùng state.
        """
        ...


class AssistantRequestStore(RequestStore, Protocol):
    def find_checkpoints(self, owner_id, conversation_id, text, transaction, *, limit=8) -> list:
        """Bounded lookup of durable result metadata within one owned conversation."""
        ...
    def get(self, owner_id, request_id, transaction) -> RequestRecord | None: ...
    def pending_turns(self, owner_id, conversation_id, transaction) -> list[RequestRecord]:
        """Return durable turn snapshots; repository append is idempotent."""
        ...


class ProposalPort(Protocol):
    def cancel_pending(self, owner_id, conversation_id, transaction) -> None: ...
    def supersede(self, owner_id, conversation_id, transaction) -> None: ...
    def current_pending(self, owner_id, proposal_id, transaction):
        """Đề xuất PENDING còn hạn hoặc None; bản quá hạn được ghi EXPIRED cùng giao dịch."""
        ...
    def album_available(self, owner_id, album_id, transaction) -> bool: ...
    def prepare(self, owner_id, conversation, state, intent, accept_partial,
                permit, transaction, *, focus_status=None) -> tuple[dict, list[UUID]]:
        """focus_status: trạng thái tìm đã tạo focusPhotoIds (Conversation.focus_search_status)."""
        ...


class ProposalRepository(Protocol):
    def get(self, owner_id, proposal_id, transaction, *, lock=False): ...
    def put(self, proposal, transaction) -> None:
        """Persist current version; append immutable ordered version items."""
        ...
    def pending(self, owner_id, conversation_id, transaction) -> list: ...


class ExecutionRequestStore(AssistantRequestStore, Protocol):
    def proposal_lock(self, owner_id, proposal_id, version):
        """Context manager, cross-process lock spanning unit transactions.

        Shared by confirm/retry. A PostgreSQL adapter may use a session advisory
        lock on a dedicated pooled connection; release on every exit. It must
        not wrap the business unit transactions in one outer transaction.
        """
        ...
    def find_proposal(self, owner_id, proposal_id, version, transaction): ...
    def bind_proposal(self, record, transaction) -> None: ...
    def update_execution(self, record, transaction) -> None:
        """Lock original request; immutable input/hash/resultRef and successful items."""
        ...
