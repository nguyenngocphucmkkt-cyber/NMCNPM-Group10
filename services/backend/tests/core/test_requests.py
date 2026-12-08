from concurrent.futures import ThreadPoolExecutor
from uuid import UUID, uuid4

import pytest

from api.core.errors import ApiError
from api.core.requests import begin_request, get_request, update_request

A = UUID("00000000-0000-4000-8000-000000000101")
B = UUID("00000000-0000-4000-8000-000000000102")
pytestmark = pytest.mark.integration


def perform(conn, request_id, value="one", **kwargs):
    with conn.transaction():
        row, created = begin_request(
            conn, A, request_id, "testWrite", {"parameters": {"value": value}}, **kwargs
        )
        if created:
            conn.execute("UPDATE users SET used_bytes = used_bytes + 1 WHERE user_id = %s", (A,))
            row = update_request(
                conn, A, request_id, status="SUCCEEDED", result_type="album", result_ref=uuid4()
            )
        return row


def test_same_request_returns_same_result_and_changed_input_409(pool):
    request_id = uuid4()
    with pool.connection() as conn:
        first = perform(conn, request_id)
        second = perform(conn, request_id)
        assert first["result_ref"] == second["result_ref"]
        with pytest.raises(ApiError) as error:
            perform(conn, request_id, "different")
        assert error.value.status == 409
        assert (
            conn.execute("SELECT used_bytes FROM users WHERE user_id = %s", (A,)).fetchone()[
                "used_bytes"
            ]
            == 1
        )


def test_business_handler_returns_same_http_body_or_409(pool, test_settings, auth_header):
    from fastapi.testclient import TestClient

    from api.core.dependencies import CurrentIdentity
    from api.main import create_app

    app = create_app(test_settings, pool=pool)
    request_id = uuid4()

    @app.post("/_test/requests")
    def probe(body: dict, identity: CurrentIdentity):
        assert identity.owner_id == A
        with pool.connection() as conn:
            row = perform(conn, request_id, body["value"])
        return {"requestId": str(row["request_id"]), "resultRef": str(row["result_ref"])}

    with TestClient(app) as probe_client:
        first = probe_client.post("/_test/requests", headers=auth_header, json={"value": "same"})
        second = probe_client.post("/_test/requests", headers=auth_header, json={"value": "same"})
        conflict = probe_client.post(
            "/_test/requests", headers=auth_header, json={"value": "changed"}
        )
    assert first.status_code == second.status_code == 200
    assert first.json() == second.json()
    assert conflict.status_code == 409
    assert conflict.json()["code"] == "IDEMPOTENCY_CONFLICT"


def test_concurrent_same_request_writes_once(pool):
    request_id = uuid4()

    def run(_):
        with pool.connection() as conn:
            return perform(conn, request_id)["result_ref"]

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(run, range(2)))
    assert results[0] == results[1]
    with pool.connection() as conn:
        assert (
            conn.execute("SELECT used_bytes FROM users WHERE user_id = %s", (A,)).fetchone()[
                "used_bytes"
            ]
            == 1
        )


def test_proposal_version_has_one_canonical_request(pool):
    proposal_id = uuid4()
    first_id, second_id = uuid4(), uuid4()
    with pool.connection() as conn:
        first = perform(conn, first_id, proposal_id=proposal_id, proposal_version=1)
        second = perform(conn, second_id, proposal_id=proposal_id, proposal_version=1)
        assert second["request_id"] == first_id
        assert first["result_ref"] == second["result_ref"]
        assert get_request(conn, A, second_id)["request_id"] == first_id
        with pytest.raises(ApiError) as conflict:
            perform(conn, second_id, "different")
        assert conflict.value.status == 409


def test_replay_survives_conversation_fk_becoming_null(pool):
    request_id, conversation_id = uuid4(), uuid4()
    with pool.connection() as conn:
        first = perform(conn, request_id, conversation_id=conversation_id)
        conn.execute(
            "UPDATE processing_requests SET conversation_id = NULL WHERE request_id = %s",
            (request_id,),
        )
        second = perform(conn, request_id, conversation_id=conversation_id)
        assert second["result_ref"] == first["result_ref"]
        with pytest.raises(ApiError):
            perform(conn, request_id, conversation_id=uuid4())


def test_general_retryable_error_is_preserved_even_without_items(client, pool, auth_header):
    request_id = uuid4()
    error = {
        "code": "TEMPORARY_FAILURE",
        "message": "Dịch vụ tạm thời chưa sẵn sàng.",
        "retryable": True,
    }
    with pool.connection() as conn, conn.transaction():
        begin_request(conn, A, request_id, "test", {})
        update_request(conn, A, request_id, status="FAILED", result_patch={"error": error})
    assert client.get(f"/v1/requests/{request_id}", headers=auth_header).json()["error"] == error


def test_request_and_business_write_rollback_together(pool):
    request_id = uuid4()
    with pool.connection() as conn:
        with pytest.raises(RuntimeError), conn.transaction():
            begin_request(conn, A, request_id, "testWrite", {})
            conn.execute("UPDATE users SET used_bytes = 20 WHERE user_id = %s", (A,))
            raise RuntimeError("simulated failure before commit")
        with pytest.raises(ApiError):
            get_request(conn, A, request_id)
        assert (
            conn.execute("SELECT used_bytes FROM users WHERE user_id = %s", (A,)).fetchone()[
                "used_bytes"
            ]
            == 0
        )


def test_cross_owner_status_and_sse_return_404(client, pool, auth_header):
    request_id = uuid4()
    with pool.connection() as conn, conn.transaction():
        begin_request(conn, B, request_id, "testWrite", {})
    for suffix in ["", "/events"]:
        response = client.get(f"/v1/requests/{request_id}{suffix}", headers=auth_header)
        assert response.status_code == 404
        assert response.json()["code"] == "REQUEST_NOT_FOUND"


def test_terminal_sse_uses_durable_cursor_and_respects_last_event_id(client, pool, auth_header):
    request_id = uuid4()
    with pool.connection() as conn:
        row = perform(conn, request_id)
    response = client.get(f"/v1/requests/{request_id}/events", headers=auth_header)
    assert response.status_code == 200
    assert "event: completed" in response.text
    assert f"id: {row['event_version']}" in response.text
    assert "input_hash" not in response.text
    again = client.get(
        f"/v1/requests/{request_id}/events",
        headers={**auth_header, "Last-Event-ID": str(row["event_version"])},
    )
    assert again.status_code == 200
    assert again.text == ""
