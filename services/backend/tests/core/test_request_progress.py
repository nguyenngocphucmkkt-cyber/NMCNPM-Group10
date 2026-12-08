from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import replace
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from api.core.dependencies import CurrentIdentity
from api.core.errors import ApiError
from api.core.request_store import PostgresRequestStore
from api.core.requests import (
    begin_request,
    get_request,
    request_view,
    resume_request,
    update_request,
)
from api.core.uow import PostgresUnitOfWork
from api.main import create_app

pytestmark = pytest.mark.integration
OWNER = UUID("00000000-0000-4000-8000-000000000101")
TEMPORARY_ERROR = {
    "code": "TEMPORARY_FAILURE",
    "message": "Tạm thời chưa xử lý được ảnh.",
    "retryable": True,
}


def operation():
    return {
        "action_type": "CREATE_ALBUM",
        "parameters": {"album_name": "Demo"},
        "targets": [{"target_type": "photo", "target_id_history": str(uuid4())} for _ in range(2)],
        "proposal": None,
    }


def response_body(request_id, snapshot, status, item_states, ref):
    return {
        "requestId": str(request_id),
        "status": status,
        "resultRef": str(ref) if ref else None,
        "items": [
            {
                "position": index,
                "targetType": target["target_type"],
                "targetId": target["target_id_history"],
                "status": item_status,
                "error": TEMPORARY_ERROR if item_status == "FAILED" else None,
                "canRetry": item_status in {"PENDING", "FAILED"},
            }
            for index, (target, item_status) in enumerate(
                zip(snapshot["targets"], item_states, strict=True), 1
            )
        ],
        "error": TEMPORARY_ERROR if status == "FAILED" else None,
    }


def save_response(pool, *, status="PARTIAL", item_states=("SUCCEEDED", "FAILED"), http_status=200):
    store = PostgresRequestStore()
    request_id, snapshot = uuid4(), operation()
    ref = None if status in {"FAILED", "RUNNING"} else uuid4()
    body = response_body(request_id, snapshot, status, item_states, ref)
    with pool.connection() as conn, conn.transaction():
        record = store.begin(OWNER, request_id, snapshot, conn)
        store.save(replace(record, result=body, http_status=http_status), conn)
    return request_id, body


@pytest.mark.parametrize(
    "status,item_states,http_status",
    [
        ("PARTIAL", ("SUCCEEDED", "FAILED"), 200),
        ("RUNNING", ("PENDING", "PENDING"), 202),
        ("FAILED", ("FAILED", "FAILED"), 200),
        ("SUCCEEDED", ("SUCCEEDED", "SUCCEEDED"), 200),
    ],
)
def test_execution_response_preserves_business_status_reference_and_items(
    pool, client, auth_header, status, item_states, http_status
):
    request_id, body = save_response(
        pool, status=status, item_states=item_states, http_status=http_status
    )
    with pool.connection() as conn:
        row = get_request(conn, OWNER, request_id)
    assert row["status"] == status
    assert row["result_type"] == ("album" if body["resultRef"] else None)
    assert [item["status"] for item in row["result"]["items"]] == list(item_states)
    assert row["result"]["http_response"]["status"] == http_status
    actual = client.get(f"/v1/requests/{request_id}", headers=auth_header)
    assert actual.status_code == 200
    assert actual.json() == body


def test_inflight_alias_is_committed_before_http_409_and_cannot_be_reused(
    pool, test_settings, auth_header
):
    store, uow = PostgresRequestStore(), PostgresUnitOfWork(pool)
    original, alias, proposal = uuid4(), uuid4(), uuid4()
    snapshot = operation()
    snapshot["proposal"] = {"id": str(proposal), "version": 1}
    with uow.transaction() as conn:
        store.begin(OWNER, original, snapshot, conn)
    app = create_app(test_settings, pool=pool)

    @app.post("/_test/confirm")
    def confirm(body: dict, identity: CurrentIdentity):
        with uow.transaction() as conn:
            record = store.begin(identity.owner_id, UUID(body["requestId"]), body["input"], conn)
            assert record.result is not None  # The domain must not execute again.
        if record.http_status == 409:
            raise ApiError(409, **record.result)
        return record.result

    with TestClient(app) as consumer:
        busy = consumer.post(
            "/_test/confirm", json={"requestId": str(alias), "input": snapshot}, headers=auth_header
        )
        assert busy.status_code == 409
        assert busy.json()["code"] == "REQUEST_IN_PROGRESS"
        state = consumer.get(f"/v1/requests/{alias}", headers=auth_header)
        assert state.status_code == 200
        assert state.json()["requestId"] == str(original)
        assert state.json()["status"] == "RUNNING"
        changed = deepcopy(snapshot)
        changed["parameters"]["album_name"] = "Different"
        conflict = consumer.post(
            "/_test/confirm", json={"requestId": str(alias), "input": changed}, headers=auth_header
        )
        assert conflict.status_code == 409
        assert conflict.json()["code"] == "IDEMPOTENCY_CONFLICT"
    with uow.transaction(read_only=True) as conn:
        assert (
            conn.execute(
                "SELECT count(*) AS n FROM processing_requests WHERE owner_id = %s", (OWNER,)
            ).fetchone()["n"]
            == 1
        )
        assert get_request(conn, OWNER, alias)["request_id"] == original


