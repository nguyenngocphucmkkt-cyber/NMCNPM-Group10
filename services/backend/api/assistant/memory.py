"""Transactional fakes only. Use one shared UoW with AlbumService in tests."""
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass, field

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
    def get(self, owner_id, request_id, transaction):
        return deepcopy(transaction.requests.get((owner_id, request_id)))

    def pending_turns(self, owner_id, conversation_id, transaction):
        return [deepcopy(r) for r in transaction.requests.values()
                if r.owner_id == owner_id and r.result and r.result.get("turn")
                and r.result["turn"]["conversationId"] == str(conversation_id)]


class MemoryConversationRepository:
    def get(self, owner_id, conversation_id, transaction, *, lock=False):
        conversation = transaction.conversations.get(conversation_id)
        if conversation is None or conversation.owner_id != owner_id or conversation.deleted_at:
            return None
        return deepcopy(conversation)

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
