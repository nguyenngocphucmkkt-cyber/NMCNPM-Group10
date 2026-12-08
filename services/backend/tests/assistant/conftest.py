from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

import pytest

from api.albums.domain import AlbumError
from api.assistant.context import ContextBuilder
from api.assistant.memory import AssistantMemoryUnitOfWork, MemoryAssistantRequestStore, MemoryConversationRepository
from api.assistant.ports import SearchResult
from api.assistant.service import AgentService
from api.assistant.tools import ToolGateway
from api.albums.memory import MemoryAlbumRepository
from api.albums.service import AlbumService
from api.assistant.memory import MemoryProposalRepository
from api.assistant.proposal_service import ProposalService
from api.integrations.llm.models import ParsedIntent


OWNER_A, OWNER_B = uuid4(), uuid4()
PHOTO_A, PHOTO_A2, PHOTO_B = uuid4(), uuid4(), uuid4()


def intent(task="SEARCH", changes=None, missing=(), references=(), name=None, out=False):
    return ParsedIntent.model_validate({"task": task, "criteriaChanges": [
        {"field": k, "value": v} for k, v in (changes or {}).items()],
        "references": list(references), "missingInfo": list(missing),
        "outOfScope": out, "albumName": name})


class Parser:
    def __init__(self):
        self.values = deque()
        self.contexts = []

    def parse(self, context):
        self.contexts.append(context)
        value = self.values.popleft()
        if isinstance(value, Exception):
            raise value
        return value


class Photos:
    def __init__(self):
        self.owners = {PHOTO_A: OWNER_A, PHOTO_A2: OWNER_A, PHOTO_B: OWNER_B}

    def available_ids(self, owner_id, ids, transaction):
        return {p for p in ids if self.owners.get(p) == owner_id}

    def require_available(self, owner_id, ids, transaction):
        if len(self.available_ids(owner_id, ids, transaction)) != len(set(ids)):
            raise AlbumError("PHOTO_UNAVAILABLE", "Ảnh không khả dụng.", 404)


@dataclass
class Limiter:
    acquisitions: list = field(default_factory=list)
    releases: list = field(default_factory=list)

    def ensure_idle(self, owner):
        pass

    def acquire(self, owner):
        permit = (owner, uuid4())
        self.acquisitions.append(permit)
        return permit

    def release(self, permit):
        self.releases.append(permit)


class Validator:
    def validate(self, criteria):
        if criteria.get("provinceCode") not in {None, "01", "79"}:
            raise ValueError("Unknown province")


class Counter:
    def count(self, text):
        # Deterministic test tokenizer. Production must inject the LLM tokenizer.
        return len(text)


class Search:
    def __init__(self):
        self.calls = []
        self.result = SearchResult("COMPLETE", (PHOTO_A, PHOTO_A2))

    def search(self, owner, criteria, *, origin, permit):
        self.calls.append((owner, criteria, origin, permit))
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


@pytest.fixture
def rig():
    uow, requests, repo = AssistantMemoryUnitOfWork(), MemoryAssistantRequestStore(), MemoryConversationRepository()
    parser, photos, limiter, search = Parser(), Photos(), Limiter(), Search()
    service = AgentService(repo, requests, uow, parser, ContextBuilder(Counter()), ToolGateway(search),
                           limiter, photos, Validator(), clock=lambda: datetime(2026, 12, 2, tzinfo=timezone.utc))
    album_repo = MemoryAlbumRepository()
    albums = AlbumService(album_repo, photos, requests, uow, clock=service.clock)
    proposals = ProposalService(MemoryProposalRepository(), repo, requests, uow, albums, photos,
                                service.tools, clock=service.clock)
    service.proposals = proposals
    created = service.create_conversation(OWNER_A, uuid4())
    from uuid import UUID
    return SimpleNamespace(uow=uow, requests=requests, repo=repo, parser=parser, photos=photos,
                           limiter=limiter, search=search, service=service,
                           proposals=proposals, albums=albums, album_repo=album_repo,
                           conversation=UUID(created["conversationId"]))


@pytest.fixture
def client(rig):
    from fastapi import FastAPI, Header
    from fastapi.testclient import TestClient
    from api.albums.ports import CurrentUser
    from api.assistant.router import AssistantDependencies, create_router

    def identity(x_actor: str = Header("A")):
        if x_actor not in {"A", "B"}:
            raise AlbumError("SESSION_INVALID", "Phiên không hợp lệ.", 401)
        return CurrentUser(OWNER_A if x_actor == "A" else OWNER_B)

    app = FastAPI()
    app.include_router(create_router(AssistantDependencies(rig.service, identity)), prefix="/v1")
    with TestClient(app) as value:
        yield value
