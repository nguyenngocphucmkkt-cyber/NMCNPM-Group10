"""Real PostgreSQL checks; no substitute database or changes to shared tables."""

import os
from pathlib import Path
from uuid import UUID, uuid4

import pytest


ROOT = Path(__file__).resolve().parents[4]
OWNER_A = UUID("10000000-0000-4000-8000-000000000001")
OWNER_B = UUID("10000000-0000-4000-8000-000000000002")


@pytest.fixture
def database():
    dsn = os.environ.get("TEST_DATABASE_URL")
    if not dsn:
        pytest.skip("TEST_DATABASE_URL is not configured")
    import psycopg
    from psycopg import sql

    schema = "albums_test_" + uuid4().hex
    with psycopg.connect(dsn, autocommit=True) as connection:
        connection.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        try:
            connection.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
            with connection.transaction():
                for filename in ("004_albums.sql", "006_assistant.sql"):
                    source = (ROOT / "db/migrations" / filename).read_text(encoding="utf-8")
                    connection.execute(source, prepare=False)
            yield connection
        finally:
            connection.execute("SET search_path TO public")
            connection.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))


def insert_album(db, owner=OWNER_A, name="Du lịch"):
    album_id = uuid4()
    db.execute("INSERT INTO albums VALUES (%s, %s, %s, now())", (album_id, owner, name))
    return album_id


def insert_conversation(db, owner=OWNER_A):
    conversation_id = uuid4()
    db.execute(
        "INSERT INTO conversations (conversation_id, owner_id, created_at, updated_at) "
        "VALUES (%s, %s, now(), now())", (conversation_id, owner),
    )
    return conversation_id


def insert_proposal(db, conversation_id, *, owner=OWNER_A, photos=1):
    proposal_id = uuid4()
    with db.transaction():
        db.execute(
            "INSERT INTO action_proposals "
            "(proposal_id, owner_id, conversation_id, action_type, payload, status, "
            "expires_at, created_at, updated_at) VALUES "
            "(%s,%s,%s,'CREATE_ALBUM','{\"album_name\":\"Du lịch\"}',"
            "'PENDING',now()+interval '30 minutes',now(),now())",
            (proposal_id, owner, conversation_id),
        )
        for position in range(1, photos + 1):
            db.execute("INSERT INTO proposal_items VALUES (%s,1,%s,'photo',%s)",
                       (proposal_id, position, uuid4()))
    return proposal_id


def test_album_owner_names_case_unicode_and_cascade(database):
    from psycopg.errors import CheckViolation, UniqueViolation

    first = insert_album(database)
    insert_album(database, name="du lịch")
    insert_album(database, owner=OWNER_B)
    with pytest.raises(UniqueViolation):
        insert_album(database)
    for name in ("", " ", "\t\n", "\u00a0", "\u2003", " Du lịch", "Du lịch "):
        with pytest.raises(CheckViolation):
            insert_album(database, name=name)
    insert_album(database, name="a" * 255)
    photo = uuid4()
    database.execute("INSERT INTO album_photos VALUES (%s,%s,now())", (first, photo))
    with pytest.raises(UniqueViolation):
        database.execute("INSERT INTO album_photos VALUES (%s,%s,now())", (first, photo))
    database.execute("DELETE FROM albums WHERE album_id=%s", (first,))
    assert database.execute("SELECT count(*) FROM album_photos").fetchone()[0] == 0


def test_album_transaction_rolls_back_all_links(database):
    from psycopg.errors import UniqueViolation

    with pytest.raises(UniqueViolation), database.transaction():
        album = insert_album(database)
        photo = uuid4()
        for _ in range(2):
            database.execute("INSERT INTO album_photos VALUES (%s,%s,now())", (album, photo))
    assert database.execute("SELECT count(*) FROM albums").fetchone()[0] == 0
    assert database.execute("SELECT count(*) FROM album_photos").fetchone()[0] == 0


def test_proposal_current_version_cardinality_owner_and_pending_unique(database):
    from psycopg.errors import CheckViolation, UniqueViolation

    conversation = insert_conversation(database)
    for count in (0, 101):
        with pytest.raises(CheckViolation):
            insert_proposal(database, conversation, photos=count)
    with pytest.raises(CheckViolation):
        insert_proposal(database, conversation, owner=OWNER_B)
    insert_proposal(database, conversation, photos=100)
    with pytest.raises(UniqueViolation):
        insert_proposal(database, conversation)


