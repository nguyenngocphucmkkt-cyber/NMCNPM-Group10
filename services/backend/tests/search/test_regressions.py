from uuid import uuid4
import psycopg
import pytest
from .test_search import send


def test_duplicate_failed_request_is_not_charged_again(api):
    http, svc = api
    rid = uuid4()
    for _ in range(2):
        assert send(http, {"contentText": "quá dài"}, rid).json()["code"] == "QUERY_TOO_LONG"
    assert len(next(iter(svc.budget.starts.values()))) == 1
    assert send(http, {"ocrKeyword": "Đà Nẵng"}, rid).json()["code"] == "REQUEST_CONFLICT"


from .sandbox import photo


def test_degenerate_archive_vector_never_matches(api):
    http, svc = api
    with svc.connect() as db:
        db.execute(
            "UPDATE library_search_photos SET embedding=%s::vector WHERE photo_id=%s",
            (str([0] * 1024), photo(2)),
        )
    data = send(http, {"contentText": "bãi biển"}).json()
    assert [i["photoId"] for i in data["items"]] == [str(photo(1))]


def test_stale_replay_preserves_id_but_not_open_permission(api):
    http, svc = api
    rid = uuid4()
    before = send(http, {"ocrKeyword": "hoi an"}, rid).json()
    with svc.connect() as db:
        db.execute("DELETE FROM library_search_photos WHERE photo_id=%s", (photo(2),))
    replay = send(http, {"ocrKeyword": "hoi an"}, rid).json()
    assert replay["searchId"] == before["searchId"]
    assert replay["items"] == [{"photoId": str(photo(2)), "position": 1, "available": False}]


def test_photo_id_history_cannot_be_rewritten(api):
    http, svc = api
    sid = send(http, {"ocrKeyword": "hoi an"}).json()["searchId"]
    with pytest.raises(psycopg.IntegrityError), svc.connect() as db:
        db.execute(
            "UPDATE search_results SET photo_id=NULL,photo_id_history=%s WHERE search_id=%s", (uuid4(), sid)
        )


def test_history_failure_preserves_rank_and_replay_saves_once(api, monkeypatch):
    import psycopg
    from services.backend.api.search import store
    from .test_search import AUTH, OTHER, send
    http, service = api
    rid = uuid4()
    with monkeypatch.context() as patch:
        def unavailable(*args):
            raise psycopg.errors.LockNotAvailable("history storage busy")
        patch.setattr(store, "save", unavailable)
        first = send(http, {"ocrKeyword": "hội an"}, rid).json()
        assert not first["historySaved"] and first["items"]
        path = "/v1/searches/" + first["searchId"]
        assert http.get(path, headers=AUTH).json()["items"] == first["items"]
        assert http.get(path, headers=OTHER).status_code == 404
    monkeypatch.setattr(service, "_rank", lambda *args: pytest.fail("ranked a second time"))
    for _ in range(2):
        again = send(http, {"ocrKeyword": "hội an"}, rid).json()
        assert again["historySaved"] and again["searchId"] == first["searchId"] and again["items"] == first["items"]
    assert len(http.get("/v1/searches", headers=AUTH).json()) == 1


def test_two_above_threshold_are_ordered_by_cosine(api):
    import json
    import math
    from .sandbox import A, photo
    http, service = api
    # Two candidates above 0.16 and an OCR-free distractor below the threshold.
    # Use unit vectors with the exact cosine wanted along the query's first axis.
    with service.connect() as db:
        db.execute("UPDATE library_search_photos SET lifecycle='DELETING' WHERE owner_id=%s", (A,))
        for number, score in [(1, 0.225), (2, 0.181), (3, 0.09)]:
            vector = [score, math.sqrt(1 - score**2)] + [0.0]*1022
            db.execute("UPDATE library_search_photos SET lifecycle='ACTIVE', embedding=%s::vector WHERE photo_id=%s",
                       (json.dumps(vector), photo(number)))
    response = send(http, {"contentText": "bãi biển"}).json()
    assert [item["photoId"] for item in response["items"]] == [str(photo(1)), str(photo(2))]
