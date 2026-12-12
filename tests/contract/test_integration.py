"""Cả bốn module trên một app, PostgreSQL thật với 001-007 và worker thật.

Thay thế có nhãn (tests/e2e/fixture_services.py): Storage trên đĩa, LLM theo mẫu câu, encoder màu
sau đúng hợp đồng HTTP của dịch vụ mô hình, OCR tra bảng. Không chứng minh Supabase/OpenAI/PE-Core.
"""

import socket
import sys
import threading
import time
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import psycopg
import pytest
import uvicorn
from api.auth.google_identity import GoogleIdentity
from api.auth.seed import seed_accounts
from api.composition import Gateways
from api.integrations.llm.gateway import LlmError
from api.main import create_app
from fastapi.testclient import TestClient
from group10_db_fixtures import ROOT, migration
from psycopg import sql
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from pydantic import SecretStr

sys.path.insert(0, str(ROOT / "tests/e2e"))
import fixture_services as fx  # noqa: E402
from image_worker.encoder import ExpectedModel, ModelServiceClient  # noqa: E402
from image_worker.queue import PostgresJobRepository, QueuePolicy  # noqa: E402
from image_worker.runner import Worker  # noqa: E402
from image_worker.steps import StepRunner  # noqa: E402
from local_worker import DiskReader  # noqa: E402

PASSWORDS = {"a": "TestOnlyA2026!", "b": "TestOnlyB2026!"}


def test_google_account_and_link_keep_private_library_and_quota(system, library):
    class Proof:
        email = "new.google@example.com"

        def verify(self, token):
            assert token == "fixture-google-token"
            return GoogleIdentity("sub:" + self.email, self.email, "Google Member", datetime.now(UTC) + timedelta(minutes=30))

    proof = Proof()
    system.http.app.state.google_auth.verifier = proof
    reply = system.http.post("/v1/auth/google", json={"idToken": "fixture-google-token"})
    assert reply.status_code == 200
    headers = {"Authorization": "Bearer " + reply.json()["accessToken"]}
    assert system.get("photos", headers)["items"] == []
    quota = system.get("me/quota", headers)
    assert quota["usedBytes"] == quota["reservedBytes"] == 0
    assert quota["availableBytes"] == quota["limitBytes"] > 0
    owner_headers, photos = library
    system.get("photos/" + photos[0], headers, expected=404)
    before = system.get("me/quota", owner_headers)
    proof.email = "demo.a@example.com"
    pending = system.http.post("/v1/auth/google", json={"idToken": "fixture-google-token"})
    assert pending.status_code == 409 and pending.json()["code"] == "LINK_REQUIRED"
    linked = system.http.post("/v1/auth/google/link", json={"linkChallengeId": pending.json()["linkChallengeId"], "password": PASSWORDS["a"]})
    assert linked.status_code == 200
    linked_headers = {"Authorization": "Bearer " + linked.json()["accessToken"]}
    assert system.get("me/quota", linked_headers) == before
    assert {item["photoId"] for item in system.get("photos", linked_headers)["items"]} == set(photos)
    assert system.get("me", linked_headers)["googleLinked"]


def test_registered_account_has_private_empty_library_and_own_quota(system, library):
    """Real API/DB registration; email, Storage and model use the declared fixture gateways."""
    class Inbox:
        code = None

        def send_registration_code(self, email, code, delivery_id):
            self.code = code

    registration = system.http.app.state.registration
    registration.settings = registration.settings.model_copy(
        update={"email_code_secret": SecretStr("registration-integration-secret-" * 2)}
    )
    registration.sender = inbox = Inbox()
    reply = system.http.post("/v1/auth/register", json={
        "requestId": str(uuid4()), "displayName": "Thành viên mới", "email": "member@example.com",
        "password": "NewMember123", "passwordConfirmation": "NewMember123",
    })
    assert reply.status_code == 200
    assert system.http.post("/v1/auth/register/verify", json={
        "challengeId": reply.json()["challengeId"], "code": inbox.code,
    }).status_code == 200
    login = system.http.post("/v1/auth/login", json={"email": "member@example.com", "password": "NewMember123"})
    assert login.status_code == 200
    headers = {"Authorization": "Bearer " + login.json()["accessToken"]}
    assert system.get("photos", headers)["items"] == []
    quota = system.get("me/quota", headers)
    assert quota["usedBytes"] == quota["reservedBytes"] == 0
    assert quota["availableBytes"] == quota["limitBytes"] > 0
    owner_headers, photos = library
    assert system.get("me/quota", owner_headers)["usedBytes"] > 0
    system.get("photos/" + photos[0], headers, expected=404)