def test_message_request_uniqueness_latest_reply_and_results(database):
    from psycopg.errors import CheckViolation, UniqueViolation

    conversation = insert_conversation(database)
    other_conversation = insert_conversation(database)
    request_id, user_id, reply_id = uuid4(), uuid4(), uuid4()
    for sequence, message_id, role in ((1, user_id, "user"), (2, reply_id, "assistant")):
        database.execute(
            "INSERT INTO messages (message_id,conversation_id,sequence_no,request_id,"
            "role,kind,content,created_at) VALUES (%s,%s,%s,%s,%s,'TEXT','Test',now())",
            (message_id, conversation, sequence, request_id, role),
        )
    with pytest.raises(UniqueViolation):
        database.execute(
            "INSERT INTO messages (message_id,conversation_id,sequence_no,request_id,"
            "role,kind,content,created_at) VALUES (%s,%s,3,%s,'assistant','TEXT','Test',now())",
            (uuid4(), conversation, request_id),
        )
    for message_id in (user_id, reply_id):
        with pytest.raises(CheckViolation), database.transaction():
            database.execute("UPDATE conversations SET latest_reply_id=%s,state_version=1 "
                             "WHERE conversation_id=%s", (message_id, other_conversation))
    with database.transaction():
        database.execute("UPDATE conversations SET latest_reply_id=%s,state_version=1 "
                         "WHERE conversation_id=%s", (reply_id, conversation))
        photo_id = uuid4()
        database.execute("INSERT INTO conversation_results VALUES (%s,1,%s,%s,%s)",
                         (conversation, reply_id, photo_id, photo_id))
    database.execute("UPDATE conversation_results SET photo_id=NULL")
    assert database.execute("SELECT photo_id_history FROM conversation_results").fetchone()[0] == photo_id
    with pytest.raises(CheckViolation):
        database.execute("UPDATE conversation_results SET photo_id_history=%s", (uuid4(),))


@pytest.mark.parametrize("state", [
    '[]', '{"clarification_count":3}', '{"clarification_count":null}',
    '{"criteria":{"date_from":"2026-12-03","date_to":"2026-12-02"}}',
    '{"criteria":{"date_from":"2026-02-30"}}', '{"focus_photo_ids":["not-a-uuid"]}',
    '{"missing_info":["PHOTOS","PHOTOS"]}',
])
def test_invalid_conversation_state_is_rejected(database, state):
    from psycopg.errors import CheckViolation

    with pytest.raises(CheckViolation):
        database.execute(
            "INSERT INTO conversations (conversation_id,owner_id,state,created_at,updated_at) "
            "VALUES (%s,%s,%s::jsonb,now(),now())", (uuid4(), OWNER_A, state),
        )


def test_deleted_conversation_cannot_be_restored(database):
    from psycopg.errors import CheckViolation

    conversation = insert_conversation(database)
    database.execute("UPDATE conversations SET deleted_at=now(),state_version=state_version+1 "
                     "WHERE conversation_id=%s", (conversation,))
    with pytest.raises(CheckViolation):
        database.execute("UPDATE conversations SET deleted_at=NULL,state_version=state_version+1 "
                         "WHERE conversation_id=%s", (conversation,))


def snapshot_of(db, proposal_id):
    """Capture the presented version before later edits, as result.turn would."""
    proposal = db.execute(
        "SELECT version,action_type,payload,expires_at FROM action_proposals "
        "WHERE proposal_id=%s", (proposal_id,),
    ).fetchone()
    items = db.execute(
        "SELECT target_type,target_id_history FROM proposal_items "
        "WHERE proposal_id=%s AND proposal_version=%s ORDER BY position",
        (proposal_id, proposal[0]),
    ).fetchall()
    return {
        "proposal_id": str(proposal_id), "version": proposal[0],
        "action_type": proposal[1], "parameters": proposal[2],
        "targets": [{"target_type": kind, "target_id_history": str(target)}
                    for kind, target in items],
        "expires_at": proposal[3].isoformat(),
    }


