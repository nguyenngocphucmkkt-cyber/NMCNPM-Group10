"""Hồi quy upload tiếp quản, mất phản hồi commit, dọn Storage và trả quota đúng một lần.

PostgreSQL thật (schema tạm); Storage là FAKE trong bộ nhớ nhưng mô phỏng đúng semantics cần kiểm:
ghi đè cùng key (x-upsert), ghi chậm do bị chặn, lỗi xóa tạm thời, đếm số lần xóa.
"""

from __future__ import annotations

import hashlib
import io
import threading
import time
from uuid import uuid4

import psycopg
import pytest
from services.backend.tests.library.helpers import TestUnitOfWork, build_app, jpeg
from fastapi.testclient import TestClient

from api.library.errors import LibraryError
from api.library.requests_port import LocalUploadRequests
from api.library.service import LibraryConfig, LibraryService
from api.library.storage import InMemoryStorageGateway

pytestmark = pytest.mark.integration


class SlowStorage(InMemoryStorageGateway):
    """FAKE Storage: có thể giữ lại lần put kế tiếp tới khi gate mở; đếm số lần xóa theo key."""

    def __init__(self):
        super().__init__()
        self.hold_next_put = False
        self.put_started = threading.Event()
        self.gate = threading.Event()
        self.delete_counts: dict[str, int] = {}
        self.delete_delay = 0.0

    def put(self, key, data, content_type):
        if self.hold_next_put:
            self.hold_next_put = False
            self.put_started.set()
            assert self.gate.wait(10), "gate không mở"
        super().put(key, data, content_type)

    def delete(self, key):
        time.sleep(self.delete_delay)
        if self.fail_deletes:
            return False
        self.delete_counts[key] = self.delete_counts.get(key, 0) + 1
        return super().delete(key)


def make_service(db, storage, **overrides) -> LibraryService:
    config = LibraryConfig(
        upload_max_file_bytes=4 * 1024 * 1024,
        upload_stale_seconds=overrides.pop("stale", 600),
        cleanup_lease_seconds=overrides.pop("lease", 120),
        cleanup_backoff_seconds=overrides.pop("backoff", (30,)),
        cleanup_interval_seconds=overrides.pop("interval", 30.0),
    )
    return LibraryService(TestUnitOfWork(db), storage, config, requests=LocalUploadRequests())


def same_size_pair() -> tuple[bytes, bytes]:
    """Hai JPEG khác nội dung, cùng số byte (đệm cuối tệp; Pillow bỏ qua byte thừa)."""
    a, b = jpeg(color="red", size=(64, 48)), jpeg(color="blue", size=(64, 48))
    size = max(len(a), len(b)) + 16
    return a + b"\0" * (size - len(a)), b + b"\0" * (size - len(b))


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def reserve(service, owner, size, name="anh.jpg"):
    item, request_id = uuid4(), uuid4()
    service.reserve_upload(owner, request_id, [{"itemId": str(item), "name": name, "sizeBytes": size}])
    return request_id, item


def upload(service, owner, request_id, item, data):
    return service.upload_item(owner, request_id, item, io.BytesIO(data), len(data), sha(data))


def item_row(db, item):
    return db.one("SELECT * FROM upload_items WHERE item_id = %s", (item,))


def quota(service, owner):
    return service.quota(owner)


# --------------------------------------------------------------------------- P1-1


def test_stale_upload_cannot_overwrite_takeover(db):
    """A bị chậm, B tiếp quản và commit; A ghi Storage sau đó vẫn không chạm byte/hash của B."""
    storage = SlowStorage()
    service = make_service(db, storage, stale=1)
    owner = db.seed_owner()
    data_a, data_b = same_size_pair()
    request_id, item = reserve(service, owner, len(data_a))
    outcome = {}

    def worker_a():
        try:
            outcome["a"] = upload(service, owner, request_id, item, data_a)
        except LibraryError as error:
            outcome["a"] = error

    storage.hold_next_put = True
    thread = threading.Thread(target=worker_a)
    thread.start()
    assert storage.put_started.wait(5)
    attempt_a = item_row(db, item)["attempt_id"]
    time.sleep(1.2)  # Lượt A quá hạn 1 giây theo giờ DB.
    result_b = upload(service, owner, request_id, item, data_b)
    storage.gate.set()  # A hoàn tất put SAU khi B đã commit.
    thread.join(10)

    assert isinstance(outcome["a"], LibraryError) and outcome["a"].code == "UPLOAD_ITEM_CONFLICT"
    photo = db.one("SELECT * FROM photos WHERE photo_id = %s", (result_b["photo"]["photoId"],))
    row = item_row(db, item)
    assert row["attempt_id"] != attempt_a and row["status"] == "STORED"
    assert storage.objects[photo["storage_key"]][0] == data_b  # Byte trong Storage đúng của B.
    assert row["content_sha256"] == sha(data_b) and photo["thumbnail_key"] in storage.objects
    assert not any(str(attempt_a) in key for key in storage.objects)  # Key của A đã được dọn.
    usage = quota(service, owner)
    assert (usage["usedBytes"], usage["reservedBytes"]) == (len(data_b), 0)
    assert db.one("SELECT count(*) AS n FROM image_jobs WHERE photo_id = %s", (photo["photo_id"],))["n"] == 3
    tasks = db.all("SELECT status FROM upload_cleanup_tasks WHERE item_id = %s", (item,))
    assert sorted(t["status"] for t in tasks) == ["DONE", "DONE"]


