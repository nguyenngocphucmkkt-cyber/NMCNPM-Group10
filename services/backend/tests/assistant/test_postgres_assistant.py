"""Hội thoại/đề xuất trên PostgreSQL thật (schema ngẫu nhiên trên TEST_DATABASE_URL).

ConversationRepository/ProposalRepository/AlbumRepository dùng bảng 004/006 thật, mỗi
giao dịch một connection mới. RequestStore bền vững (processing_requests) thuộc Cương nên
test dùng MemoryAssistantRequestStore, commit/rollback cùng giao dịch PostgreSQL. "Khởi
động lại" = UoW, repository và service mới trên cùng schema; bảng request trong bộ nhớ
được giữ lại để thay cho processing_requests bền vững.
"""
from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timedelta
import os
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID, uuid4

import pytest

from api.albums.domain import AlbumError
from api.albums.service import AlbumService
from api.assistant.context import ContextBuilder
from api.assistant.domain import AssistantError, Conversation
from api.assistant.memory import MemoryAssistantRequestStore
from api.assistant.postgres import (PostgresConversationRepository, PostgresProposalRepository,
                                    conversation_state_to_db, internal_state_from_db,
                                    state_from_db, state_to_db)
from api.assistant.ports import SearchResult
from api.assistant.proposal_service import ProposalService
from api.assistant.proposals import CreateAlbumProposal
from api.assistant.service import LOCAL_TZ, AgentService
from api.assistant.tools import ToolGateway
from api.integrations.llm.models import IntentState
from services.backend.tests.assistant.helpers import (OWNER_A, OWNER_B, PHOTO_A, PHOTO_A2, PHOTO_B, Counter, Limiter, Parser, Photos,
                      Search, Validator, intent)


ROOT = Path(__file__).resolve().parents[4]
NOW = datetime(2026, 12, 2, 9, 0, tzinfo=LOCAL_TZ)


@pytest.fixture
def pg():
    dsn = os.environ.get("TEST_DATABASE_URL")
    if not dsn:
        pytest.skip("TEST_DATABASE_URL is not configured")
    import psycopg
    from psycopg import sql

    schema = "assistant_test_" + uuid4().hex
    with psycopg.connect(dsn, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        try:
            admin.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
            with admin.transaction():
                for filename in ("004_albums.sql", "006_assistant.sql"):
                    admin.execute((ROOT / "db/migrations" / filename).read_text(encoding="utf-8"),
                                  prepare=False)

            @contextmanager
            def connect():
                with psycopg.connect(dsn, options=f"-c search_path={schema}") as connection:
                    yield connection

            yield SimpleNamespace(connect=connect, admin=admin, requests=RequestTables())
        finally:
            admin.execute("SET search_path TO public")
            admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))


class RequestTables:
    """Bảng request bền vững giả lập (vai trò processing_requests của Cương)."""

    def __init__(self):
        self.requests, self.official_requests = {}, {}


class HybridTransaction:
    """Connection psycopg thật, kèm bảng request trong bộ nhớ cho MemoryAssistantRequestStore."""

    def __init__(self, connection, tables):
        self.connection = connection
        self.requests = deepcopy(tables.requests)
        self.official_requests = deepcopy(tables.official_requests)

    def __getattr__(self, name):
        return getattr(self.connection, name)


class HybridUnitOfWork:
    def __init__(self, connect, tables):
        from api.albums.postgres import PostgresUnitOfWork
        self.pg, self.tables = PostgresUnitOfWork(connect), tables

    @contextmanager
    def transaction(self, *, read_only=False):
        with self.pg.transaction(read_only=read_only) as connection:
            tx = HybridTransaction(connection, self.tables)
            yield tx
        # Chỉ ghi bảng request khi PostgreSQL đã commit (kể cả trigger trì hoãn).
        self.tables.requests, self.tables.official_requests = tx.requests, tx.official_requests

    @contextmanager
    def savepoint(self, tx):
        before = deepcopy(tx.requests), deepcopy(tx.official_requests)
        try:
            with self.pg.savepoint(tx):
                yield
        except Exception:
            tx.requests, tx.official_requests = before
            raise