@pytest.fixture(scope="module")
def model_url():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(fx.model_app(), port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    while not server.started:
        time.sleep(0.02)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join()


@pytest.fixture(scope="module")
def database(test_settings):
    """Schema riêng với đủ 001-007, dùng chung cho API và worker."""
    schema = "test_full_" + uuid4().hex[:12]
    options = test_settings.connection_kwargs()
    with psycopg.connect(**options, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
    options["options"] = f"-c timezone=Asia/Ho_Chi_Minh -c search_path={schema},extensions"
    api = ConnectionPool(
        kwargs={**options, "autocommit": True, "row_factory": dict_row}, max_size=6, timeout=5, open=True
    )
    worker = ConnectionPool(kwargs=options, max_size=2, min_size=1, timeout=5, open=True)
    try:
        with api.connection() as conn:
            migration.apply(conn, ROOT / "db/migrations")
        yield api, worker
    finally:
        worker.close()
        api.close()
        with psycopg.connect(**test_settings.connection_kwargs(), autocommit=True) as admin:
            admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))


@dataclass
class System:
    http: TestClient
    pool: ConnectionPool
    worker: Worker
    storage: fx.DiskStorage
    llm: fx.RuleLlm
    ocr: fx.SizeOcr
    app: object

    def login(self, who):
        reply = self.http.post(
            "/v1/auth/login", json={"email": f"demo.{who}@example.com", "password": PASSWORDS[who]}
        )
        assert reply.status_code == 200
        return {"Authorization": "Bearer " + reply.json()["accessToken"]}

    def upload(self, headers, *files):
        request_id = str(uuid4())
        items = [dict(itemId=str(uuid4()), name=f"anh-{i}.png", sizeBytes=len(f)) for i, f in enumerate(files)]
        reserved = self.http.post(
            "/v1/uploads", json=dict(requestId=request_id, items=items), headers=headers
        )
        assert reserved.status_code < 300, reserved.text
        photos = []
        for item, content in zip(items, files, strict=True):
            sent = self.http.put(
                f"/v1/uploads/{request_id}/items/{item['itemId']}",
                content=content,
                headers={**headers, "Content-Type": "image/png"},
            )
            assert sent.status_code == 200, sent.text
            photos.append(sent.json()["photo"]["photoId"])
        return request_id, photos

    def analyze(self):
        while (outcome := self.worker.process_next()).status != "idle":
            assert outcome.status == "completed", outcome

    def post(self, path, headers, expected=200, **body):
        reply = self.http.post("/v1/" + path, json={"requestId": str(uuid4()), **body}, headers=headers)
        assert reply.status_code == expected, reply.text
        return reply.json()

    def get(self, path, headers, expected=200):
        reply = self.http.get("/v1/" + path, headers=headers)
        assert reply.status_code == expected, (path, reply.text)
        return reply.json()

    def chat(self, headers, *texts, conversation=None, **options):
        conversation = conversation or self.post("conversations", headers, 201)["conversationId"]
        for text in texts:
            reply = self.post(f"conversations/{conversation}/messages", headers, text=text, **options)
        return conversation, reply

    def count(self, table):
        with self.pool.connection() as conn:
            return conn.execute(sql.SQL("SELECT count(*) n FROM {}").format(sql.Identifier(table))).fetchone()["n"]


@pytest.fixture
def system(database, test_settings, model_url, tmp_path):
    api_pool, worker_pool = database
    with api_pool.connection() as conn:
        # Thứ tự xóa không quan trọng: TRUNCATE CASCADE đi theo mọi FK tới users.
        conn.execute("TRUNCATE storage_plans CASCADE")
        seed_accounts(conn, test_settings)
    settings = test_settings.model_copy(
        update={"model_service_url": model_url, "model_revision": fx.FIXTURE_REVISION}
    )
    storage = fx.DiskStorage(tmp_path, "http://testserver/v1")
    catalog = fx.RuleLlm([("48", "Đà Nẵng"), ("56", "Khánh Hòa")])
    app = create_app(
        settings,
        pool=api_pool,
        routers=(storage.router(),),
        gateways=Gateways(storage=storage, llm=catalog, run_cleanup=False),
    )
    ocr = fx.SizeOcr()
    encoder = ModelServiceClient(model_url, ExpectedModel("PE-Core-L14-336", fx.FIXTURE_REVISION))
    worker = Worker(
        PostgresJobRepository(
            worker_pool.connection,
            QueuePolicy(retry_delays=(0, 0)),
            expected_model=("PE-Core-L14-336", fx.FIXTURE_REVISION),
        ),
        DiskReader(tmp_path),
        StepRunner(ocr_engine=ocr, encoder=encoder, max_pixels=1_000_000),
        heartbeat_seconds=30,
        max_file_bytes=1_000_000,
    )
    with TestClient(app) as http:
        yield System(http, api_pool, worker, storage, catalog, ocr, app)
    encoder.close()