def test_lost_commit_response_keeps_files_and_counts_quota_once(db, monkeypatch):
    """Commit đã thành công nhưng lời gọi báo lỗi DB: không được dọn tệp hay trả quota."""
    storage = SlowStorage()
    service = make_service(db, storage)
    owner = db.seed_owner()
    data = jpeg()
    request_id, item = reserve(service, owner, len(data))
    original_commit = service._commit_item

    def commit_then_lose_response(*args, **kwargs):
        original_commit(*args, **kwargs)
        raise psycopg.OperationalError("giả lập mất kết nối sau COMMIT")

    monkeypatch.setattr(service, "_commit_item", commit_then_lose_response)
    result = upload(service, owner, request_id, item, data)
    monkeypatch.undo()
    photo = db.one("SELECT * FROM photos WHERE photo_id = %s", (result["photo"]["photoId"],))
    assert storage.objects[photo["storage_key"]][0] == data and storage.delete_counts == {}
    assert quota(service, owner)["usedBytes"] == len(data)
    replay = upload(service, owner, request_id, item, data)
    assert replay["photo"]["photoId"] == result["photo"]["photoId"]
    assert quota(service, owner)["usedBytes"] == len(data)


def test_db_error_before_commit_cleans_own_files_only(db, monkeypatch):
    from api.library import repository

    storage = SlowStorage()
    service = make_service(db, storage)
    owner = db.seed_owner()
    data = jpeg()
    request_id, item = reserve(service, owner, len(data))

    def broken(*args, **kwargs):
        raise psycopg.OperationalError("giả lập lỗi trước COMMIT")

    monkeypatch.setattr(repository, "insert_photo_and_jobs", broken)
    with pytest.raises(LibraryError) as error:
        upload(service, owner, request_id, item, data)
    monkeypatch.undo()
    assert error.value.code == "DATABASE_UNAVAILABLE" and error.value.retryable
    assert storage.objects == {} and item_row(db, item)["status"] == "FAILED"
    assert quota(service, owner)["reservedBytes"] == 0
    assert upload(service, owner, request_id, item, data)["photo"]["name"] == "anh.jpg"
    assert quota(service, owner)["usedBytes"] == len(data)


def test_abandoned_upload_is_fenced_then_cleaned(db):
    """Tiến trình chết sau khi ghi Storage, trước commit: reaper rào mục rồi dọn và trả giữ chỗ."""
    storage = SlowStorage()
    service = make_service(db, storage, stale=1, lease=1)
    owner = db.seed_owner()
    data = jpeg()
    request_id, item = reserve(service, owner, len(data))
    claimed, attempt = service._claim_item(owner, request_id, item, len(data), sha(data))
    storage.put(claimed["storage_key"], io.BytesIO(data), "image/jpeg")  # Ghi xong rồi "chết".
    time.sleep(2.2)  # Quá stale (1 s) + lease (1 s) theo giờ DB.
    assert make_service(db, storage, stale=1, lease=1).cleanup.run_once() >= 1  # Tiến trình mới.
    row = item_row(db, item)
    assert (row["status"], row["reserved_bytes"]) == ("FAILED", 0) and storage.objects == {}
    from api.library.images import check_image

    checked = check_image(io.BytesIO(data), declared_name="anh.jpg", max_pixels=10**7)
    with pytest.raises(LibraryError) as error:  # Lượt cũ quay lại commit muộn: bị từ chối.
        service._commit_item(owner, request_id, claimed, attempt, checked, None, sha(data))
    assert error.value.code == "UPLOAD_ITEM_CONFLICT"
    assert db.one("SELECT count(*) AS n FROM photos WHERE owner_id = %s", (owner,))["n"] == 0


def test_cleanup_never_deletes_key_referenced_by_photo(db):
    storage = SlowStorage()
    service = make_service(db, storage)
    owner = db.seed_owner()
    data = jpeg()
    request_id, item = reserve(service, owner, len(data))
    photo = upload(service, owner, request_id, item, data)["photo"]
    key = db.one("SELECT storage_key FROM photos WHERE photo_id = %s", (photo["photoId"],))["storage_key"]
    stray = uuid4()
    with db.connect() as conn:  # Việc dọn lạ trỏ nhầm vào key đang dùng (phòng thủ).
        conn.execute(
            """INSERT INTO upload_cleanup_tasks (attempt_id, owner_id, item_id, object_keys, status, next_attempt_at)
               VALUES (%s, %s, %s, %s, 'PENDING', clock_timestamp())""",
            (stray, owner, item, [key]),
        )
    service.cleanup.run_once()
    assert key in storage.objects and storage.delete_counts.get(key) is None
    assert db.one("SELECT status FROM upload_cleanup_tasks WHERE attempt_id = %s", (stray,))["status"] == "DONE"