def boot(pg, *, clock=lambda: NOW, photos=None):
    """Dựng toàn bộ service như một tiến trình mới trên cùng schema."""
    from api.albums.postgres import PostgresAlbumRepository
    uow = HybridUnitOfWork(pg.connect, pg.requests)
    photos = photos or Photos()
    parser, limiter, search = Parser(), Limiter(), Search()
    requests = MemoryAssistantRequestStore()
    repo, proposal_repo = PostgresConversationRepository(photos), PostgresProposalRepository()
    service = AgentService(repo, requests, uow, parser, ContextBuilder(Counter()), ToolGateway(search),
                           limiter, photos, Validator(), clock=clock)
    albums = AlbumService(PostgresAlbumRepository(), photos, requests, uow, clock=clock)
    proposals = ProposalService(proposal_repo, repo, requests, uow, albums, photos,
                                service.tools, clock=clock)
    service.proposals = proposals
    return SimpleNamespace(uow=uow, repo=repo, proposal_repo=proposal_repo, service=service,
                           proposals=proposals, albums=albums, parser=parser, search=search,
                           photos=photos, requests=requests)


def send(app, conversation, value, text="Tìm ảnh", **options):
    app.parser.values.append(value)
    return app.service.handle_message(OWNER_A, conversation, text, uuid4(), **options)


def prepare(app, conversation, *, name=" Du lịch "):
    reply = send(app, conversation, intent(task="CREATE_ALBUM", changes={"contentText": "biển"}, name=name),
                 text="Tạo album")
    assert reply["reply"]["kind"] == "PROPOSAL", reply
    return UUID(reply["proposal"]["proposalId"]), reply


def db(pg, query, *args):
    return pg.admin.execute(query, args).fetchall()


def test_state_mapping_is_snake_case_and_round_trips():
    state = IntentState.model_validate_json(
        '{"currentTask":"GET_INFO","criteria":{"contentText":"biển","provinceCode":"79"},'
        f'"focusPhotoIds":["{PHOTO_A}"],"missingInfo":["TIME"],"clarificationCount":1}}')
    value = state_to_db(state)
    assert value["current_task"] == "INFO"
    assert value["criteria"]["content_text"] == "biển" and value["criteria"]["time_type"] == "UPLOADED"
    assert value["focus_photo_ids"] == [str(PHOTO_A)] and value["clarification_count"] == 1
    assert state_from_db(value) == state
    assert state_from_db({}) == IntentState()
    with pytest.raises(Exception):
        state_from_db({"current_task": "SEARCH", "unknown_field": 1})
    # Hai khóa nội bộ đi cùng state nhưng không vào IntentState/API.
    conversation = Conversation(uuid4(), OWNER_A, None, NOW, NOW, state,
                                focus_search_status="PARTIAL", awaiting_conditions=True)
    value = conversation_state_to_db(conversation)
    assert value["focus_search_status"] == "PARTIAL" and value["awaiting_conditions"] is True
    assert state_from_db(value) == state and internal_state_from_db(value) == ("PARTIAL", True)
    assert internal_state_from_db({}) == (None, False)
    for bad in ({"focus_search_status": "FAILED"}, {"awaiting_conditions": "yes"}):
        with pytest.raises(AssistantError) as error:
            internal_state_from_db(bad)
        assert error.value.code == "CONVERSATION_STATE_INVALID"