@pytest.fixture
def library(system):
    """A có ba ảnh đã phân tích: biển có chữ HỘI AN, rừng, biển không chữ."""
    headers = system.login("a")
    system.ocr.lines = {(80, 60): ["Chào mừng đến HỘI AN"]}
    _, photos = system.upload(
        headers,
        fx.picture("blue"),
        fx.picture("green", (90, 60)),
        fx.picture("blue", (100, 60)),
    )
    system.analyze()
    return headers, photos


def test_ready_needs_every_migration(system):
    assert system.http.get("/health/ready").status_code == 200
    with system.pool.connection() as conn:
        tables = conn.execute(
            """SELECT relname FROM pg_class WHERE relnamespace = current_schema()::regnamespace
               AND relkind = 'r' AND NOT relrowsecurity"""
        ).fetchall()
    assert tables == []  # Mọi bảng phải bật RLS để khóa anon của Supabase không đọc được.


def test_uploaded_photo_becomes_searchable(system):
    headers = system.login("a")
    _, (photo,) = system.upload(headers, fx.picture("blue"))
    before = system.post("searches", headers, criteria={"contentText": "biển"})
    assert before["total"] == 0
    system.ocr.lines = {(80, 60): ["Hội An"]}
    system.analyze()
    detail = system.get("photos/" + photo, headers)
    assert {detail[k] for k in ("metadataStatus", "ocrStatus", "embeddingStatus")} == {"SUCCEEDED"}
    for criteria in ({"contentText": "biển"}, {"ocrKeyword": "hoi an"}):
        found = system.post("searches", headers, criteria=criteria)
        assert [x["photoId"] for x in found["items"]] == [photo]
    assert system.post("searches", headers, criteria={"contentText": "rừng"})["total"] == 0
    link = system.get(f"photos/{photo}/url", headers)["url"]
    assert system.http.get(link).content == fx.picture("blue")
    assert system.http.get(link[:-4] + "0000").status_code == 403


def test_search_replay_conflict_and_history(system, library):
    headers, _ = library
    body = {"requestId": str(uuid4()), "criteria": {"contentText": "biển"}}
    first = system.http.post("/v1/searches", json=body, headers=headers)
    again = system.http.post("/v1/searches", json=body, headers=headers)
    assert first.status_code == again.status_code == 200 and first.json() == again.json()
    assert system.count("search_records") == 1
    body["criteria"] = {"contentText": "rừng"}
    changed = system.http.post("/v1/searches", json=body, headers=headers)
    assert (changed.status_code, changed.json()["code"]) == (409, "IDEMPOTENCY_CONFLICT")
    status = system.get("requests/" + body["requestId"], headers)
    assert (status["status"], status["resultRef"]) == ("SUCCEEDED", first.json()["searchId"])


def test_translation_failure_asks_before_partial(system, library):
    headers, photos = library
    system.llm.error = LlmError("LLM_UNAVAILABLE", "LLM lỗi.", retryable=True)
    criteria = {"contentText": "biển", "ocrKeyword": "hội an"}
    assert system.post("searches", headers, 409, criteria=criteria)["code"] == "PARTIAL_CONSENT_REQUIRED"
    partial = system.post("searches", headers, criteria=criteria, allowPartial=True)
    assert partial["status"] == "PARTIAL" and [x["photoId"] for x in partial["items"]] == [photos[0]]