def insert_proposal_message(db, conversation_id, snapshot, *, sequence=1):
    from psycopg.types.json import Jsonb

    message_id = uuid4()
    db.execute(
        "INSERT INTO messages (message_id,conversation_id,sequence_no,request_id,"
        "role,kind,content,proposal_id,proposal_version,proposal_snapshot,created_at) "
        "VALUES (%s,%s,%s,%s,'assistant','PROPOSAL','Duyệt đề xuất',%s,%s,%s,now())",
        (message_id, conversation_id, sequence, uuid4(),
         UUID(snapshot["proposal_id"]), snapshot["version"], Jsonb(snapshot)),
    )
    return message_id


def edit_proposal(db, proposal_id):
    """Keep the old items; a new version has its own ordered selection."""
    from psycopg.types.json import Jsonb

    with db.transaction():
        db.execute(
            "UPDATE action_proposals SET version=version+1,payload=%s,"
            "expires_at=now()+interval '30 minutes',updated_at=now() "
            "WHERE proposal_id=%s", (Jsonb({"album_name": "Tên mới"}), proposal_id),
        )
        db.execute("INSERT INTO proposal_items VALUES (%s,2,1,'photo',%s)",
                   (proposal_id, uuid4()))


def test_presented_snapshot_and_version_items_survive_edit_and_buffered_save(database):
    from copy import deepcopy
    from psycopg.errors import CheckViolation
    from psycopg.types.json import Jsonb

    conversation = insert_conversation(database)
    proposal = insert_proposal(database, conversation)
    original = snapshot_of(database, proposal)
    message = insert_proposal_message(database, conversation, original)
    edit_proposal(database, proposal)

    stored = database.execute("SELECT proposal_snapshot FROM messages WHERE message_id=%s",
                              (message,)).fetchone()[0]
    assert stored == original
    assert snapshot_of(database, proposal)["parameters"] == {"album_name": "Tên mới"}
    versions = database.execute(
        "SELECT proposal_version,count(*) FROM proposal_items WHERE proposal_id=%s "
        "GROUP BY proposal_version ORDER BY proposal_version", (proposal,),
    ).fetchall()
    assert versions == [(1, 1), (2, 1)]

    # A buffered old response keeps the payload captured before the edit.
    # Verifying its provenance against RequestStore is a cross-domain concern.
    buffered_message = insert_proposal_message(database, conversation, original, sequence=2)
    assert database.execute("SELECT proposal_snapshot FROM messages WHERE message_id=%s",
                            (buffered_message,)).fetchone()[0] == original

    changed = deepcopy(original)
    changed["parameters"]["album_name"] = "Nội dung khác"
    with pytest.raises(CheckViolation):
        database.execute("UPDATE messages SET proposal_snapshot=%s WHERE message_id=%s",
                         (Jsonb(changed), message))
    with pytest.raises(CheckViolation):
        database.execute("DELETE FROM proposal_items WHERE proposal_id=%s AND proposal_version=1",
                         (proposal,))
    with pytest.raises(CheckViolation):
        database.execute("INSERT INTO proposal_items VALUES (%s,1,2,'photo',%s)",
                         (proposal, uuid4()))


@pytest.mark.parametrize("changed_field", ["parameters", "targets", "version", "expires_at"])
def test_current_snapshot_must_match_presented_version(database, changed_field):
    from psycopg.errors import CheckViolation

    conversation = insert_conversation(database)
    proposal = insert_proposal(database, conversation)
    snapshot = snapshot_of(database, proposal)
    replacements = {
        "parameters": {"album_name": "Tên chưa được trình"},
        "targets": [], "version": 2, "expires_at": "2000-01-01T00:00:00+07:00",
    }
    snapshot[changed_field] = replacements[changed_field]
    with pytest.raises(CheckViolation):
        insert_proposal_message(database, conversation, snapshot)
    assert database.execute("SELECT count(*) FROM messages").fetchone()[0] == 0