def test_followup_keeps_criteria_and_conversation_survives_restart(pg):
    app = boot(pg)
    cid = UUID(app.service.create_conversation(OWNER_A, uuid4(), "Biển")["conversationId"])
    send(app, cid, intent(changes={"contentText": "biển", "ocrKeyword": "Đà Nẵng"}))
    reply = send(app, cid, intent(task=None, changes={"dateFrom": "2026-01-01"}))
    assert reply["state"]["criteria"]["contentText"] == "biển" and reply["stateVersion"] == 2
    assert app.search.calls[-1][1]["ocrKeyword"] == "Đà Nẵng"

    (state, version, latest), = db(pg, "SELECT state,state_version,latest_reply_id FROM conversations")
    assert version == 2 and state["current_task"] == "SEARCH"
    assert state["criteria"]["content_text"] == "biển" and state["criteria"]["date_from"] == "2026-01-01"
    assert str(latest) == reply["reply"]["messageId"]
    assert db(pg, "SELECT position,message_id,photo_id,photo_id_history FROM conversation_results "
                  "ORDER BY position") == [(1, latest, PHOTO_A, PHOTO_A), (2, latest, PHOTO_A2, PHOTO_A2)]
    before = app.service.get(OWNER_A, cid)

    restarted = boot(pg)
    after = restarted.service.get(OWNER_A, cid)
    assert after == before and len(after["messages"]) == 4
    assert after["messages"][-1] == reply["reply"] and after["photoIds"] == [str(PHOTO_A), str(PHOTO_A2)]
    reply = send(restarted, cid, intent(task=None, changes={"ocrKeyword": None}))
    assert reply["stateVersion"] == 3 and reply["state"]["criteria"]["contentText"] == "biển"
    context = restarted.parser.contexts[-1]
    assert context.state.criteria.dateFrom == "2026-01-01" and len(context.recentMessages) == 4
    with pytest.raises(AlbumError) as error:
        restarted.service.get(OWNER_B, cid)
    assert error.value.status == 404


def test_harness_memory_restart_and_long_conversation_paging(pg):
    app = boot(pg)
    cid = UUID(app.service.create_conversation(OWNER_A, uuid4())["conversationId"])
    send(app, cid, intent(task="CREATE_ALBUM", name="Kỳ nghỉ"), "Tạo album Kỳ nghỉ")
    app = boot(pg)
    reply = send(app, cid, intent(task=None, changes={"contentText": "biển"}), "Lấy ảnh biển")
    assert reply["proposal"]["albumName"] == "Kỳ nghỉ"
    for index in range(18):
        reply = send(app, cid, intent(changes={"contentText": f"biển {index}"}))
    assert reply["reply"]["sequenceNo"] == 40
    restarted = boot(pg)
    first = restarted.service.get(OWNER_A, cid, 1)
    second = restarted.service.get(OWNER_A, cid, 2)
    assert len(first["messages"]) == 30 and first["hasMore"]
    assert len(second["messages"]) == 10 and not second["hasMore"]
    with restarted.uow.transaction(read_only=True) as tx:
        c = restarted.repo.get(OWNER_A, cid, tx, message_limit=10)
        assert len(c.messages) == 10 and c.message_total == 40
        assert len(c.memory.checkpoints) == 8


