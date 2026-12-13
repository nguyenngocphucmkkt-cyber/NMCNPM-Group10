"""Actual PostgreSQL JSONB lookup, using a connection-local temporary table only."""
import os
from uuid import uuid4

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
import pytest

from api.assistant.request_store import PostgresAssistantRequestStore


@pytest.fixture
def checkpoint_db():
    dsn = os.environ.get("TEST_DATABASE_URL")
    if not dsn:
        pytest.skip("TEST_DATABASE_URL is not configured")
    with psycopg.connect(dsn, row_factory=dict_row, autocommit=True) as connection:
        connection.execute("""CREATE TEMP TABLE processing_requests (
            request_id uuid PRIMARY KEY, owner_id uuid NOT NULL, conversation_id uuid,
            request_type text NOT NULL, result jsonb NOT NULL)""")
        yield connection


def insert(connection, owner, conversation, sequence, *, description="biển", album=None, request_type="SEND_MESSAGE"):
    response = {"reply": {"kind": "PROPOSAL" if album else "SEARCH_RESULT", "sequenceNo": sequence},
                "state": {"currentTask": "CREATE_ALBUM" if album else "SEARCH",
                          "criteria": None if album else {"contentText": description}},
                "photoIds": [str(uuid4())], "searchStatus": "COMPLETE",
                "proposal": {"albumName": album} if album else None}
    value = {"turn": {"conversationId": str(conversation), "response": response}}
    connection.execute("INSERT INTO processing_requests VALUES (%s,%s,%s,%s,%s)",
                       (uuid4(), owner, conversation, request_type, Jsonb(value)))


def test_jsonb_history_lookup_is_scoped_accent_insensitive_and_chronological(checkpoint_db):
    owner, other, conversation, other_conversation = [uuid4() for _ in range(4)]
    insert(checkpoint_db, owner, conversation, 2, description="biển hoàng hôn")
    insert(checkpoint_db, owner, conversation, 8, description="biển lúc sáng")
    insert(checkpoint_db, other, conversation, 4, description="biển riêng tài khoản khác")
    insert(checkpoint_db, owner, other_conversation, 6, description="biển hội thoại khác")
    insert(checkpoint_db, owner, conversation, 10, description="biển", request_type="CONFIRM_PROPOSAL")
    store = PostgresAssistantRequestStore(None)
    first = store.find_checkpoints(owner, conversation, "quay lai ket qua bien ban dau", checkpoint_db)
    assert [item.sequence for item in first] == [2, 8]
    latest = store.find_checkpoints(owner, conversation, "quay lại kết quả biển gần nhất", checkpoint_db)
    assert [item.sequence for item in latest] == [8, 2]
    assert store.find_checkpoints(owner, conversation, "mèo", checkpoint_db) == []


def test_album_name_lookup_without_criteria_and_bounded_candidates(checkpoint_db):
    owner, conversation = uuid4(), uuid4()
    for sequence in range(2, 24, 2):
        insert(checkpoint_db, owner, conversation, sequence, album="Kỳ nghỉ hè")
    found = PostgresAssistantRequestStore(None).find_checkpoints(owner, conversation, "quay lại kỳ nghỉ", checkpoint_db)
    assert len(found) == 8 and found[0].sequence == 22
    assert all(item.album_name == "Kỳ nghỉ hè" for item in found)
