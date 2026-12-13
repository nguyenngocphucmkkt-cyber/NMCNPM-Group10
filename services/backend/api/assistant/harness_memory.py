"""Bounded, structured conversation memory; never stores execution authority."""
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from api.integrations.llm.models import CriteriaContext
from .language import fold, search_terms


def checkpoint_from_turn(request_id, turn):
    reply = turn["response"]
    state = reply["state"]
    proposal = reply.get("proposal") or {}
    return Checkpoint(sequence=reply["reply"]["sequenceNo"], request_id=request_id,
                      task=state["currentTask"], criteria=state.get("criteria"),
                      album_name=proposal.get("albumName"), result_count=len(reply["photoIds"]),
                      search_status=reply.get("searchStatus") or ("PARTIAL" if proposal.get("basedOnPartialSearch") else "COMPLETE"))


class UndoFrame(BaseModel):
    state: dict
    album_name: str | None = None
    focus_status: str | None = None


class Checkpoint(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sequence: int = Field(ge=1)
    request_id: UUID
    task: str
    criteria: CriteriaContext | None = None
    album_name: str | None = None
    result_count: int = Field(ge=0, le=100)
    search_status: str | None = None

    def search_text(self):
        return " ".join(str(value) for value in (
            self.album_name, *(self.criteria.model_dump().values() if self.criteria else [])))

    def context(self):
        # Sequence is a lookup handle; request/owner/photo IDs stay on the server.
        return {"sequence": self.sequence, "task": self.task,
                "criteria": self.criteria.model_dump() if self.criteria else None,
                "albumName": self.album_name, "resultCount": self.result_count,
                "searchStatus": self.search_status}


class HarnessMemory(BaseModel):
    model_config = ConfigDict(extra="forbid")
    album_name: str | None = Field(default=None, max_length=255)
    checkpoints: list[Checkpoint] = Field(default_factory=list, max_length=8)
    undo: list[UndoFrame] = Field(default_factory=list, max_length=5)
    pending_intent: dict | None = None

    def push_undo(self, conversation):
        frame = UndoFrame(state=conversation.state.model_dump(mode="json"),
                          album_name=conversation.memory.album_name, focus_status=conversation.focus_search_status)
        self.undo = [*self.undo, frame][-5:]

    def remember(self, *, sequence, request_id, state, result_count, search_status):
        # Keep distinct result checkpoints, rather than repeated assistant prose.
        checkpoint = Checkpoint(sequence=sequence, request_id=request_id, task=state.currentTask,
                                criteria=state.criteria, album_name=self.album_name,
                                result_count=result_count, search_status=search_status)
        self.checkpoints = [*self.checkpoints, checkpoint][-8:]

    def retrieve(self, text, *, limit=3):
        terms = set(search_terms(text))
        def score(item):
            return len(terms & set(search_terms(item.search_text())))
        selected = sorted(self.checkpoints, key=lambda item: (score(item), item.sequence), reverse=True)[:limit]
        return [item.context() for item in sorted(selected, key=lambda item: item.sequence)]

    def with_candidates(self, candidates, text):
        merged = {item.sequence: item for item in [*self.checkpoints, *candidates]}
        terms = set(search_terms(text))
        def rank(item):
            return len(terms & set(search_terms(item.search_text()))), item.sequence
        result = self.model_copy(deep=True)
        result.checkpoints = sorted(merged.values(), key=rank, reverse=True)[:8]
        return result

    def ambiguous(self, text):
        value = fold(text)
        if any(anchor in value for anchor in ("ban dau", "dau tien", "gan nhat", "vua roi", "lan cuoi")):
            return False
        terms = set(search_terms(text))
        scored = [(len(terms & set(search_terms(item.search_text()))), item) for item in self.checkpoints]
        best = max((score for score, _ in scored), default=0)
        matching = [item for score, item in scored if score == best]
        # Repeated snapshots of the same filters are equivalent; different filters need a choice.
        return len({str(item.criteria.model_dump() if item.criteria else None) for item in matching}) > 1