def test_clarification_card_after_two_questions_persists_across_restart(pg):
    app = boot(pg)
    cid = UUID(app.service.create_conversation(OWNER_A, uuid4())["conversationId"])
    for expected in (1, 2):
        reply = send(app, cid, intent(missing=["DESCRIPTION"]))
        assert reply["state"]["clarificationCount"] == expected and reply["conditionCard"] is None
    reply = send(app, cid, intent(task=None, missing=["DESCRIPTION"]))
    assert reply["conditionCard"]["missingInfo"] == ["DESCRIPTION"]
    (state,), = db(pg, "SELECT state FROM conversations")
    assert state["clarification_count"] == 2 and state["missing_info"] == ["DESCRIPTION"]
    assert state["awaiting_conditions"] is True

    restarted = boot(pg)
    reply = restarted.service.submit_conditions(OWNER_A, cid, {"criteria": {"ocrKeyword": "Hà Nội"}}, uuid4())
    assert reply["reply"]["kind"] == "SEARCH_RESULT" and reply["state"]["clarificationCount"] == 0
    assert not restarted.parser.contexts
    kinds = [m["kind"] for m in restarted.service.get(OWNER_A, cid)["messages"]]
    assert kinds == ["TEXT", "CLARIFICATION"] * 3 + ["TEXT", "SEARCH_RESULT"]
    (state,), = db(pg, "SELECT state FROM conversations")
    assert state["awaiting_conditions"] is False and state["focus_search_status"] == "COMPLETE"
    with pytest.raises(AssistantError) as error:
        boot(pg).service.submit_conditions(OWNER_A, cid, {"criteria": {"ocrKeyword": "x"}}, uuid4())
    assert error.value.code == "CONDITIONS_NOT_EXPECTED" and error.value.status == 409


def test_conditions_before_card_rejected_after_restart(pg):
    app = boot(pg)
    cid = UUID(app.service.create_conversation(OWNER_A, uuid4())["conversationId"])
    for _ in range(2):
        send(app, cid, intent(missing=["DESCRIPTION"]))
    (state,), = db(pg, "SELECT state FROM conversations")
    assert state["clarification_count"] == 2 and state["awaiting_conditions"] is False
    restarted = boot(pg)
    with pytest.raises(AssistantError) as error:
        restarted.service.submit_conditions(OWNER_A, cid, {"criteria": {"ocrKeyword": "x"}}, uuid4())
    assert error.value.code == "CONDITIONS_NOT_EXPECTED"
    assert not restarted.search.calls and db(pg, "SELECT count(*) FROM messages") == [(4,)]


def test_proposal_edit_keeps_old_items_and_snapshot_then_confirm_after_restart(pg):
    app = boot(pg)
    cid = UUID(app.service.create_conversation(OWNER_A, uuid4())["conversationId"])
    p, first = prepare(app, cid)
    # Sửa qua chat: cùng đề xuất, version 2, snapshot mới; snapshot cũ giữ nguyên.
    second = send(app, cid, intent(task=None, name="Biển 2026"), text="Đổi tên")
    assert second["proposal"]["proposalId"] == str(p) and second["proposal"]["version"] == 2
    old = app.service.get(OWNER_A, cid)["messages"][1]["proposalSnapshot"]
    assert old == first["reply"]["proposalSnapshot"] and old["parameters"]["albumName"] == "Du lịch"
    edited = app.proposals.edit(OWNER_A, p, 2, uuid4(), photo_ids=[PHOTO_A])
    assert edited["version"] == 3
    assert db(pg, "SELECT proposal_version,position,target_id_history FROM proposal_items "
                  "ORDER BY 1,2") == [(1, 1, PHOTO_A), (1, 2, PHOTO_A2), (2, 1, PHOTO_A), (2, 2, PHOTO_A2),
                                      (3, 1, PHOTO_A)]
    assert db(pg, "SELECT proposal_version,proposal_snapshot->'parameters'->>'album_name' FROM messages "
                  "WHERE proposal_id IS NOT NULL ORDER BY sequence_no") == [(1, "Du lịch"), (2, "Biển 2026")]
    (state,), = db(pg, "SELECT state FROM conversations")
    assert state["pending_proposal_id"] == str(p) and state["focus_photo_ids"] == [str(PHOTO_A)]

    restarted = boot(pg)
    assert restarted.proposals.get(OWNER_A, p) == edited
    for version in (1, 2):
        with pytest.raises(AssistantError) as error:
            restarted.proposals.confirm(OWNER_A, p, version, uuid4())
        assert error.value.code == "PROPOSAL_VERSION_CONFLICT"
    assert not db(pg, "SELECT 1 FROM albums")
    result = restarted.proposals.confirm(OWNER_A, p, 3, uuid4())
    assert result["status"] == "SUCCEEDED"
    assert db(pg, "SELECT a.name,p.photo_id FROM albums a JOIN album_photos p USING (album_id)") == [
        ("Biển 2026", PHOTO_A)]
    assert db(pg, "SELECT status,version FROM action_proposals") == [("SUCCEEDED", 3)]
    messages = boot(pg).service.get(OWNER_A, cid)["messages"]
    assert messages[-1]["kind"] == "EXECUTION_RESULT" and messages[1]["proposalSnapshot"] == old
    (state,), = db(pg, "SELECT state FROM conversations")
    assert state["pending_proposal_id"] is None


