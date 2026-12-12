from uuid import UUID
from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from . import store
from .types import Failure, Page, Record, SearchInput


def install_handlers(app):
    @app.exception_handler(Failure)
    async def failure(request, exc):
        headers = {"Retry-After": str(exc.retry_after)} if exc.retry_after else {}
        return JSONResponse(
            dict(code=exc.code, message=str(exc), retryable=exc.retryable),
            status_code=exc.status,
            headers=headers,
        )

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc):
        return await failure(request, Failure("INVALID_INPUT", "Kiểm tra điều kiện và mã yêu cầu."))


def create_router(service, authenticated_owner):
    router = APIRouter(prefix="/searches", tags=["search"])

    @router.post("", response_model=Page, operation_id="searchPhotos")
    def search(body: SearchInput, owner: UUID = Depends(authenticated_owner)):
        return service.direct(owner, body)

    @router.get("", response_model=list[Record], operation_id="listSearchHistory")
    def history(owner: UUID = Depends(authenticated_owner)):
        with service.connect() as db:
            return store.history(db, owner)

    @router.get("/{searchId}", response_model=Page, operation_id="readSearchPage")
    def page(
        searchId: UUID, offset: int = Query(0, ge=0, le=100), owner: UUID = Depends(authenticated_owner)
    ):
        with service.connect() as db:
            return store.page(db, owner, searchId, offset)

    @router.delete("/{searchId}", operation_id="deleteSearchRecord")
    def delete(searchId: UUID, owner: UUID = Depends(authenticated_owner)):
        with service.connect() as db:
            row = db.execute(
                "DELETE FROM search_records WHERE owner_id=%s AND search_id=%s RETURNING search_id",
                (owner, searchId),
            ).fetchone()
            if row is None:
                raise Failure("NOT_FOUND", "Không tìm thấy lượt tìm kiếm.", 404)
        return {"searchId": searchId}

    return router
