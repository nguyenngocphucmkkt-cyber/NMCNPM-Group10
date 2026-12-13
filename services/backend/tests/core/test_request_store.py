import hashlib
import json
from dataclasses import replace
from uuid import UUID, uuid4

import pytest

from api.core.errors import ApiError
from api.core.request_store import PostgresRequestStore
from api.core.uow import PostgresUnitOfWork

pytestmark = pytest.mark.integration
OWNER = UUID("00000000-0000-4000-8000-000000000101")
INPUT = {
    "action_type": "CREATE_ALBUM",
    "targets": [],
    "parameters": {"album_name": "Demo"},
    "proposal": None,
}


def test_album_port_compatible_fingerprint_and_immutable_cached_response(pool):
    store, uow, request_id, album_id = (
        PostgresRequestStore(),
        PostgresUnitOfWork(pool),
        uuid4(),
        uuid4(),
    )
    body = {"requestId": str(request_id), "album": {"albumId": str(album_id)}}
    with uow.transaction() as conn:
        record = store.begin(OWNER, request_id, INPUT, conn)
        expected = hashlib.sha256(
            json.dumps(INPUT, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
        ).hexdigest()
        assert record.fingerprint == expected
        store.save(replace(record, result=body, http_status=201), conn)
    with uow.transaction() as conn:
        replay = store.begin(OWNER, request_id, INPUT, conn)
        assert replay.result == body
        assert replay.http_status == 201
        with pytest.raises(ApiError), uow.savepoint(conn):
            store.save(replace(replay, result={"different": True}), conn)


def test_committed_running_record_returns_non_executable_response(pool):
    store, uow, request_id = PostgresRequestStore(), PostgresUnitOfWork(pool), uuid4()
    with uow.transaction() as conn:
        store.begin(OWNER, request_id, INPUT, conn)
    with uow.transaction() as conn:
        busy = store.begin(OWNER, request_id, INPUT, conn)
        assert busy.http_status == 409
        assert busy.result["code"] == "REQUEST_IN_PROGRESS"
        with pytest.raises(ValueError), uow.savepoint(conn):
            store.save(busy, conn)
    with uow.transaction(read_only=True) as conn:
        assert store.get(OWNER, request_id, conn).result is None


def test_error_after_savepoint_rollback_is_cached(pool):
    store, uow, request_id = PostgresRequestStore(), PostgresUnitOfWork(pool), uuid4()
    error = {"code": "ALBUM_NAME_EXISTS", "message": "Tên album đã tồn tại.", "retryable": False}
    with uow.transaction() as conn:
        record = store.begin(OWNER, request_id, INPUT, conn)
        with pytest.raises(RuntimeError), uow.savepoint(conn):
            conn.execute("UPDATE users SET used_bytes = 99 WHERE user_id = %s", (OWNER,))
            raise RuntimeError("business rejected")
        store.save(replace(record, result=error, http_status=409), conn)
    with uow.transaction(read_only=True) as conn:
        assert store.get(OWNER, request_id, conn).result == error
        assert (
            conn.execute("SELECT used_bytes FROM users WHERE user_id = %s", (OWNER,)).fetchone()[
                "used_bytes"
            ]
            == 0
        )