def test_cancel_and_task_switch_persist_and_block_confirm(pg):
    app = boot(pg)
    cid = UUID(app.service.create_conversation(OWNER_A, uuid4())["conversationId"])
    p, _ = prepare(app, cid)
    request = uuid4()
    cancelled = app.proposals.cancel(OWNER_A, p, 1, request)
    restarted = boot(pg)
    assert restarted.proposals.cancel(OWNER_A, p, 1, request) == cancelled
    assert restarted.proposals.get(OWNER_A, p)["status"] == "CANCELLED"
    with pytest.raises(AssistantError) as error:
        restarted.proposals.confirm(OWNER_A, p, 1, uuid4())
    assert error.value.code == "PROPOSAL_NOT_PENDING"
    (state,), = db(pg, "SELECT state FROM conversations")
    assert state["pending_proposal_id"] is None

    # Đề xuất mới trong cùng hội thoại, rồi đổi tác vụ: đề xuất chờ chuyển EXPIRED.
    q, _ = prepare(restarted, cid, name="Khác")
    send(restarted, cid, intent(changes={"ocrKeyword": "vé"}), text="Tìm ảnh khác")
    assert dict(db(pg, "SELECT proposal_id,status FROM action_proposals")) == {p: "CANCELLED", q: "EXPIRED"}
    assert not db(pg, "SELECT 1 FROM albums")


def test_partial_progress_and_retry_update_proposal_status(pg, monkeypatch):
    app = boot(pg)
    cid = UUID(app.service.create_conversation(OWNER_A, uuid4())["conversationId"])
    p, _ = prepare(app, cid)
    add, attempts = app.albums.add_confirmed_photo, []

    def flaky(owner, album, photo, tx):
        attempts.append(photo)
        if photo == PHOTO_A2 and attempts.count(photo) == 1:
            raise AssistantError("TRANSIENT_IO", "Lỗi thử nghiệm.", 503, True)
        add(owner, album, photo, tx)
    monkeypatch.setattr(app.albums, "add_confirmed_photo", flaky)
    partial = app.proposals.confirm(OWNER_A, p, 1, uuid4())
    assert partial["status"] == "PARTIAL"
    assert db(pg, "SELECT status FROM action_proposals") == [("PARTIAL",)]
    assert db(pg, "SELECT photo_id FROM album_photos") == [(PHOTO_A,)]
    result = app.proposals.retry_incomplete(OWNER_A, UUID(partial["requestId"]))
    assert result["status"] == "SUCCEEDED" and result["resultRef"] == partial["resultRef"]
    assert db(pg, "SELECT status FROM action_proposals") == [("SUCCEEDED",)]
    assert len(db(pg, "SELECT 1 FROM album_photos")) == 2 and len(db(pg, "SELECT 1 FROM albums")) == 1


def test_lock_true_uses_select_for_update(pg):
    import psycopg
    app = boot(pg)
    cid = UUID(app.service.create_conversation(OWNER_A, uuid4())["conversationId"])
    p, _ = prepare(app, cid)
    for read in (lambda repo, tx, lock: repo.get(OWNER_A, cid, tx, lock=lock),
                 lambda repo, tx, lock: app.proposal_repo.get(OWNER_A, p, tx, lock=lock)):
        with pg.connect() as holder, holder.transaction():
            assert read(app.repo, holder, True) is not None
            with pg.connect() as other, other.transaction():
                other.execute("SET LOCAL lock_timeout = '200ms'")
                assert read(app.repo, other, False) is not None
                with pytest.raises(psycopg.errors.LockNotAvailable):
                    read(app.repo, other, True)


