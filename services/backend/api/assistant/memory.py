"""Transactional fakes only. Use one shared UoW with AlbumService in tests."""
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass, field
from threading import RLock
from uuid import UUID

from api.albums.memory import MemoryState, MemoryUnitOfWork, MemoryRequestStore
from .domain import AssistantError


@dataclass
class AssistantMemoryState(MemoryState):
    conversations: dict = field(default_factory=dict)
    proposals: dict = field(default_factory=dict)
    proposal_items: dict = field(default_factory=dict)
    official_requests: dict = field(default_factory=dict)


class AssistantMemoryUnitOfWork(MemoryUnitOfWork):
    def __init__(self):
        super().__init__()
        self.state = AssistantMemoryState()

    @contextmanager
    def savepoint(self, transaction):
        before = deepcopy(transaction.__dict__)
        try:
            yield
        except Exception:
            transaction.__dict__.clear()
            transaction.__dict__.update(before)
            raise


class MemoryAssistantRequestStore(MemoryRequestStore):
    def __init__(self):
        self._locks = {}
        self._guard = RLock()

    @contextmanager
    def proposal_lock(self, owner_id, proposal_id, version):
        with self._guard:
            lock = self._locks.setdefault((owner_id, proposal_id, version), RLock())
        with lock:
            yield

    def get(self, owner_id, request_id, transaction):
        return deepcopy(transaction.requests.get((owner_id, request_id)))

    def pending_turns(self, owner_id, conversation_id, transaction):
        return [deepcopy(r) for r in transaction.requests.values()
                if r.owner_id == owner_id and r.result and r.result.get("turn")
                and r.result["turn"]["conversationId"] == str(conversation_id)]

    def find_checkpoints(self, owner_id, conversation_id, text, transaction, *, limit=8):
        from .harness_memory import checkpoint_from_turn
        from .language import fold, search_terms
        terms = search_terms(text)
        found = []
        for (owner, request_id), record in transaction.requests.items():
            turn = (record.result or {}).get("turn")
            if owner != owner_id or not turn or turn.get("conversationId") != str(conversation_id):
                continue
            if turn["response"]["reply"]["kind"] not in {"SEARCH_RESULT", "PROPOSAL"} or not turn["response"]["photoIds"]:
                continue
            item = checkpoint_from_turn(request_id, turn)
            if not terms or set(terms) & set(search_terms(item.search_text())):
                found.append(item)
        earliest = "ban dau" in fold(text) or "dau tien" in fold(text)
        return sorted(found, key=lambda item: item.sequence, reverse=not earliest)[:limit]

    def find_proposal(self, owner_id, proposal_id, version, transaction):
        request_id = transaction.official_requests.get((owner_id, proposal_id, version))
        return self.get(owner_id, request_id, transaction) if request_id else None

    def bind_proposal(self, record, transaction):
        p = record.operation_input["proposal"]
        key = record.owner_id, UUID(p["id"]), p["version"]
        previous = transaction.official_requests.setdefault(key, record.request_id)
        if previous != record.request_id:
            raise AssistantError("IDEMPOTENCY_CONFLICT", "Phiên bản đã có yêu cầu chính thức.", 409)

    def update_execution(self, record, transaction):
        current = self.get(record.owner_id, record.request_id, transaction)
        if current is None or current.operation_input != record.operation_input or current.fingerprint != record.fingerprint:
            raise AssistantError("IDEMPOTENCY_CONFLICT", "Đầu vào yêu cầu đã thay đổi.", 409)
        before, after = current.result["execution"], record.result["execution"]
        if before["resultRef"] is not None and before["resultRef"] != after["resultRef"]:
            raise AssistantError("IDEMPOTENCY_CONFLICT", "Không được đổi album kết quả.", 409)
        for old, new in zip(before["items"], after["items"], strict=True):
            if old["status"] in {"SUCCEEDED", "UNAVAILABLE"} and old != new:
                raise AssistantError("IDEMPOTENCY_CONFLICT", "Không được đổi mục đã hoàn tất.", 409)
        transaction.requests[record.owner_id, record.request_id] = deepcopy(record)


class MemoryConversationRepository:
    def get(self, owner_id, conversation_id, transaction, *, lock=False, message_limit=None, message_page=None):
        conversation = transaction.conversations.get(conversation_id)
        if conversation is None or conversation.owner_id != owner_id or conversation.deleted_at:
            return None
        result = deepcopy(conversation)
        if message_limit is not None:
            result.message_count = len(result.messages)
            result.messages = result.messages[-message_limit:]
        elif message_page is not None:
            result.message_count = len(result.messages)
            result.messages = result.messages[(message_page-1)*30:message_page*30]
        return result

    def insert(self, conversation, transaction):
        if conversation.conversation_id in transaction.conversations:
            raise AssistantError("CONVERSATION_EXISTS", "Hội thoại đã tồn tại.", 409)
        transaction.conversations[conversation.conversation_id] = deepcopy(conversation)

    def append_turn(self, owner_id, conversation_id, turn, transaction):
        conversation = self.get(owner_id, conversation_id, transaction, lock=True)
        if conversation is None:
            raise AssistantError("CONVERSATION_NOT_FOUND", "Không tìm thấy hội thoại.", 404)
        conversation.append(turn)
        transaction.conversations[conversation_id] = conversation

    def update_state(self, conversation, transaction):
        current = self.get(conversation.owner_id, conversation.conversation_id, transaction, lock=True)
        if current is None or current.state_version != conversation.state_version:
            raise AssistantError("CONVERSATION_CHANGED", "Hội thoại đã thay đổi.", 409)
        value = deepcopy(conversation)
        if value.message_count is not None:
            value.messages = deepcopy(current.messages)
            value.message_count = None
        value.state_version += 1
        transaction.conversations[value.conversation_id] = value


class MemoryProposalRepository:
    def get(self, owner_id, proposal_id, transaction, *, lock=False):
        p = transaction.proposals.get(proposal_id)
        return deepcopy(p) if p is not None and p.owner_id == owner_id else None

    def put(self, proposal, transaction):
        key = proposal.proposal_id, proposal.version
        previous = transaction.proposal_items.get(key)
        if previous is not None and previous != proposal.photo_ids:
            raise AssistantError("PROPOSAL_VERSION_CONFLICT", "Mục của phiên bản cũ bất biến.", 409)
        transaction.proposal_items[key] = proposal.photo_ids
        transaction.proposals[proposal.proposal_id] = deepcopy(proposal)

    def pending(self, owner_id, conversation_id, transaction):
        return [deepcopy(p) for p in transaction.proposals.values()
                if p.owner_id == owner_id and p.conversation_id == conversation_id and p.status == "PENDING"]