def test_chat_search_to_confirmed_album(system, library):
    headers, photos = library
    conversation, found = system.chat(headers, "Tìm ảnh biển")
    assert found["searchStatus"] == "COMPLETE" and set(found["photoIds"]) == {photos[0], photos[2]}
    _, proposed = system.chat(headers, "Tạo album Mùa hè từ các ảnh này", conversation=conversation)
    proposal = proposed["proposal"]
    assert proposal["albumName"] == "Mùa hè" and set(proposal["photoIds"]) == set(found["photoIds"])
    assert system.count("albums") == 0  # Chưa ghi gì trước khi xác nhận.

    route = f"proposals/{proposal['proposalId']}/confirm"
    request_id = str(uuid4())
    done = system.post(route, headers, requestId=request_id, version=proposal["version"])
    replay = system.post(route, headers, requestId=request_id, version=proposal["version"])
    alias = system.post(route, headers, version=proposal["version"])
    assert done["status"] == "SUCCEEDED" and done == replay == alias
    assert system.count("albums") == 1 and system.count("processing_request_aliases") == 1
    album = system.get("albums/" + done["resultRef"], headers)
    assert album["name"] == "Mùa hè" and album["photoIds"] == proposal["photoIds"]
    assert system.get("requests/" + request_id, headers) == done
    with system.http.stream("GET", f"/v1/requests/{request_id}/events", headers=headers) as events:
        assert "SUCCEEDED" in "".join(events.iter_text())
    history = system.get("conversations/" + conversation, headers)
    assert [m["role"] for m in history["messages"]] == ["user", "assistant"] * 3


def test_interrupted_confirmation_is_partial_then_retried(system, library):
    headers, photos = library
    _, proposed = system.chat(headers, "Tạo album Đầy đủ từ các ảnh có chữ Hội An")
    proposal = system.http.patch(
        "/v1/proposals/" + proposed["proposal"]["proposalId"],
        json={"requestId": str(uuid4()), "expectedVersion": 1, "photoIds": photos},
        headers=headers,
    ).json()
    assert proposal["version"] == 2
    with system.pool.connection() as conn:
        conn.execute(
            f"""CREATE FUNCTION fail_one() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN
                IF NEW.photo_id = '{photos[1]}' THEN RAISE EXCEPTION 'fixture' USING ERRCODE = '40001'; END IF;
                RETURN NEW; END $$"""
        )
        conn.execute("CREATE TRIGGER fail_one BEFORE INSERT ON album_photos FOR EACH ROW EXECUTE FUNCTION fail_one()")
    request_id = str(uuid4())
    try:
        result = system.post(
            f"proposals/{proposal['proposalId']}/confirm", headers, requestId=request_id, version=2
        )
    finally:
        with system.pool.connection() as conn:
            conn.execute("DROP FUNCTION fail_one CASCADE")
    assert result["status"] == "PARTIAL"
    assert [x["status"] for x in result["items"]] == ["SUCCEEDED", "FAILED", "SUCCEEDED"]
    retried = system.post(f"assistant/requests/{request_id}/retry", headers, requestId=request_id)
    assert retried["status"] == "SUCCEEDED" and retried["resultRef"] == result["resultRef"]
    assert set(system.get("albums/" + result["resultRef"], headers)["photoIds"]) == set(photos)
    assert system.count("albums") == 1


def test_clarification_out_of_scope_and_llm_failure(system, library):
    headers, _ = library
    conversation, asked = system.chat(headers, "Tạo album")
    assert asked["reply"]["kind"] == "CLARIFICATION" and "NEW_NAME" in asked["state"]["missingInfo"]
    _, refused = system.chat(headers, "Thời tiết hôm nay thế nào?")
    assert refused["proposal"] is None and refused["photoIds"] == []
    system.llm.error = LlmError("LLM_UNAVAILABLE", "Dịch vụ LLM lỗi.", retryable=True)
    _, failed = system.chat(headers, "Tìm ảnh biển", conversation=conversation)
    assert failed["reply"]["kind"] == "ERROR" and failed["state"] == asked["state"]
    assert system.count("albums") == 0


def test_other_account_cannot_see_or_use_anything(system, library):
    a, photos = library
    b = system.login("b")
    search = system.post("searches", a, criteria={"contentText": "biển"})
    conversation, proposed = system.chat(a, "Tạo album Riêng từ các ảnh có chữ Hội An")
    proposal = proposed["proposal"]["proposalId"]
    request_id = str(uuid4())
    album = system.post(f"proposals/{proposal}/confirm", a, requestId=request_id, version=1)["resultRef"]
    for path in (
        f"photos/{photos[0]}",
        f"photos/{photos[0]}/url",
        f"albums/{album}",
        f"searches/{search['searchId']}",
        f"conversations/{conversation}",
        f"proposals/{proposal}",
        f"requests/{request_id}",
    ):
        system.get(path, b, 404)
    system.post(f"proposals/{proposal}/confirm", b, 404, version=1)
    system.post(f"conversations/{conversation}/messages", b, 404, text="Tìm ảnh biển")
    system.post(f"albums/{album}/photos", b, 404, photoIds=photos[:1])
    system.post("albums", b, 404, name="Lấy ảnh người khác", photoIds=photos[:1])
    assert system.get("photos", b)["items"] == [] and system.get("albums", b)["items"] == []
    assert system.post("searches", b, criteria={"contentText": "biển"})["total"] == 0


