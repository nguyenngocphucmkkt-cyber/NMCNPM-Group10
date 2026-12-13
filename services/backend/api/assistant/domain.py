from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime
import json
from uuid import UUID

from api.albums.domain import AlbumError
from api.integrations.llm.models import IntentState
from .harness_memory import HarnessMemory


AssistantError = AlbumError

# Trạng thái tìm của focusPhotoIds; FAILED không bao giờ thay focus nên không lưu.
FOCUS_SEARCH_STATUSES = {None, "COMPLETE", "PARTIAL", "EMPTY"}


def wire_state(state: IntentState) -> dict:
    value = state.model_dump(mode="json")
    if value["currentTask"] == "GET_INFO":
        value["currentTask"] = "INFO"
    return value


@dataclass
class Conversation:
    conversation_id: UUID
    owner_id: UUID
    title: str | None
    created_at: datetime
    updated_at: datetime
    state: IntentState = field(default_factory=IntentState)
    state_version: int = 0
    deleted_at: datetime | None = None
    messages: list[dict] = field(default_factory=list)
    latest_photo_ids: list[UUID] = field(default_factory=list)
    # Trường nội bộ, không thuộc ConversationState trên dây (assistant.yaml):
    # - focus_search_status: trạng thái của lượt tìm đã tạo focusPhotoIds hiện tại,
    #   dùng quyết định cần đồng ý kết quả một phần (T2 §3.2.7 bước 1).
    # - awaiting_conditions: thẻ bổ sung điều kiện đã thực sự hiển thị (§3.3.9).
    focus_search_status: str | None = None
    awaiting_conditions: bool = False
    memory: HarnessMemory = field(default_factory=HarnessMemory)
    message_count: int | None = None

    @property
    def message_total(self):
        return self.message_count if self.message_count is not None else len(self.messages)

    def as_dict(self):
        return {"conversationId": str(self.conversation_id), "title": self.title,
                "stateVersion": self.state_version, "state": wire_state(self.state),
                "createdAt": self.created_at.isoformat(), "updatedAt": self.updated_at.isoformat()}

    def append(self, turn: dict):
        request_id = turn["response"]["requestId"]
        if any(m["requestId"] == request_id for m in self.messages):
            return
        if self.deleted_at is not None or self.state_version != turn["expectedStateVersion"]:
            raise AssistantError("CONVERSATION_CHANGED", "Hội thoại đã thay đổi hoặc đã xóa.", 409)
        state = deepcopy(turn["response"]["state"])
        if state["currentTask"] == "INFO":
            state["currentTask"] = "GET_INFO"
        self.state = IntentState.model_validate_json(json.dumps(state))
        internal = turn.get("internal") or {}
        status = internal.get("focusSearchStatus")
        if status not in FOCUS_SEARCH_STATUSES:
            raise AssistantError("CONVERSATION_STATE_INVALID", "Trạng thái hội thoại không hợp lệ.", 503, True)
        self.focus_search_status = status
        self.awaiting_conditions = internal.get("awaitingConditions") is True
        if "harnessMemory" in internal:
            self.memory = HarnessMemory.model_validate(internal["harnessMemory"])
        self.messages.extend(deepcopy([turn["userMessage"], turn["response"]["reply"]]))
        if self.message_count is not None:
            self.message_count += 2
        self.state_version += 1
        self.latest_photo_ids = [UUID(p) for p in turn["response"]["photoIds"]]
        self.updated_at = datetime.fromisoformat(turn["response"]["reply"]["createdAt"])