def turn(conversation, request_id, *, photo_ids=(), snapshot=None, kind="TEXT", version=None):
    sequence = len(conversation.messages) + 1
    now = NOW.isoformat()
    user = {"messageId": str(uuid4()), "role": "user", "kind": "TEXT", "content": "x",
            "requestId": str(request_id), "sequenceNo": sequence, "createdAt": now, "proposalSnapshot": None}
    reply = {**user, "messageId": str(uuid4()), "role": "assistant", "kind": kind,
             "sequenceNo": sequence + 1, "proposalSnapshot": snapshot}
    return {"conversationId": str(conversation.conversation_id),
            "expectedStateVersion": conversation.state_version if version is None else version,
            "userMessage": user,
            "response": {"requestId": str(request_id), "reply": reply, "state": {"currentTask": "SEARCH"},
                         "photoIds": [str(p) for p in photo_ids]}}


def test_repository_cas_idempotency_deletion_and_results(pg):
    photos = Photos()
    repo = PostgresConversationRepository(photos)
    uow = HybridUnitOfWork(pg.connect, pg.requests)
    c = Conversation(uuid4(), OWNER_A, None, NOW, NOW)
    gone = uuid4()
    with uow.transaction() as tx:
        repo.insert(c, tx)
        with pytest.raises(AssistantError) as error:
            repo.insert(c, tx)
        assert error.value.code == "CONVERSATION_EXISTS"
        request = uuid4()
        value = turn(c, request, photo_ids=(PHOTO_A, gone))
        repo.append_turn(OWNER_A, c.conversation_id, value, tx)
        repo.append_turn(OWNER_A, c.conversation_id, value, tx)  # lưu bù idempotent
        stale = turn(c, uuid4(), version=0)
        with pytest.raises(AssistantError) as error:
            repo.append_turn(OWNER_A, c.conversation_id, stale, tx)
        assert error.value.code == "CONVERSATION_CHANGED"
        loaded = repo.get(OWNER_A, c.conversation_id, tx)
        assert loaded.state_version == 1 and len(loaded.messages) == 2
        assert loaded.latest_photo_ids == [PHOTO_A, gone]
        with pytest.raises(AssistantError):
            repo.update_state(c, tx)  # c còn state_version 0
        loaded.state.clarificationCount = 1
        repo.update_state(loaded, tx)
    # Ảnh không còn khả dụng: giữ mã lịch sử, photo_id = NULL.
    assert db(pg, "SELECT photo_id,photo_id_history FROM conversation_results ORDER BY position") == [
        (PHOTO_A, PHOTO_A), (None, gone)]
    with uow.transaction(read_only=True) as tx:
        loaded = repo.get(OWNER_A, c.conversation_id, tx)
        assert loaded.state_version == 2 and loaded.state.clarificationCount == 1
        assert loaded.messages[1]["requestId"] == str(request) and loaded.created_at == NOW
        assert repo.get(OWNER_B, c.conversation_id, tx) is None
    pg.admin.execute("UPDATE conversations SET deleted_at=now(), state_version=state_version+1")
    with uow.transaction() as tx:
        assert repo.get(OWNER_A, c.conversation_id, tx) is None
        with pytest.raises(AssistantError) as error:
            repo.append_turn(OWNER_A, c.conversation_id, turn(loaded, uuid4()), tx)
        assert error.value.status == 404


