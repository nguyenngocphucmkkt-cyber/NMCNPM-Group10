"""Kiểm vòng đời router dọn Storage bằng FastAPI thật; không cần DB hay Storage.

Service/scheduler là fake chỉ để quan sát startup/shutdown. Không chứng minh SQL dọn tệp.
"""

from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.library.router import LibraryDeps, create_router


class ObservedService:
    def __init__(self, events):
        self.events = events

    def start_cleanup(self):
        self.events.append("cleanup.start")
        return self

    def stop(self):
        self.events.append("cleanup.stop")


def test_cleanup_router_lifespan_runs_with_parent_lifespan():
    events = []

    @asynccontextmanager
    async def parent(_app):
        events.append("app.start")
        yield
        events.append("app.stop")

    app = FastAPI(lifespan=parent)
    service = ObservedService(events)
    app.include_router(create_router(LibraryDeps(service=service, current_owner=uuid4)))
    with TestClient(app):
        assert events == ["app.start", "cleanup.start"]
    assert events == ["app.start", "cleanup.start", "cleanup.stop", "app.stop"]


def test_cleanup_can_be_disabled_for_isolated_tests():
    events = []
    app = FastAPI()
    app.include_router(
        create_router(LibraryDeps(service=ObservedService(events), current_owner=uuid4, run_cleanup=False))
    )
    with TestClient(app):
        assert events == []
    assert events == []
