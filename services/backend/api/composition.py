"""Dựng service và router của thư viện, tìm kiếm, album, trợ lý trên nền chung."""

from dataclasses import dataclass, field
from typing import Annotated, Any

import httpx
from fastapi import APIRouter, Depends

from api.adapters import (
    AgentSearch,
    EstimatedTokenCounter,
    PoolHandle,
    ProvinceAwareParser,
    ProvinceCatalog,
    SearchRequests,
    SharedTurnLimiter,
    UnconfiguredLlm,
    UnconfiguredStorage,
    search_connect,
    translator,
)
from api.albums.domain import AlbumError
from api.albums.ports import CurrentUser, RequestRecord
from api.albums.postgres import PostgresAlbumRepository
from api.albums.router import AlbumDependencies
from api.albums.router import create_router as albums_router
from api.albums.service import AlbumService
from api.assistant.context import ContextBuilder, LlmIntentParser
from api.assistant.postgres import PostgresConversationRepository, PostgresProposalRepository
from api.assistant.proposal_service import ProposalService
from api.assistant.request_store import PostgresAssistantRequestStore
from api.assistant.router import AssistantDependencies
from api.assistant.router import create_router as assistant_router
from api.assistant.service import AgentService
from api.assistant.tools import ToolGateway
from api.core.config import Settings
from api.core.dependencies import CurrentIdentity, current_identity
from api.core.request_store import PostgresRequestStore
from api.core.security import Identity
from api.core.uow import PostgresUnitOfWork
from api.integrations.llm.gateway import LlmSettings, OpenAIResponsesGateway
from api.library.router import LibraryDeps
from api.library.router import create_router as library_router
from api.library.service import LibraryConfig, LibraryService, PostgresPhotoAccess
from api.library.storage import SupabaseStorageGateway
from api.search.model_client import ModelServiceClient
from api.search.routes import create_router as search_router
from api.search.service import AccountBudget, SearchService


@dataclass
class Gateways:
    """Dịch vụ ngoài. None: dựng từ Settings. Test và stack cục bộ truyền bản thử vào đây."""

    storage: Any = None
    llm: Any = None
    model: Any = None
    run_cleanup: bool | None = None


@dataclass
class Modules:
    routers: tuple[APIRouter, ...]
    closers: list = field(default_factory=list)

    def close(self):
        for close in self.closers:
            close()


def current_owner(identity: CurrentIdentity):
    return identity.owner_id


def current_user(identity: Annotated[Identity, Depends(current_identity)]) -> CurrentUser:
    return CurrentUser(identity.owner_id)


def _storage(settings: Settings):
    if not settings.supabase_url or settings.supabase_service_role_key is None:
        return None
    return SupabaseStorageGateway(
        settings.supabase_url,
        settings.supabase_service_role_key.get_secret_value(),
        settings.storage_bucket,
    )


def _llm(settings: Settings, provinces: ProvinceCatalog):
    if settings.openai_api_key is None:
        return UnconfiguredLlm()
    return OpenAIResponsesGateway(
        LlmSettings(
            api_key=settings.openai_api_key.get_secret_value(),
            model=settings.llm_model,
            translation_model=settings.translation_model,
            reasoning_effort=settings.llm_reasoning_effort,
            translation_reasoning_effort=settings.translation_reasoning_effort,
            timeout_seconds=settings.llm_timeout_seconds,
            input_token_budget=settings.llm_input_token_budget,
            max_output_tokens=settings.llm_max_output_tokens,
        ),
        provinces=provinces.items,
    )


def build_modules(settings: Settings, pool: PoolHandle, gateways: Gateways | None = None) -> Modules:
    gateways = gateways or Gateways()
    closers = []
    uow = PostgresUnitOfWork(pool)
    provinces = ProvinceCatalog()

    storage = gateways.storage or _storage(settings)
    run_cleanup = storage is not None if gateways.run_cleanup is None else gateways.run_cleanup
    library = LibraryService(
        uow,
        storage or UnconfiguredStorage(),
        LibraryConfig(
            upload_max_file_bytes=settings.upload_max_file_bytes,
            signed_url_ttl_seconds=settings.signed_url_ttl_seconds,
            max_image_pixels=settings.worker_max_image_pixels,
        ),
    )
    photos = PostgresPhotoAccess(
        lambda: AlbumError("PHOTO_UNAVAILABLE", "Ảnh không còn khả dụng.", 404), library
    )

    llm = gateways.llm
    if llm is None:
        llm = _llm(settings, provinces)
        closers.append(llm.close)
    model = gateways.model
    if model is None:
        http = httpx.Client(
            base_url=settings.model_service_url, timeout=settings.model_timeout_seconds
        )
        closers.append(http.close)
        model = ModelServiceClient(http, settings.model_revision)

    budget = AccountBudget()
    search = SearchService(
        search_connect(pool), SearchRequests(uow, budget), translator(llm), model, budget
    )

    albums = AlbumService(
        PostgresAlbumRepository(), photos, PostgresRequestStore(RequestRecord), uow
    )
    requests = PostgresAssistantRequestStore(pool)
    conversations = PostgresConversationRepository(photos)
    tools = ToolGateway(AgentSearch(search))
    proposals = ProposalService(
        PostgresProposalRepository(), conversations, requests, uow, albums, photos, tools
    )
    agent = AgentService(
        conversations,
        requests,
        uow,
        ProvinceAwareParser(LlmIntentParser(llm), provinces),
        ContextBuilder(
            EstimatedTokenCounter(),
            max_tokens=settings.agent_context_max_tokens,
            max_messages=settings.agent_context_max_messages,
        ),
        tools,
        SharedTurnLimiter(budget),
        photos,
        provinces,
        proposals=proposals,
    )
    return Modules(
        (
            library_router(LibraryDeps(library, current_owner, run_cleanup)),
            search_router(search, current_owner),
            albums_router(AlbumDependencies(albums, current_user)),
            assistant_router(AssistantDependencies(agent, current_user)),
        ),
        closers,
    )