def test_unknown_conversation_is_404_and_keeps_request_id_free(system, library):
    headers, _ = library
    request_id = str(uuid4())
    missing = system.post(
        f"conversations/{uuid4()}/messages", headers, 404, requestId=request_id, text="Tìm ảnh biển"
    )
    assert missing["code"] == "CONVERSATION_NOT_FOUND"
    system.get("requests/" + request_id, headers, 404)


def test_direct_search_and_chat_share_one_budget(system, library):
    headers, _ = library
    conversation, _ = system.chat(headers, *["Tìm ảnh biển"] * 5)
    for _ in range(5):
        system.post("searches", headers, criteria={"ocrKeyword": "x"})
    for path, body in (
        ("searches", {"criteria": {"ocrKeyword": "x"}}),
        (f"conversations/{conversation}/messages", {"text": "Tìm ảnh rừng"}),
    ):
        request_id = str(uuid4())
        reply = system.http.post("/v1/" + path, json={"requestId": request_id, **body}, headers=headers)
        assert (reply.status_code, reply.json()["code"]) == (429, "RATE_LIMITED")
        assert int(reply.headers["Retry-After"]) >= 1
        system.get("requests/" + request_id, headers, 404)  # Lượt bị từ chối không giữ mã.
    other = system.login("b")
    system.post("searches", other, criteria={"ocrKeyword": "x"})


def test_second_turn_is_refused_while_one_is_running(system, library):
    headers, _ = library
    conversation, _ = system.chat(headers, "Tìm ảnh rừng")
    entered, release = threading.Event(), threading.Event()
    original = system.llm.parseIntent

    def slow(context):
        entered.set()
        assert release.wait(10)
        return original(context)

    system.llm.parseIntent = slow
    replies = []
    route = f"/v1/conversations/{conversation}/messages"
    turn = threading.Thread(
        target=lambda: replies.append(
            system.http.post(route, json={"requestId": str(uuid4()), "text": "Tìm ảnh biển"}, headers=headers)
        )
    )
    turn.start()
    try:
        assert entered.wait(10)
        started = time.monotonic()
        system.post("searches", headers, 429, criteria={"ocrKeyword": "x"})
        system.post(f"conversations/{conversation}/messages", headers, 429, text="Tìm ảnh rừng")
        assert time.monotonic() - started < 3
    finally:
        release.set()
        turn.join()
    assert replies[0].status_code == 200


def test_database_rejects_cross_owner_links(system, library):
    a, photos = library
    album = system.post("albums", system.login("b"), 201, name="Của B")["album"]["albumId"]
    with system.pool.connection() as conn, pytest.raises(psycopg.errors.CheckViolation):
        conn.execute("INSERT INTO album_photos(album_id, photo_id) VALUES (%s, %s)", (album, photos[0]))


def test_missing_service_configuration_is_reported(database, test_settings):
    """Chưa có khóa Supabase/OpenAI: app vẫn chạy, đúng thao tác cần dịch vụ mới báo lỗi."""
    pool, _ = database
    with pool.connection() as conn:
        conn.execute("TRUNCATE storage_plans CASCADE")
        seed_accounts(conn, test_settings)
    settings = test_settings.model_copy(
        update={"supabase_url": None, "supabase_service_role_key": None, "openai_api_key": None,
                "model_service_url": "http://127.0.0.1:9"}
    )
    with TestClient(create_app(settings, pool=pool)) as http:
        token = http.post(
            "/v1/auth/login", json={"email": "demo.a@example.com", "password": PASSWORDS["a"]}
        ).json()["accessToken"]
        headers = {"Authorization": "Bearer " + token}
        assert http.get("/v1/photos", headers=headers).json()["items"] == []
        reply = http.post(
            "/v1/searches",
            json={"requestId": str(uuid4()), "criteria": {"contentText": "biển"}},
            headers=headers,
        )
        assert (reply.status_code, reply.json()["code"]) == (503, "LLM_NOT_CONFIGURED")