def test_failed_append_is_retryable_and_keeps_transaction_usable(pg):
    repo = PostgresConversationRepository()
    uow = HybridUnitOfWork(pg.connect, pg.requests)
    c = Conversation(uuid4(), OWNER_A, None, NOW, NOW)
    bad = {"proposalId": str(uuid4()), "version": 1, "actionType": "CREATE_ALBUM",
           "parameters": {"albumName": "x"}, "targets": [], "expiresAt": NOW.isoformat()}
    with uow.transaction() as tx:
        repo.insert(c, tx)
        with pytest.raises(AssistantError) as error:
            repo.append_turn(OWNER_A, c.conversation_id, turn(c, uuid4(), snapshot=bad, kind="PROPOSAL"), tx)
        assert error.value.code == "CONVERSATION_SAVE_FAILED" and error.value.retryable
        repo.append_turn(OWNER_A, c.conversation_id, turn(c, uuid4()), tx)
    assert db(pg, "SELECT count(*), max(sequence_no) FROM messages") == [(2, 2)]


def test_proposal_items_of_a_version_are_immutable(pg):
    repo, conversations = PostgresProposalRepository(), PostgresConversationRepository()
    uow = HybridUnitOfWork(pg.connect, pg.requests)
    c = Conversation(uuid4(), OWNER_A, None, NOW, NOW)
    p = CreateAlbumProposal(uuid4(), OWNER_A, c.conversation_id, "Du lịch", (PHOTO_A, PHOTO_A2),
                            NOW, NOW, NOW + timedelta(minutes=30))
    with uow.transaction() as tx:
        conversations.insert(c, tx)
        repo.put(p, tx)
    changed = deepcopy(p)
    changed.photo_ids = (PHOTO_A,)
    with uow.transaction() as tx:
        with pytest.raises(AssistantError) as error:
            repo.put(changed, tx)
        assert error.value.code == "PROPOSAL_VERSION_CONFLICT"
        skipped = deepcopy(p)
        skipped.version = 3
        with pytest.raises(AssistantError):
            repo.put(skipped, tx)
        other = CreateAlbumProposal(uuid4(), OWNER_A, c.conversation_id, "Khác", (PHOTO_A,),
                                    NOW, NOW, NOW + timedelta(minutes=30))
        with pytest.raises(AssistantError) as error:
            repo.put(other, tx)  # tối đa một đề xuất PENDING mỗi hội thoại
        assert error.value.code == "PROPOSAL_CONFLICT"
        assert [x.proposal_id for x in repo.pending(OWNER_A, c.conversation_id, tx)] == [p.proposal_id]
        assert repo.get(OWNER_B, p.proposal_id, tx) is None
    with uow.transaction(read_only=True) as tx:
        assert repo.get(OWNER_A, p.proposal_id, tx) == p


# --- Hồi quy review: trạng thái cần bền vững trên PostgreSQL ---

def test_partial_focus_status_persists_and_requires_consent_after_restart(pg):
    app = boot(pg)
    cid = UUID(app.service.create_conversation(OWNER_A, uuid4())["conversationId"])
    app.search.result = SearchResult("PARTIAL", (PHOTO_A,), ("OCR",))
    send(app, cid, intent(changes={"contentText": "biển"}), text="Tìm biển")
    send(app, cid, intent(task=None, missing=["TIME"]), text="còn gì nữa")
    (state,), = db(pg, "SELECT state FROM conversations")
    assert state["focus_search_status"] == "PARTIAL" and state["focus_photo_ids"] == [str(PHOTO_A)]

    restarted = boot(pg)
    # Không dựa vào lượt trong RequestStore: chỉ state đã lưu quyết định cần đồng ý.
    restarted.requests.pending_turns = lambda *args: []
    value = intent(task="CREATE_ALBUM", name="Biển", references=[
        {"kind": "FOCUS_PHOTOS", "position": None, "name": None}])
    reply = send(restarted, cid, value, text="Tạo album")
    assert reply["reply"]["content"].startswith("PARTIAL_RESULTS_CONSENT_REQUIRED")
    assert not db(pg, "SELECT 1 FROM action_proposals")
    reply = send(restarted, cid, value, text="Đồng ý", acceptPartialResults=True)
    assert reply["proposal"]["basedOnPartialSearch"] is True
    assert db(pg, "SELECT payload->>'based_on_partial_search' FROM action_proposals") == [("true",)]


def test_failed_turn_after_task_switch_keeps_proposal_pending_in_db(pg):
    app = boot(pg)
    cid = UUID(app.service.create_conversation(OWNER_A, uuid4())["conversationId"])
    p, _ = prepare(app, cid)
    app.search.result = SearchResult("COMPLETE", (PHOTO_B,))  # lỗi sau khi đã vô hiệu đề xuất
    reply = send(app, cid, intent(task="SEARCH", changes={"ocrKeyword": "vé"}), text="tìm vé")
    assert reply["reply"]["kind"] == "ERROR"
    assert db(pg, "SELECT status FROM action_proposals") == [("PENDING",)]
    (state,), = db(pg, "SELECT state FROM conversations")
    assert state["pending_proposal_id"] == str(p) and state["current_task"] == "CREATE_ALBUM"
    assert boot(pg).proposals.confirm(OWNER_A, p, 1, uuid4())["status"] == "SUCCEEDED"


def test_expired_pending_proposal_is_replaced_in_db(pg):
    app = boot(pg)
    cid = UUID(app.service.create_conversation(OWNER_A, uuid4())["conversationId"])
    p, _ = prepare(app, cid)
    later = boot(pg, clock=lambda: NOW + timedelta(minutes=31))
    reply = send(later, cid, intent(task=None, name="Mới"), text="đặt tên Mới")
    assert reply["reply"]["kind"] == "PROPOSAL", reply["reply"]["content"]
    q = UUID(reply["proposal"]["proposalId"])
    assert dict(db(pg, "SELECT proposal_id,status FROM action_proposals")) == {p: "EXPIRED", q: "PENDING"}
    (state,), = db(pg, "SELECT state FROM conversations")
    assert state["pending_proposal_id"] == str(q)


def test_stale_running_request_is_resumed_by_retry_on_postgres(pg, monkeypatch):
    app = boot(pg)
    cid = UUID(app.service.create_conversation(OWNER_A, uuid4())["conversationId"])
    p, _ = prepare(app, cid)
    update, broken = app.requests.update_execution, [True]

    def flaky(record, tx):
        if broken[0] and any(i["status"] != "PENDING" for i in record.result["execution"]["items"]):
            raise AssistantError("PROGRESS_IO", "Lỗi thử nghiệm.", 503, True)
        update(record, tx)
    monkeypatch.setattr(app.requests, "update_execution", flaky)
    request = uuid4()
    with pytest.raises(AssistantError) as error:
        app.proposals.confirm(OWNER_A, p, 1, request)
    assert error.value.code == "EXECUTION_INTERRUPTED" and error.value.retryable
    assert db(pg, "SELECT status FROM action_proposals") == [("RUNNING",)]
    assert len(db(pg, "SELECT 1 FROM albums")) == 1 and not db(pg, "SELECT 1 FROM album_photos")

    restarted = boot(pg)
    stale = restarted.proposals.confirm(OWNER_A, p, 1, request)
    assert stale["status"] == "RUNNING"
    result = restarted.proposals.retry_incomplete(OWNER_A, request)
    assert result["status"] == "SUCCEEDED" and result["resultRef"] == stale["resultRef"]
    assert db(pg, "SELECT status FROM action_proposals") == [("SUCCEEDED",)]
    assert len(db(pg, "SELECT 1 FROM albums")) == 1 and len(db(pg, "SELECT 1 FROM album_photos")) == 2
    assert restarted.proposals.retry_incomplete(OWNER_A, request) == result
