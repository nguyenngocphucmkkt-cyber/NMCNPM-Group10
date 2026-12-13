"""Versioned proposals. No business write occurs while preparing or editing."""
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from api.albums.domain import normalize_name, validate_name
from .domain import AssistantError


def selection(photo_ids, *, allow_empty=False):
    ids = tuple(UUID(str(value)) for value in photo_ids)
    if not ids and not allow_empty:
        # assistant.yaml editProposal: EMPTY_SELECTION là 400, giữ phiên bản đang chờ.
        raise AssistantError("EMPTY_SELECTION", "Chọn thêm ảnh hoặc tạo đề xuất album rỗng mới.", 400)
    if len(ids) > 100 or len(ids) != len(set(ids)):
        raise AssistantError("INVALID_PHOTO_SELECTION", "Cần tối đa 100 ảnh không lặp.", 422)
    return ids


@dataclass
class CreateAlbumProposal:
    proposal_id: UUID
    owner_id: UUID
    conversation_id: UUID | None
    album_name: str
    photo_ids: tuple[UUID, ...]
    created_at: datetime
    updated_at: datetime
    expires_at: datetime
    version: int = 1
    status: str = "PENDING"
    based_on_partial_search: bool = False
    action_type: str = "CREATE_ALBUM"

    def check_pending(self, version, now):
        if self.version != version:
            raise AssistantError("PROPOSAL_VERSION_CONFLICT", "Đề xuất đã đổi phiên bản; hãy duyệt lại.", 409)
        if self.status != "PENDING":
            raise AssistantError("PROPOSAL_NOT_PENDING", "Đề xuất không còn chờ xác nhận.", 409)
        if now >= self.expires_at:
            raise AssistantError("PROPOSAL_EXPIRED", "Đề xuất đã hết hạn.", 409)

    def edit(self, name, photo_ids, now, ttl):
        name = normalize_name(name)
        validate_name(name)
        ids = selection(photo_ids)
        self.album_name, self.photo_ids = name, ids
        self.version += 1
        self.updated_at, self.expires_at = now, now + ttl

    def parameters(self):
        return {"album_name": self.album_name, "based_on_partial_search": self.based_on_partial_search}

    def operation(self):
        return {"action_type": self.action_type, "parameters": self.parameters(),
                "targets": [{"target_type": "photo", "target_id_history": str(p)} for p in self.photo_ids],
                "proposal": {"id": str(self.proposal_id), "version": self.version}}

    def as_dict(self):
        return {"proposalId": str(self.proposal_id),
                "conversationId": str(self.conversation_id) if self.conversation_id else None,
                "version": self.version, "actionType": self.action_type, "albumName": self.album_name,
                "photoIds": [str(p) for p in self.photo_ids], "basedOnPartialSearch": self.based_on_partial_search,
                "status": self.status, "createdAt": self.created_at.isoformat(),
                "updatedAt": self.updated_at.isoformat(), "expiresAt": self.expires_at.isoformat()}