# --------------------------------------------------------------------------- P1-3


def failed_put_with_stuck_cleanup(db, storage, service):
    owner = db.seed_owner()
    data = jpeg()
    request_id, item = reserve(service, owner, len(data))
    storage.fail_puts.add("original.jpg")
    storage.fail_deletes = True
    with pytest.raises(LibraryError) as error:
        upload(service, owner, request_id, item, data)
    assert error.value.code == "STORAGE_UNAVAILABLE"
    storage.fail_puts.clear()
    return owner, request_id, item, data


def test_cleanup_pending_recovers_after_restart_and_releases_once(db):
    storage = SlowStorage()
    service = make_service(db, storage, backoff=(1,))
    owner, request_id, item, data = failed_put_with_stuck_cleanup(db, storage, service)
    row = item_row(db, item)
    assert (row["status"], row["reserved_bytes"]) == ("CLEANUP_PENDING", len(data))
    with pytest.raises(LibraryError) as error:  # Storage vẫn lỗi: gửi lại báo 503, giữ chỗ còn nguyên.
        upload(service, owner, request_id, item, data)
    assert error.value.status_code == 503
    task = db.one("SELECT * FROM upload_cleanup_tasks WHERE item_id = %s", (item,))
    assert task["status"] == "PENDING" and task["attempt_count"] >= 2 and task["next_attempt_at"] is not None
    assert quota(service, owner)["reservedBytes"] == len(data)

    storage.fail_deletes = False  # Storage hồi phục; tiến trình API cũ đã tắt.
    time.sleep(1.2)
    restarted = make_service(db, storage, backoff=(1,))
    assert restarted.cleanup.run_once() == 1
    assert restarted.cleanup.run_once() == 0  # Chạy lại không có việc, không trả quota lần hai.
    row = item_row(db, item)
    assert (row["status"], row["reserved_bytes"]) == ("FAILED", 0)
    usage = quota(restarted, owner)
    assert (usage["usedBytes"], usage["reservedBytes"]) == (0, 0)
    stored = upload(restarted, owner, request_id, item, data)  # Mục retry được.
    assert stored["quota"]["usedBytes"] == len(data) and stored["quota"]["reservedBytes"] == 0


def test_two_reapers_process_same_task_once(db):
    storage = SlowStorage()
    service = make_service(db, storage)
    owner, request_id, item, data = failed_put_with_stuck_cleanup(db, storage, service)
    attempt = item_row(db, item)["attempt_id"]
    storage.fail_deletes = False
    storage.delete_delay = 0.3
    reapers = [make_service(db, storage).cleanup for _ in range(2)]
    barrier = threading.Barrier(2)
    results = []

    def run(reaper):
        barrier.wait()
        results.append(reaper.process(attempt, force=True))

    threads = [threading.Thread(target=run, args=(r,)) for r in reapers]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(10)
    assert sorted(results) == [False, True]
    assert all(count == 1 for count in storage.delete_counts.values()) and len(storage.delete_counts) == 2
    assert item_row(db, item)["reserved_bytes"] == 0
    assert quota(service, owner)["reservedBytes"] == 0


def test_old_attempt_cleanup_does_not_touch_new_attempt(db):
    storage = SlowStorage()
    service = make_service(db, storage, stale=1, lease=1)
    owner = db.seed_owner()
    data_a, data_b = same_size_pair()
    request_id, item = reserve(service, owner, len(data_a))
    claimed_a, attempt_a = service._claim_item(owner, request_id, item, len(data_a), sha(data_a))
    storage.put(claimed_a["storage_key"], io.BytesIO(data_a), "image/jpeg")
    time.sleep(1.2)
    result_b = upload(service, owner, request_id, item, data_b)  # B tiếp quản, A còn việc dọn cũ.
    time.sleep(1.0)
    service.cleanup.run_once()
    photo = db.one("SELECT * FROM photos WHERE photo_id = %s", (result_b["photo"]["photoId"],))
    assert storage.objects[photo["storage_key"]][0] == data_b and photo["thumbnail_key"] in storage.objects
    assert claimed_a["storage_key"] not in storage.objects
    assert item_row(db, item)["status"] == "STORED"
    assert quota(service, owner) == {**quota(service, owner), "usedBytes": len(data_b), "reservedBytes": 0}
    assert db.one("SELECT status FROM upload_cleanup_tasks WHERE attempt_id = %s", (attempt_a,))["status"] == "DONE"


def test_background_cleanup_runs_from_router_lifespan(db):
    storage = SlowStorage()
    service = make_service(db, storage, backoff=(1,), interval=0.2)
    owner, request_id, item, data = failed_put_with_stuck_cleanup(db, storage, service)
    storage.fail_deletes = False
    with TestClient(build_app(service, run_cleanup=True)):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline and item_row(db, item)["status"] == "CLEANUP_PENDING":
            time.sleep(0.2)
    assert item_row(db, item)["status"] == "FAILED"  # Không cần người dùng gửi lại.
    assert quota(service, owner)["reservedBytes"] == 0
