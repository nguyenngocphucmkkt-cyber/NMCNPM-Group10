import asyncio
import json
import time
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Path, Request
from fastapi.encoders import jsonable_encoder
from starlette.concurrency import run_in_threadpool
from starlette.responses import StreamingResponse

from api.core.dependencies import CurrentIdentity, access_token
from api.core.errors import ApiError, ErrorBody
from api.core.requests import TERMINAL, get_request, request_view
from api.core.security import authenticate

router = APIRouter(
    tags=["requests"],
    responses={
        401: {"model": ErrorBody},
        404: {"model": ErrorBody},
        422: {"model": ErrorBody},
        503: {"model": ErrorBody},
    },
)


@router.get("/requests/{requestId}", operation_id="getRequest")
def request_status(
    request_id: Annotated[UUID, Path(alias="requestId")],
    request: Request,
    identity: CurrentIdentity,
):
    with request.app.state.pool.connection() as conn:
        return request_view(get_request(conn, identity.user_id, request_id))


def _snapshot(pool, token, request_id):
    with pool.connection() as conn:
        identity = authenticate(conn, token)
        return get_request(conn, identity.user_id, request_id)


@router.get("/requests/{requestId}/events", operation_id="requestEvents")
async def request_events(
    request_id: Annotated[UUID, Path(alias="requestId")],
    request: Request,
    token: Annotated[str, Depends(access_token)],
    last_event_id: Annotated[int, Header(ge=0, le=9223372036854775807)] = 0,
):
    # Authorize before headers are sent so unauthorized streams return an HTTP error.
    first = await run_in_threadpool(_snapshot, request.app.state.pool, token, request_id)

    async def events():
        cursor = last_event_id
        row = first
        last_send = time.monotonic()
        settings = request.app.state.settings
        while not await request.is_disconnected():
            if row["event_version"] > cursor:
                cursor = row["event_version"]
                event = "completed" if row["status"] in TERMINAL else "progress"
                payload = json.dumps(jsonable_encoder(request_view(row)), ensure_ascii=False)
                yield f"id: {cursor}\nevent: {event}\ndata: {payload}\n\n"
                last_send = time.monotonic()
            if row["status"] in TERMINAL:
                return
            if time.monotonic() - last_send >= settings.sse_heartbeat_seconds:
                yield ": keep-alive\n\n"
                last_send = time.monotonic()
            await asyncio.sleep(settings.sse_poll_interval_seconds)
            try:
                row = await run_in_threadpool(_snapshot, request.app.state.pool, token, request_id)
            except ApiError:
                # Status headers cannot change mid-stream. Close; GET reveals current auth status.
                return

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )
