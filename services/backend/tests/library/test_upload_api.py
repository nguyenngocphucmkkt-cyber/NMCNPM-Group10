"""U006/U007/U015 qua HTTP với PostgreSQL thật + Storage FAKE (InMemoryStorageGateway).

Các ca TC-U006-01..05 dưới đây chứng minh logic API/DB; chưa chứng minh Supabase Storage,
xác thực thật của Cương hay Android. Bằng chứng ghi rõ chế độ này.
"""

from __future__ import annotations

import json
import threading
from pathlib import Path
from uuid import uuid4

import psycopg
import pytest
import yaml
from services.backend.tests.library.helpers import jpeg, png
from jsonschema import Draft202012Validator

pytestmark = pytest.mark.integration

ROOT = Path(__file__).resolve().parents[4]
SPEC = yaml.safe_load((ROOT / "contracts/openapi/library.yaml").read_text(encoding="utf-8"))


def assert_schema(body, name):
    Draft202012Validator({"$ref": f"#/components/schemas/{name}", "components": SPEC["components"]}).validate(body)


def h(owner):
    return {"X-Test-Owner": str(owner)}


def reserve(client, owner, files, request_id=None):
    request_id = request_id or uuid4()
    body = {
        "requestId": str(request_id),
        "items": [{"itemId": str(item_id), "name": name, "sizeBytes": len(data)} for item_id, name, data in files],
    }
    return client.post("/v1/uploads", json=body, headers=h(owner)), request_id


def put(client, owner, request_id, item_id, data, content_type="image/jpeg"):
    return client.put(
        f"/v1/uploads/{request_id}/items/{item_id}", content=data, headers={**h(owner), "Content-Type": content_type}
    )


def quota(client, owner):
    response = client.get("/v1/me/quota", headers=h(owner))
    assert_schema(response.json(), "LibraryQuota")
    return response.json()


def test_tc_u006_01_valid_jpeg_stored_and_quota_exact(client, db, storage):
    owner = db.seed_owner()
    data = jpeg()
    item = uuid4()
    response, request_id = reserve(client, owner, [(item, "bien.jpg", data)])
    assert response.status_code == 200
    assert_schema(response.json(), "LibraryUploadBatch")
    assert quota(client, owner)["reservedBytes"] == len(data)
    stored = put(client, owner, request_id, item, data)
    assert stored.status_code == 200, stored.text
    body = stored.json()
    assert_schema(body, "LibraryUploadResult")
    assert body["photo"]["name"] == "bien.jpg" and body["photo"]["metadataStatus"] == "PENDING"
    assert body["quota"] == {
        "usedBytes": len(data),
        "reservedBytes": 0,
        "limitBytes": 10 * 1024 * 1024,
        "availableBytes": 10 * 1024 * 1024 - len(data),
    }
    photo_id = body["photo"]["photoId"]
    jobs = db.all("SELECT job_type, status FROM image_jobs WHERE photo_id = %s ORDER BY job_type", (photo_id,))
    assert [(j["job_type"], j["status"]) for j in jobs] == [
        ("EMBEDDING", "PENDING"),
        ("METADATA", "PENDING"),
        ("OCR", "PENDING"),
    ]
    row = db.one("SELECT storage_key, thumbnail_key FROM photos WHERE photo_id = %s", (photo_id,))
    attempt = db.one("SELECT attempt_id FROM upload_items WHERE item_id = %s", (item,))["attempt_id"]
    assert row["storage_key"] == f"{owner}/{photo_id}/{attempt}/original.jpg"  # Key riêng của lượt truyền.
    assert sorted(storage.objects) == sorted([row["storage_key"], row["thumbnail_key"]])
    assert storage.objects[row["storage_key"]][0] == data  # Byte gốc lưu nguyên vẹn.
    task = db.one("SELECT status FROM upload_cleanup_tasks WHERE attempt_id = %s", (attempt,))
    assert task["status"] == "DONE"  # Lượt thắng không còn việc dọn nào chạm tới key của nó.
    request = db.one("SELECT status, result FROM processing_requests WHERE request_id = %s", (request_id,))
    assert request["status"] == "SUCCEEDED" and request["result"]["items"][0]["status"] == "SUCCEEDED"