def test_concurrent_inflight_aliases_keep_both_reservations(pool):
    store, uow, original = PostgresRequestStore(), PostgresUnitOfWork(pool), uuid4()
    snapshot = operation()
    snapshot["proposal"] = {"id": str(uuid4()), "version": 1}
    with uow.transaction() as conn:
        store.begin(OWNER, original, snapshot, conn)
    aliases = [uuid4(), uuid4()]

    def reserve(alias):
        with uow.transaction() as conn:
            return store.begin(OWNER, alias, snapshot, conn).http_status

    with ThreadPoolExecutor(max_workers=2) as executor:
        assert list(executor.map(reserve, aliases)) == [409, 409]
    with uow.transaction(read_only=True) as conn:
        assert all(get_request(conn, OWNER, alias)["request_id"] == original for alias in aliases)


@pytest.mark.parametrize("status", ["RUNNING", "PARTIAL", "FAILED"])
def test_succeeded_request_cannot_regress(pool, status):
    request_id, _ = save_response(pool, status="SUCCEEDED", item_states=("SUCCEEDED", "SUCCEEDED"))
    with pool.connection() as conn:
        previous = get_request(conn, OWNER, request_id)
        with pytest.raises(ApiError), conn.transaction():
            update_request(conn, OWNER, request_id, status=status)
        assert get_request(conn, OWNER, request_id) == previous


@pytest.mark.parametrize(
    "mutation", ["empty", "reorder", "replace_target", "undo_success", "change_completed_error"]
)
def test_updates_cannot_erase_retarget_or_undo_completed_items(pool, mutation):
    request_id, _ = save_response(pool)
    with pool.connection() as conn:
        before = get_request(conn, OWNER, request_id)
        items = deepcopy(before["result"]["items"])
        if mutation == "empty":
            items = []
        elif mutation == "reorder":
            items.reverse()
        elif mutation == "replace_target":
            items[1]["target_id_history"] = str(uuid4())
        elif mutation == "undo_success":
            items[0].update(
                status="FAILED",
                error=TEMPORARY_ERROR,
                error_code=TEMPORARY_ERROR["code"],
                can_retry=True,
            )
        else:
            items[0].update(error=TEMPORARY_ERROR, error_code=TEMPORARY_ERROR["code"])
        with pytest.raises(ApiError), conn.transaction():
            update_request(conn, OWNER, request_id, status="PARTIAL", result_patch={"items": items})
        assert get_request(conn, OWNER, request_id) == before


def test_partial_requires_explicit_retry_and_then_only_completes_remaining_items(pool):
    request_id, body = save_response(pool)
    with pool.connection() as conn:
        before = get_request(conn, OWNER, request_id)
        with pytest.raises(ApiError), conn.transaction():
            update_request(conn, OWNER, request_id, status="RUNNING")
        with conn.transaction():
            resumed = resume_request(conn, OWNER, request_id)
        assert resumed["status"] == "RUNNING"
        assert resumed["result_ref"] == before["result_ref"]
        assert resumed["result"]["http_response"] is None
        assert resumed["result"]["items"][0] == before["result"]["items"][0]
        assert resumed["result"]["items"][1]["status"] == "PENDING"
        with pytest.raises(ApiError), conn.transaction():
            resume_request(conn, OWNER, request_id)
        items = deepcopy(resumed["result"]["items"])
        items[1].update(status="SUCCEEDED", can_retry=False)
        with conn.transaction():
            final = update_request(
                conn, OWNER, request_id, status="SUCCEEDED", result_patch={"items": items}
            )
        assert final["result_ref"] == before["result_ref"]
        assert final["result"]["items"][0] == before["result"]["items"][0]
        assert final["event_version"] > resumed["event_version"] > before["event_version"]
        completed_body = deepcopy(body)
        completed_body["status"] = "SUCCEEDED"
        completed_body["items"][1].update(status="SUCCEEDED", error=None, canRetry=False)
        store = PostgresRequestStore()
        with conn.transaction():
            record = store.get(OWNER, request_id, conn)
            store.save(replace(record, result=completed_body, http_status=200), conn)
        assert request_view(get_request(conn, OWNER, request_id)) == completed_body
        assert store.get(OWNER, request_id, conn).result == completed_body


def test_unavailable_items_stay_terminal_and_non_retryable(pool):
    snapshot, request_id = operation(), uuid4()
    with pool.connection() as conn, conn.transaction():
        row, _ = begin_request(conn, OWNER, request_id, snapshot["action_type"], snapshot)
        items = deepcopy(row["result"]["items"])
        items[0].update(status="UNAVAILABLE", can_retry=False)
        items[1].update(status="FAILED", error=TEMPORARY_ERROR, error_code=TEMPORARY_ERROR["code"])
        partial = update_request(
            conn,
            OWNER,
            request_id,
            status="PARTIAL",
            result_patch={"items": items},
            result_type="album",
            result_ref=uuid4(),
        )
        resumed = resume_request(conn, OWNER, request_id)
        assert resumed["result"]["items"][0] == partial["result"]["items"][0]
        changed = deepcopy(resumed["result"]["items"])
        changed[0].update(status="SUCCEEDED")
        with pytest.raises(ApiError), conn.transaction():
            update_request(
                conn, OWNER, request_id, status="RUNNING", result_patch={"items": changed}
            )


def test_request_cannot_succeed_with_pending_items(pool):
    snapshot, request_id = operation(), uuid4()
    with pool.connection() as conn, conn.transaction():
        begin_request(conn, OWNER, request_id, snapshot["action_type"], snapshot)
        with pytest.raises(ApiError), conn.transaction():
            update_request(conn, OWNER, request_id, status="SUCCEEDED")


def test_only_one_concurrent_retry_can_reopen_partial_request(pool):
    request_id, _ = save_response(pool)

    def retry(_):
        try:
            with pool.connection() as conn, conn.transaction():
                resume_request(conn, OWNER, request_id)
            return True
        except ApiError as error:
            assert error.code == "REQUEST_STATE_CONFLICT"
            return False

    with ThreadPoolExecutor(max_workers=2) as executor:
        assert sorted(executor.map(retry, range(2))) == [False, True]


@pytest.mark.parametrize("retryable", [False, True])
def test_failure_before_business_write_obeys_retry_policy(pool, retryable):
    request_id = uuid4()
    error = {**TEMPORARY_ERROR, "retryable": retryable}
    with pool.connection() as conn:
        with conn.transaction():
            begin_request(conn, OWNER, request_id, "CREATE_ALBUM", {"targets": []})
            update_request(conn, OWNER, request_id, status="FAILED", result_patch={"error": error})
        if retryable:
            with conn.transaction():
                row = resume_request(conn, OWNER, request_id)
            assert row["status"] == "RUNNING"
            assert row["result"]["error"] is None
        else:
            with pytest.raises(ApiError) as rejected, conn.transaction():
                resume_request(conn, OWNER, request_id)
            assert rejected.value.code == "REQUEST_NOT_RETRYABLE"


def test_completed_request_can_still_save_reply_metadata(pool):
    request_id, _ = save_response(pool, status="SUCCEEDED", item_states=("SUCCEEDED", "SUCCEEDED"))
    with pool.connection() as conn:
        old = get_request(conn, OWNER, request_id)
        with conn.transaction():
            updated = update_request(
                conn,
                OWNER,
                request_id,
                status="SUCCEEDED",
                result_patch={"turn": {"content": "Done"}},
            )
        assert updated["result"]["turn"] == {"content": "Done"}
        assert updated["result_ref"] == old["result_ref"]
        assert updated["result"]["items"] == old["result"]["items"]
