"""Fixture trợ lý; dữ liệu và adapter dùng chung nằm trong helpers.py."""

from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

import pytest
from services.backend.tests.assistant.helpers import (
    OWNER_A,
    OWNER_B,
    Counter,
    Limiter,
    Parser,
    Photos,
    Search,
    Validator,
)

from api.albums.domain import AlbumError
from api.albums.memory import MemoryAlbumRepository
from api.albums.service import AlbumService
from api.assistant.context import ContextBuilder
from api.assistant.memory import (
    AssistantMemoryUnitOfWork,
    MemoryAssistantRequestStore,
    MemoryConversationRepository,
    MemoryProposalRepository,
)
from api.assistant.proposal_service import ProposalService
from api.assistant.service import AgentService
from api.assistant.tools import ToolGateway


@pytest.fixture
def rig():
    uow, requests, repo = (
        AssistantMemoryUnitOfWork(),
        MemoryAssistantRequestStore(),
        MemoryConversationRepository(),
    )
    parser, photos, limiter, search = Parser(), Photos(), Limiter(), Search()
    service = AgentService(
        repo,
        requests,
        uow,
        parser,
        ContextBuilder(Counter()),
        ToolGateway(search),
        limiter,
        photos,
        Validator(),
        clock=lambda: datetime(2026, 12, 2, tzinfo=UTC),
    )
    album_repo = MemoryAlbumRepository()
    albums = AlbumService(album_repo, photos, requests, uow, clock=service.clock)
    proposals = ProposalService(
        MemoryProposalRepository(),
        repo,
        requests,
        uow,
        albums,
        photos,
        service.tools,
        clock=service.clock,
    )
    service.proposals = proposals
    created = service.create_conversation(OWNER_A, uuid4())
    from uuid import UUID

    return SimpleNamespace(
        uow=uow,
        requests=requests,
        repo=repo,
        parser=parser,
        photos=photos,
        limiter=limiter,
        search=search,
        service=service,
        proposals=proposals,
        albums=albums,
        album_repo=album_repo,
        conversation=UUID(created["conversationId"]),
    )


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
