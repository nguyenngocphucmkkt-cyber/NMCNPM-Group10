import json
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4
import pytest
from services.backend.api.search.types import Criteria
from services.backend.api.search.service import AccountBudget
from .sandbox import A, ROOT, photo

LABELS = json.loads((ROOT / "demo/fixtures/queries/labels.json").read_text("utf-8"))
AUTH = {"Authorization": "Bearer fixture-a"}
OTHER = {"Authorization": "Bearer fixture-b"}


def send(http, criteria, rid=None, **kwargs):
    return http.post(
        "/v1/searches", headers=AUTH, json=dict(requestId=str(rid or uuid4()), criteria=criteria, **kwargs)
    )


@pytest.mark.parametrize("case", LABELS, ids=lambda case: case["id"])
def test_labels(api, case):
    http, svc = api
    # This table checks fully indexed results. Indexing in progress has a separate test.
    with svc.connect() as db:
        db.execute("UPDATE library_search_photos SET lifecycle='DELETING' WHERE photo_id=%s", (photo(6),))
    resp = send(http, case["criteria"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert [i["photoId"] for i in data["items"]] == case["expected"]
    assert data["status"] == ("COMPLETE" if case["expected"] else "EMPTY")


def test_two_owners_and_tombstone(api):
    http, svc = api
    ref = send(http, {"ocrKeyword": "đà nẵng"}).json()["searchId"]
    assert http.get("/v1/searches/" + ref, headers=OTHER).status_code == 404
    assert http.get("/v1/searches", headers=OTHER).json() == []
    with svc.connect() as db:
        db.execute("UPDATE library_search_photos SET lifecycle='DELETING' WHERE photo_id=%s", (photo(1),))
    item = http.get("/v1/searches/" + ref, headers=AUTH).json()["items"][0]
    assert item == dict(photoId=str(photo(1)), position=1, available=False)


def test_retry_and_conflict(api):
    http, svc = api
    rid = uuid4()

    def submit(_):
        return send(http, {"provinceCode": "48"}, rid).json()

    with ThreadPoolExecutor(2) as pool:
        a, b = pool.map(submit, range(2))
    assert a == b and a["total"] == 2
    assert send(http, {"ocrKeyword": "đà nẵng"}, rid).status_code == 409
    assert len(svc.budget.starts[A]) == 1
    assert len(http.get("/v1/searches", headers=AUTH).json()) == 1


def test_agent_shares_turn(api):
    http, svc = api
    with svc.budget.turn(A), svc.connect() as db:
        res = svc.for_agent(db, A, Criteria(ocrKeyword="hội an"))
        assert res["photoIds"] == [str(photo(2))]
        busy = send(http, {"ocrKeyword": "hội an"})
        assert busy.status_code == 429 and int(busy.headers["Retry-After"]) >= 1
    assert len(svc.budget.starts[A]) == 1
    assert http.get("/v1/searches", headers=AUTH).json() == []


def test_partial_and_token_limit(api):
    http, _ = api
    c = {"contentText": "mất kết nối", "ocrKeyword": "Đà Nẵng"}
    assert send(http, c).json()["code"] == "PARTIAL_CONSENT_REQUIRED"
    res = send(http, c, allowPartial=True).json()
    assert (res["status"], res["missing"], res["total"]) == ("PARTIAL", ["contentText", "indexing"], 1)
    assert send(http, {"contentText": "mất kết nối"}, allowPartial=True).status_code == 503
    assert send(http, {"contentText": "quá dài"}, allowPartial=True).json()["code"] == "QUERY_TOO_LONG"


def test_validation(api):
    http, _ = api
    for criteria in (
        {},
        {"contentText": " "},
        {"dateFrom": "2026-12-02", "dateTo": "2026-12-01"},
        {"ownerId": str(A)},
    ):
        assert send(http, criteria).status_code == 422
    assert http.get("/v1/searches").status_code == 401
    assert send(http, {"ocrKeyword": "a"}, source="AGENT").status_code == 422


def test_rate_and_retention(api):
    http, svc = api
    now = [0]
    svc.budget = AccountBudget(lambda: now[0])
    first = send(http, {"ocrKeyword": "x"}).json()["searchId"]
    for _ in range(9):
        assert send(http, {"ocrKeyword": "x"}).status_code == 200
    assert send(http, {"ocrKeyword": "x"}).headers["Retry-After"] == "60"
    now[0] = 60
    assert send(http, {"ocrKeyword": "x"}).status_code == 200
    assert len(http.get("/v1/searches", headers=AUTH).json()) == 10
    assert http.get("/v1/searches/" + first, headers=AUTH).status_code == 404


def test_paging_cap(api):
    http, svc = api
    with svc.connect() as db:
        db.execute(
            """INSERT INTO library_search_photos(photo_id,owner_id,lifecycle,metadata_status,ocr_status,
            embedding_status,uploaded_at,ocr_normalized) SELECT gen_random_uuid(),%s,'ACTIVE','SUCCEEDED',
            'SUCCEEDED','SUCCEEDED',now(),'paging' FROM generate_series(1,105)""",
            (A,),
        )
    first = send(http, {"ocrKeyword": "paging"}).json()
    ids = []
    page = first
    while True:
        ids.extend(item["photoId"] for item in page["items"])
        assert len(page["items"]) <= 30
        if page["nextOffset"] is None:
            break
        page = http.get(
            "/v1/searches/" + first["searchId"], headers=AUTH, params={"offset": page["nextOffset"]}
        ).json()
    assert first["total"] == len(set(ids)) == 100


def test_pending_is_private_and_distinct_from_an_empty_library(api):
    http, svc = api
    criteria = {"ocrKeyword": "unmatched"}
    pending = send(http, criteria).json()
    assert (pending["status"], pending["missing"], pending["total"]) == ("PARTIAL", ["indexing"], 0)
    assert send(http, {"ocrKeyword": "đà nẵng"}).json()["status"] == "PARTIAL"
    with svc.connect() as db:
        db.execute("UPDATE library_search_photos SET owner_id=%s WHERE photo_id=%s",
                   ("10000000-0000-4000-8000-000000000002", photo(6)))
    assert send(http, criteria).json()["status"] == "EMPTY"


def test_two_independent_matches_precede_single_channel_hits():
    from services.backend.api.search.store import fuse_rankings
    first = [f"a{i}" for i in range(100)] + ["both"]
    second = [f"b{i}" for i in range(100)] + ["both"]
    assert fuse_rankings([first, second], 2) == ["both", "a0"]


def test_delete_history_is_private_and_does_not_remove_photos(api):
    http, _ = api
    search_id = send(http, {"ocrKeyword": "đà nẵng"}).json()["searchId"]
    path = "/v1/searches/" + search_id
    before = http.get(path, headers=AUTH).json()["items"]
    assert before
    assert http.delete(path, headers=OTHER).status_code == 404
    assert http.delete(path, headers=AUTH).json() == {"searchId": search_id}
    assert http.get(path, headers=AUTH).status_code == 404
    assert http.get("/v1/searches", headers=AUTH).json() == []
    assert send(http, {"ocrKeyword": "đà nẵng"}).json()["items"] == before