def test_tc_u006_02_corrupt_jpg_reported_and_reservation_released(client, db, storage):
    owner = db.seed_owner()
    broken = jpeg()[:120]
    item = uuid4()
    _, request_id = reserve(client, owner, [(item, "hong.jpg", broken)])
    response = put(client, owner, request_id, item, broken)
    assert response.status_code == 422 and response.json()["code"] == "INVALID_IMAGE"
    assert db.one("SELECT count(*) AS n FROM photos WHERE owner_id = %s", (owner,))["n"] == 0
    assert storage.objects == {}
    assert quota(client, owner)["reservedBytes"] == 0 and quota(client, owner)["usedBytes"] == 0
    batch, _ = reserve(client, owner, [(item, "hong.jpg", broken)], request_id)
    assert batch.json()["status"] == "FAILED" and batch.json()["items"][0]["error"]["code"] == "INVALID_IMAGE"


def test_tc_u006_03_same_name_keeps_both(client, db):
    owner = db.seed_owner()
    first, second = jpeg(color="red"), jpeg(color="green")
    names = []
    for data in (first, second):
        item = uuid4()
        _, request_id = reserve(client, owner, [(item, "bien.jpg", data)])
        response = put(client, owner, request_id, item, data)
        names.append((response.json()["photo"]["name"], response.json()["photo"]["photoId"]))
    assert [name for name, _ in names] == ["bien.jpg", "bien (1).jpg"]
    assert names[0][1] != names[1][1]
    assert quota(client, owner)["usedBytes"] == len(first) + len(second)
    for _, photo_id in names:
        assert client.get(f"/v1/photos/{photo_id}/url", headers=h(owner)).status_code == 200


def test_tc_u006_04_concurrent_reservations_never_exceed_quota(service, db):
    limit = 1_000_000
    owner = db.seed_owner(limit_bytes=limit)
    results = []
    barrier = threading.Barrier(4)

    def attempt():
        barrier.wait()
        try:
            service.reserve_upload(owner, uuid4(), [{"itemId": str(uuid4()), "name": "a.jpg", "sizeBytes": 400_000}])
            results.append("ok")
        except Exception as exc:  # noqa: BLE001
            results.append(getattr(exc, "code", type(exc).__name__))

    threads = [threading.Thread(target=attempt) for _ in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert sorted(results) == ["QUOTA_EXCEEDED", "QUOTA_EXCEEDED", "ok", "ok"]
    usage = service.quota(owner)
    assert usage["usedBytes"] + usage["reservedBytes"] == 800_000 <= limit


def test_quota_boundary_exact_and_one_byte_over(service, db):
    owner = db.seed_owner(limit_bytes=1000)
    service.reserve_upload(owner, uuid4(), [{"itemId": str(uuid4()), "name": "a.jpg", "sizeBytes": 1000}])
    other = db.seed_owner(limit_bytes=1000)
    with pytest.raises(Exception) as error:
        service.reserve_upload(other, uuid4(), [{"itemId": str(uuid4()), "name": "a.jpg", "sizeBytes": 1001}])
    assert error.value.code == "QUOTA_EXCEEDED"
    assert service.quota(other)["reservedBytes"] == 0
    assert db.one("SELECT count(*) AS n FROM processing_requests WHERE owner_id = %s", (other,))["n"] == 0


def test_tc_u006_05_retry_only_failed_item_counts_quota_once(client, db, storage):
    owner = db.seed_owner()
    ok_data, retry_data = jpeg(color="red"), png()
    ok_item, retry_item = uuid4(), uuid4()
    _, request_id = reserve(client, owner, [(ok_item, "a.jpg", ok_data), (retry_item, "b.png", retry_data)])
    first = put(client, owner, request_id, ok_item, ok_data)
    storage.fail_puts.add("original.png")  # Lỗi tạm thời của Storage cho mục thứ hai.
    failed = put(client, owner, request_id, retry_item, retry_data, "image/png")
    assert failed.status_code == 503 and failed.json() == {
        "code": "STORAGE_UNAVAILABLE",
        "message": "Storage tạm thời không sẵn sàng.",
        "retryable": True,
    }
    batch, _ = reserve(client, owner, [(ok_item, "a.jpg", ok_data), (retry_item, "b.png", retry_data)], request_id)
    assert batch.json()["status"] == "PARTIAL"
    assert [i["status"] for i in batch.json()["items"]] == ["STORED", "FAILED"]
    assert batch.json()["items"][1]["error"]["retryable"] is True
    assert quota(client, owner) == {**quota(client, owner), "usedBytes": len(ok_data), "reservedBytes": 0}
    storage.fail_puts.clear()
    retried = put(client, owner, request_id, retry_item, retry_data, "image/png")
    assert retried.status_code == 200
    replay = put(client, owner, request_id, ok_item, ok_data)  # Gửi lại mục đã lưu: cùng photoId.
    assert replay.json()["photo"]["photoId"] == first.json()["photo"]["photoId"]
    assert quota(client, owner)["usedBytes"] == len(ok_data) + len(retry_data)
    assert db.one("SELECT count(*) AS n FROM photos WHERE owner_id = %s", (owner,))["n"] == 2
    assert (
        db.one(
            """SELECT count(*) AS n FROM image_jobs j JOIN photos p USING (photo_id)
                     WHERE p.owner_id = %s""",
            (owner,),
        )["n"]
        == 6
    )
    final, _ = reserve(client, owner, [(ok_item, "a.jpg", ok_data), (retry_item, "b.png", retry_data)], request_id)
    assert final.json()["status"] == "SUCCEEDED"


def test_replay_with_different_bytes_is_conflict(client, db):
    owner = db.seed_owner()
    data = jpeg(color="red")
    item = uuid4()
    _, request_id = reserve(client, owner, [(item, "a.jpg", data)])
    assert put(client, owner, request_id, item, data).status_code == 200
    other = jpeg(color="blue")
    other = other + b"\x00" * (len(data) - len(other)) if len(other) < len(data) else other[: len(data)]
    response = put(client, owner, request_id, item, other)
    assert response.status_code == 409 and response.json()["code"] == "UPLOAD_ITEM_CONFLICT"


def test_same_request_id_same_input_returns_batch_different_input_conflicts(client, db):
    owner = db.seed_owner()
    item = uuid4()
    first, request_id = reserve(client, owner, [(item, "a.jpg", b"x" * 100)])
    again, _ = reserve(client, owner, [(item, "a.jpg", b"x" * 100)], request_id)
    assert again.json() == first.json()
    assert quota(client, owner)["reservedBytes"] == 100  # Không giữ chỗ hai lần.
    changed, _ = reserve(client, owner, [(item, "a.jpg", b"x" * 101)], request_id)
    assert changed.status_code == 409 and changed.json()["code"] == "IDEMPOTENCY_CONFLICT"


def test_item_id_cannot_be_reused_by_another_request(client, db):
    owner = db.seed_owner()
    item = uuid4()
    reserve(client, owner, [(item, "a.jpg", b"x" * 10)])
    response, _ = reserve(client, owner, [(item, "b.jpg", b"x" * 10)])
    assert response.status_code == 409 and quota(client, owner)["reservedBytes"] == 10


@pytest.mark.parametrize(
    "name, size, status, code",
    [
        ("../a.jpg", 10, 422, "INVALID_UPLOAD"),
        ("a.gif", 10, 422, "INVALID_UPLOAD"),
        ("   ", 10, 422, None),
        ("a.jpg", 5 * 1024 * 1024, 413, "UPLOAD_TOO_LARGE"),
    ],
)
def test_reserve_validation(client, db, name, size, status, code):
    owner = db.seed_owner()
    response = client.post(
        "/v1/uploads",
        headers=h(owner),
        json={"requestId": str(uuid4()), "items": [{"itemId": str(uuid4()), "name": name, "sizeBytes": size}]},
    )
    assert response.status_code == status
    if code:
        assert response.json()["code"] == code
    assert quota(client, owner)["reservedBytes"] == 0


def test_put_rejects_wrong_type_size_and_gif(client, db):
    owner = db.seed_owner()
    data = jpeg()
    item = uuid4()
    _, request_id = reserve(client, owner, [(item, "a.jpg", data)])
    assert put(client, owner, request_id, item, data, "application/octet-stream").status_code == 415
    short = put(client, owner, request_id, item, data[:-10])
    assert short.status_code == 422 and short.json()["code"] == "INVALID_IMAGE"
    import io

    from PIL import Image

    gif = io.BytesIO()
    Image.new("RGB", (5, 5)).save(gif, "GIF")
    gif_item = uuid4()
    _, gif_request = reserve(client, owner, [(gif_item, "a.png", gif.getvalue())])
    response = put(client, owner, gif_request, gif_item, gif.getvalue(), "image/png")
    assert response.status_code == 415 and response.json()["code"] == "UNSUPPORTED_MEDIA_TYPE"


def test_owner_isolation(client, db):
    owner_a, owner_b = db.seed_owner(), db.seed_owner()
    data = jpeg()
    item = uuid4()
    _, request_id = reserve(client, owner_a, [(item, "a.jpg", data)])
    assert put(client, owner_b, request_id, item, data).status_code == 404  # B không truyền vào mục của A.
    photo_id = put(client, owner_a, request_id, item, data).json()["photo"]["photoId"]
    assert client.get(f"/v1/photos/{photo_id}", headers=h(owner_b)).status_code == 404
    assert client.get(f"/v1/photos/{photo_id}/url", headers=h(owner_b)).status_code == 404
    assert client.get("/v1/photos", headers=h(owner_b)).json()["items"] == []
    assert quota(client, owner_b)["usedBytes"] == 0


def test_deleting_photo_hidden_and_no_new_url(client, db):
    owner = db.seed_owner()
    data = jpeg()
    item = uuid4()
    _, request_id = reserve(client, owner, [(item, "a.jpg", data)])
    photo_id = put(client, owner, request_id, item, data).json()["photo"]["photoId"]
    with db.connect() as conn:
        delete_request = uuid4()
        conn.execute(
            """INSERT INTO processing_requests (owner_id, request_id, request_type, input, input_hash, status)
                        VALUES (%s, %s, 'DELETE_PHOTO', '{}', repeat('b', 64), 'RUNNING')""",
            (owner, delete_request),
        )
        conn.execute(
            """UPDATE photos SET lifecycle = 'DELETING', deletion_request_id = %s,
                        delete_progress = '{"original_deleted": false, "thumbnail_deleted": false}'
                        WHERE photo_id = %s""",
            (delete_request, photo_id),
        )
    assert client.get(f"/v1/photos/{photo_id}", headers=h(owner)).status_code == 404
    response = client.get(f"/v1/photos/{photo_id}/url", headers=h(owner))
    assert response.status_code == 404 and response.json()["code"] == "PHOTO_NOT_FOUND"
    assert client.get("/v1/photos", headers=h(owner)).json()["items"] == []


def test_failed_analysis_still_viewable_and_missing_thumbnail(client, db, storage):
    owner = db.seed_owner()
    data = jpeg()
    item = uuid4()
    _, request_id = reserve(client, owner, [(item, "a.jpg", data)])
    photo_id = put(client, owner, request_id, item, data).json()["photo"]["photoId"]
    with db.connect() as conn:
        conn.execute(
            "UPDATE photos SET embedding_status = 'FAILED', thumbnail_key = NULL WHERE photo_id = %s", (photo_id,)
        )
    detail = client.get(f"/v1/photos/{photo_id}", headers=h(owner)).json()
    assert detail["embeddingStatus"] == "FAILED" and detail["thumbnailAvailable"] is False
    original = client.get(f"/v1/photos/{photo_id}/url", headers=h(owner))
    assert original.status_code == 200
    assert_schema(original.json(), "LibrarySignedUrl")
    assert original.json()["name"] == client.get(f"/v1/photos/{photo_id}", headers=h(owner)).json()["name"]
    assert client.get(f"/v1/photos/{photo_id}/url?variant=thumbnail", headers=h(owner)).status_code == 404


def test_commit_failure_cleans_storage_and_releases_reservation(client, db, storage, monkeypatch):
    from api.library import repository

    owner = db.seed_owner()
    data = jpeg()
    item = uuid4()
    _, request_id = reserve(client, owner, [(item, "a.jpg", data)])

    def broken(*args, **kwargs):
        raise psycopg.OperationalError("giả lập mất DB khi ghi ảnh")

    monkeypatch.setattr(repository, "insert_photo_and_jobs", broken)
    response = put(client, owner, request_id, item, data)
    assert response.status_code == 503 and response.json()["code"] == "DATABASE_UNAVAILABLE"
    assert storage.objects == {}  # Tệp gốc và thumbnail vừa ghi đã được dọn.
    row = db.one("SELECT status, reserved_bytes, cleanup FROM upload_items WHERE item_id = %s", (item,))
    assert row["status"] == "FAILED" and row["reserved_bytes"] == 0
    assert row["cleanup"] == {"original_deleted": True, "thumbnail_deleted": True}
    monkeypatch.undo()
    assert put(client, owner, request_id, item, data).status_code == 200  # Retry giữ chỗ lại rồi lưu.
    assert quota(client, owner)["usedBytes"] == len(data)


def test_cleanup_failure_keeps_reservation_until_cleaned(client, db, storage, service):
    owner = db.seed_owner()
    data = jpeg()
    item = uuid4()
    _, request_id = reserve(client, owner, [(item, "a.jpg", data)])
    storage.fail_puts.add("thumb.jpg")  # Thumbnail lỗi: ảnh vẫn lưu, không thumbnail.
    response = put(client, owner, request_id, item, data)
    assert response.status_code == 200 and response.json()["photo"]["thumbnailAvailable"] is False
    item2 = uuid4()
    _, request2 = reserve(client, owner, [(item2, "b.jpg", data)])
    storage.fail_puts = {"original.jpg"}
    storage.fail_deletes = True
    assert put(client, owner, request2, item2, data).status_code == 503
    row = db.one("SELECT status, reserved_bytes FROM upload_items WHERE item_id = %s", (item2,))
    assert row == {"status": "CLEANUP_PENDING", "reserved_bytes": len(data)}  # Chưa dọn xong: chưa trả chỗ.
    assert put(client, owner, request2, item2, data).status_code == 503
    storage.fail_deletes = False
    assert service.retry_cleanup(owner, request2, item2) is True
    assert quota(client, owner)["reservedBytes"] == 0


def test_list_pagination_and_cursor_owner_binding(client, db):
    owner, other = db.seed_owner(), db.seed_owner()
    ids = []
    for index in range(3):
        data = jpeg(color=(index * 40, 0, 0))
        item = uuid4()
        _, request_id = reserve(client, owner, [(item, f"p{index}.jpg", data)])
        ids.append(put(client, owner, request_id, item, data).json()["photo"]["photoId"])
    page1 = client.get("/v1/photos?limit=2", headers=h(owner)).json()
    assert_schema(page1, "LibraryPhotoPage")
    page2 = client.get(f"/v1/photos?limit=2&cursor={page1['nextCursor']}", headers=h(owner)).json()
    assert [p["photoId"] for p in page1["items"] + page2["items"]] == list(reversed(ids))
    assert page2["nextCursor"] is None
    stolen = client.get(f"/v1/photos?cursor={page1['nextCursor']}", headers=h(other))
    assert stolen.status_code == 422 and stolen.json()["code"] == "INVALID_CURSOR"
    assert client.get("/v1/photos?cursor=khong-hop-le", headers=h(owner)).status_code == 422


def test_photo_access_port_for_albums(service, client, db):
    from api.library.service import PostgresPhotoAccess

    owner, other = db.seed_owner(), db.seed_owner()
    data = jpeg()
    item = uuid4()
    _, request_id = reserve(client, owner, [(item, "a.jpg", data)])
    photo_id = put(client, owner, request_id, item, data).json()["photo"]["photoId"]
    from uuid import UUID

    port = PostgresPhotoAccess(service=service)
    with service.uow.transaction() as conn:
        port.require_available(owner, [UUID(photo_id)], conn)
        assert port.available_ids(other, [UUID(photo_id)], conn) == set()
        with pytest.raises(Exception) as error:
            port.require_available(other, [UUID(photo_id)], conn)
        assert error.value.status_code == 404 and error.value.detail["code"] == "PHOTO_UNAVAILABLE"
    assert port.sign(owner, UUID(photo_id))["variant"] == "thumbnail"


def test_responses_do_not_leak_storage_keys(client, db):
    owner = db.seed_owner()
    data = jpeg()
    item = uuid4()
    _, request_id = reserve(client, owner, [(item, "a.jpg", data)])
    body = put(client, owner, request_id, item, data).json()
    listing = client.get("/v1/photos", headers=h(owner)).json()
    text = json.dumps([body, listing])
    assert "original.jpg" not in text and "storage" not in text.lower()


def test_new_uploads_deduplicate_by_bytes_only_within_an_owner(client, db, storage):
    from concurrent.futures import ThreadPoolExecutor
    owner, other = db.seed_owner(), db.seed_owner()
    data = jpeg()
    def upload(user, name):
        item = uuid4()
        response, batch = reserve(client, user, [(item, name, data)])
        assert response.status_code == 200
        return put(client, user, batch, item, data)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda name: upload(owner, name), ["one.jpg", "two.jpg"]))
    assert sorted(r.status_code for r in results) == [200, 409]
    failure = next(r for r in results if r.status_code == 409)
    assert failure.json()["code"] == "DUPLICATE_IMAGE" and not failure.json()["retryable"]
    assert quota(client, owner)["usedBytes"] == len(data)
    assert quota(client, owner)["reservedBytes"] == 0
    assert len(storage.objects) == 2
    assert upload(other, "three.jpg").status_code == 200


