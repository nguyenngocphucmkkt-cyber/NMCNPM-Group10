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
