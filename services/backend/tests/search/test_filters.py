from .sandbox import A, photo
from .test_search import send


def test_ocr_province_and_upload_day_must_all_match(api):
    http, svc = api
    with svc.connect() as db:
        for id, day, province in [(20, "2026-12-01", "48"), (21, "2026-12-03", "79")]:
            db.execute(
                """INSERT INTO library_search_photos(photo_id,owner_id,lifecycle,metadata_status,
                ocr_status,embedding_status,uploaded_at,province_code,latitude,longitude,ocr_normalized)
                VALUES (%s,%s,'ACTIVE','SUCCEEDED','SUCCEEDED','SUCCEEDED',%s,%s,16,108,'da nang')""",
                (photo(id), A, day, province),
            )
    for keyword in ("Đà Nẵng", "da nang", "Đà  \t Nẵng", "ＤＡ　ＮＡＮＧ"):
        res = send(
            http, dict(ocrKeyword=keyword, provinceCode="48", dateFrom="2026-12-03", dateTo="2026-12-03")
        )
        assert res.status_code == 200
        assert [r["photoId"] for r in res.json()["items"]] == [str(photo(1))]


def test_diacritics_alone_never_match_every_photo(api):
    http, _ = api
    assert send(http, {"ocrKeyword": "\u0301"}).json()["total"] == 0