def test_photo_edits_delete_recovery_and_owner_isolation(client, db, storage, service):
    owner, other = db.seed_owner(), db.seed_owner()
    image = jpeg()
    item = uuid4()
    _, batch = reserve(client, owner, [(item, "bien.jpg", image)])
    photo = put(client, owner, batch, item, image).json()["photo"]
    path = "/v1/photos/" + photo["photoId"]
    assert not photo["isFavorite"]
    assert client.patch(path, headers=h(other), json={"name": "mine.jpg"}).status_code == 404
    assert client.patch(path, headers=h(owner), json={"name": "   "}).status_code == 422
    edited = client.patch(path, headers=h(owner), json={"name": "Nha Trang", "isFavorite": True}).json()
    assert edited["name"] == "Nha Trang" and edited["isFavorite"]
    request = {"requestId": str(uuid4())}
    assert client.delete(path, headers=h(other), params=request).status_code == 404
    original_delete = storage.delete
    storage.delete = lambda key: False
    try:
        assert client.delete(path, headers=h(owner), params=request).status_code == 503
        assert client.get(path, headers=h(owner)).status_code == 404
        assert quota(client, owner)["usedBytes"] == len(image)
    finally:
        storage.delete = original_delete
    service.resume_deletions()
    for _ in range(2):
        assert client.delete(path, headers=h(owner), params=request).status_code == 200
    assert not storage.objects
    assert quota(client, owner)["usedBytes"] == 0