def test_invalid_edit_rolls_back_payload_version_and_selection(database):
    from psycopg.errors import CheckViolation

    conversation = insert_conversation(database)
    proposal = insert_proposal(database, conversation)
    before = snapshot_of(database, proposal)
    # The deferred cardinality check must examine the final transaction state.
    with pytest.raises(CheckViolation), database.transaction():
        database.execute("UPDATE action_proposals SET version=2,"
                         "payload='{\"album_name\":\"Khác\"}' WHERE proposal_id=%s", (proposal,))
    assert snapshot_of(database, proposal) == before
    with pytest.raises(CheckViolation):
        database.execute("UPDATE action_proposals SET version=3 WHERE proposal_id=%s", (proposal,))
    database.execute("UPDATE action_proposals SET status='RUNNING' WHERE proposal_id=%s", (proposal,))
    with pytest.raises(CheckViolation):
        edit_proposal(database, proposal)
    assert snapshot_of(database, proposal) == before


def test_cleanup_preserves_confirmed_proposal_and_allows_parent_item_cascade(database):
    from psycopg.errors import ForeignKeyViolation

    conversation = insert_conversation(database)
    proposal = insert_proposal(database, conversation)
    snapshot = snapshot_of(database, proposal)
    reply = insert_proposal_message(database, conversation, snapshot)
    database.execute("UPDATE conversations SET latest_reply_id=%s,state_version=1 "
                     "WHERE conversation_id=%s", (reply, conversation))
    with pytest.raises(ForeignKeyViolation):
        database.execute("DELETE FROM action_proposals WHERE proposal_id=%s", (proposal,))

    with database.transaction():
        database.execute("UPDATE action_proposals SET status='RUNNING' WHERE proposal_id=%s", (proposal,))
        database.execute("UPDATE conversations SET deleted_at=now(),latest_reply_id=NULL,"
                         "state_version=state_version+1 WHERE conversation_id=%s", (conversation,))
        database.execute("DELETE FROM messages WHERE conversation_id=%s", (conversation,))
    database.execute("DELETE FROM conversations WHERE conversation_id=%s", (conversation,))
    assert database.execute("SELECT owner_id,conversation_id,status FROM action_proposals "
                            "WHERE proposal_id=%s", (proposal,)).fetchone() == (OWNER_A, None, "RUNNING")
    assert database.execute("SELECT count(*) FROM messages").fetchone()[0] == 0
    assert database.execute("SELECT count(*) FROM proposal_items").fetchone()[0] == 1
    database.execute("DELETE FROM action_proposals WHERE proposal_id=%s", (proposal,))
    assert database.execute("SELECT count(*) FROM proposal_items").fetchone()[0] == 0


def test_switching_latest_reply_requires_replacing_result_list_atomically(database):
    from psycopg.errors import CheckViolation

    conversation = insert_conversation(database)
    replies = [uuid4(), uuid4()]
    for sequence, reply in enumerate(replies, start=1):
        database.execute(
            "INSERT INTO messages (message_id,conversation_id,sequence_no,request_id,"
            "role,kind,content,created_at) VALUES (%s,%s,%s,%s,'assistant','TEXT','Test',now())",
            (reply, conversation, sequence, uuid4()),
        )
    photo = uuid4()
    with database.transaction():
        database.execute("UPDATE conversations SET latest_reply_id=%s,state_version=1 "
                         "WHERE conversation_id=%s", (replies[0], conversation))
        database.execute("INSERT INTO conversation_results VALUES (%s,1,%s,%s,%s)",
                         (conversation, replies[0], photo, photo))
    with pytest.raises(CheckViolation), database.transaction():
        database.execute("UPDATE conversations SET latest_reply_id=%s,state_version=2 "
                         "WHERE conversation_id=%s", (replies[1], conversation))
    assert database.execute("SELECT latest_reply_id FROM conversations WHERE conversation_id=%s",
                            (conversation,)).fetchone()[0] == replies[0]
    with database.transaction():
        database.execute("DELETE FROM conversation_results WHERE conversation_id=%s", (conversation,))
        database.execute("UPDATE conversations SET latest_reply_id=%s,state_version=2 "
                         "WHERE conversation_id=%s", (replies[1], conversation))
    assert database.execute("SELECT count(*) FROM conversation_results").fetchone()[0] == 0