def test_demo_file_limit_accepts_exact_size_separately_from_quota(client, db, service, storage):
    from dataclasses import replace
    limit = 20 * 1024 * 1024
    service.config = replace(service.config, upload_max_file_bytes=limit)
    owner = db.seed_owner(limit_bytes=3 * limit)
    base = jpeg()
    # Valid JPEG COM segments, each within the format's 16-bit segment length.
    length = limit - len(base)
    padding = bytearray()
    while length:
        count = min(65530, length)
        padding.extend(b"\xff\xfe" + (count - 2).to_bytes(2, "big") + bytes(count - 4))
        length -= count
    data = base[:2] + padding + base[2:]
    item = uuid4()
    response, batch = reserve(client, owner, [(item, "dung-bien.jpg", data)])
    assert response.status_code == 200 and len(data) == limit
    assert put(client, owner, batch, item, data).status_code == 200
    actual_count = len(storage.objects)
    over, _ = reserve(client, owner, [(uuid4(), "qua-bien.jpg", data + b"x")])
    assert over.status_code == 413 and over.json()["code"] == "UPLOAD_TOO_LARGE"
    assert quota(client, owner)["usedBytes"] == limit and quota(client, owner)["reservedBytes"] == 0
    assert len(storage.objects) == actual_count


def test_collection_pages_stay_private_and_bound_to_the_selected_filter(client, db):
    owner, other = db.seed_owner(), db.seed_owner()
    ids = []
    for account, color in ((owner, "red"), (owner, "blue"), (owner, "green"), (other, "orange")):
        data, item = jpeg(color=color), uuid4()
        _, rid = reserve(client, account, [(item, color + ".jpg", data)])
        ids.append(put(client, account, rid, item, data).json()["photo"]["photoId"])
    with db.connect() as conn:
        for index in (0, 1, 3):
            conn.execute("UPDATE photos SET is_favorite=true WHERE photo_id=%s", (ids[index],))
        conn.execute("UPDATE photos SET captured_at=current_timestamp - interval '1 year' WHERE photo_id=%s", (ids[2],))
    def page(collection, **params):
        return client.get("/v1/photos", params={"collection": collection, **params}, headers=h(owner))
    first = page("favorites", limit=1).json()
    second = page("favorites", cursor=first["nextCursor"]).json()
    assert {row["photoId"] for row in first["items"] + second["items"]} == set(ids[:2])
    invalid = page("memories", cursor=first["nextCursor"])
    assert invalid.status_code == 422 and invalid.json()["code"] == "INVALID_CURSOR"
    assert [row["photoId"] for row in page("memories").json()["items"]] == [ids[2]]
    assert page("unknown").status_code == 422
