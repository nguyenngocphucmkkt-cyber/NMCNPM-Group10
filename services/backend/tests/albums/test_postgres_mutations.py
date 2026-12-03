"""U012 đổi tên, U013 thêm/gỡ ảnh, U014 xóa album trên PostgreSQL thật.

Mỗi giao dịch mở một kết nối riêng trong schema tạm để thử tranh chấp thật giữa
hai giao dịch. RequestStore bền vững của Cương chưa có, nên test dùng một bảng
request tối giản trong schema tạm; bảng này không phải migration của dự án.
"""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
import os
from pathlib import Path
import time
from uuid import UUID, uuid4

import pytest

from api.albums.domain import AlbumError, request_fingerprint
from api.albums.ports import RequestRecord
from .conftest import OWNER_A, OWNER_B, PHOTO_A, PHOTO_B, PHOTO_UNPROCESSED, PhotoCatalog


PHOTO_A2 = UUID("00000000-0000-4000-8000-000000000024")
NOW = datetime(2026, 12, 2, 2, tzinfo=timezone.utc)


class PgTestRequestStore:
    """Chỉ phục vụ test: khóa (owner, requestId) bằng khóa chính, kể cả khi chưa tồn tại."""

    def begin(self, owner_id, request_id, operation_input, transaction):
        from psycopg.types.json import Jsonb

        fingerprint = request_fingerprint(operation_input)
        inserted = transaction.execute(
            "INSERT INTO album_test_requests (owner_id,request_id,fingerprint,operation_input) "
            "VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING RETURNING 1",
            (owner_id, request_id, fingerprint, Jsonb(operation_input))).fetchall()
        if inserted:
            return RequestRecord(owner_id, request_id, fingerprint, deepcopy(operation_input))
        stored = transaction.execute(
            "SELECT fingerprint,operation_input,result,http_status FROM album_test_requests "
            "WHERE owner_id=%s AND request_id=%s FOR UPDATE", (owner_id, request_id)).fetchone()
        if stored[0] != fingerprint or stored[1] != operation_input:
            raise AlbumError("IDEMPOTENCY_CONFLICT", "requestId đã dùng cho đầu vào khác.", 409)
        if stored[2] is None:
            raise AlbumError("REQUEST_IN_PROGRESS", "Yêu cầu chưa hoàn tất.", 409, True)
        return RequestRecord(owner_id, request_id, stored[0], stored[1], stored[2], stored[3])

    def save(self, record, transaction):
        from psycopg.types.json import Jsonb

        updated = transaction.execute(
            "UPDATE album_test_requests SET result=%s,http_status=%s "
            "WHERE owner_id=%s AND request_id=%s AND result IS NULL",
            (Jsonb(record.result), record.http_status, record.owner_id, record.request_id))
        assert updated.rowcount == 1


@dataclass
class PgRig:
    service: object
    repository: object
    uow: object
    photos: PhotoCatalog
    connect: object
    application_name: str

    def scalar(self, query, parameters=()):
        with self.connect() as connection:
            return connection.execute(query, parameters).fetchone()[0]

    def links(self):
        with self.connect() as connection:
            return set(connection.execute("SELECT album_id,photo_id FROM album_photos").fetchall())

    def names(self):
        with self.connect() as connection:
            return dict(connection.execute("SELECT album_id,name FROM albums").fetchall())

    def stored_status(self, owner_id, request_id):
        return self.scalar("SELECT http_status FROM album_test_requests WHERE owner_id=%s AND request_id=%s",
                           (owner_id, request_id))

    def wait_until_blocked(self, future):
        """Chờ tới khi giao dịch thứ hai thực sự đứng chờ khóa của giao dịch thứ nhất."""
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            assert not future.done(), future.result()
            if self.scalar("SELECT count(*) FROM pg_stat_activity "
                           "WHERE application_name=%s AND wait_event_type='Lock'",
                           (self.application_name,)):
                return
            time.sleep(0.02)
        raise AssertionError("Giao dịch thứ hai không chờ khóa")


@pytest.fixture
def pg_rig():
    dsn = os.environ.get("TEST_DATABASE_URL")
    if not dsn:
        pytest.skip("TEST_DATABASE_URL is not configured")
    import psycopg
    from psycopg import sql
    from api.albums.postgres import PostgresAlbumRepository, PostgresUnitOfWork
    from api.albums.service import AlbumService

    schema = "album_mutation_test_" + uuid4().hex
    application_name = schema[:63]
    root = Path(__file__).resolve().parents[4]

    def connect():
        return psycopg.connect(dsn, autocommit=True, options=f"-c search_path={schema}",
                               application_name=application_name)

    with psycopg.connect(dsn, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        try:
            with connect() as connection, connection.transaction():
                connection.execute((root / "db/migrations/004_albums.sql").read_text(encoding="utf-8"),
                                   prepare=False)
                connection.execute(
                    "CREATE TABLE album_test_requests (owner_id uuid, request_id uuid, fingerprint text NOT NULL,"
                    " operation_input jsonb NOT NULL, result jsonb, http_status int,"
                    " PRIMARY KEY (owner_id, request_id))")
            photos = PhotoCatalog()
            photos.photos[PHOTO_A2] = (OWNER_A, "ACTIVE", "SUCCEEDED")
            repository = PostgresAlbumRepository()
            uow = PostgresUnitOfWork(connect)
            service = AlbumService(repository, photos, PgTestRequestStore(), uow, clock=lambda: NOW)
            yield PgRig(service, repository, uow, photos, connect, application_name)
        finally:
            admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))


def create(rig, name="Du lịch", photos=(), owner=OWNER_A):
    return UUID(rig.service.create_album(owner, name, uuid4(), list(photos))["album"]["albumId"])


def expect_error(code, status, call, *args):
    with pytest.raises(AlbumError) as caught:
        call(*args)
    assert (caught.value.code, caught.value.status) == (code, status)


def test_pg_u012_rename_rules_owner_scope_and_stored_failure(pg_rig):
    album = create(pg_rig, photos=[PHOTO_A])
    create(pg_rig, "Đà Lạt")
    create(pg_rig, "Hội An", owner=OWNER_B)
    request = uuid4()
    expect_error("ALBUM_NAME_EXISTS", 409, pg_rig.service.rename_album, OWNER_A, album, " Đà Lạt ", request)
    assert pg_rig.stored_status(OWNER_A, request) == 409
    assert pg_rig.names()[album] == "Du lịch"
    # NUL không lưu được trong text/jsonb: bị từ chối 422 trước khi giữ requestId, không thành 503.
    nul_request = uuid4()
    expect_error("INVALID_ALBUM_NAME", 422, pg_rig.service.rename_album, OWNER_A, album, "a\x00b", nul_request)
    expect_error("INVALID_ALBUM_NAME", 422, pg_rig.service.create_album, OWNER_A, "a\x00b", nul_request)
    assert pg_rig.scalar("SELECT count(*) FROM album_test_requests WHERE request_id=%s", (nul_request,)) == 0
    expect_error("ALBUM_NOT_FOUND", 404, pg_rig.service.rename_album, OWNER_B, album, "Mới", uuid4())
    for name in ("Du lịch", "đà lạt", "Da Lat", "Hội An", "ắ" * 255):
        assert pg_rig.service.rename_album(OWNER_A, album, name, uuid4())["album"]["name"] == name
    assert pg_rig.names()[album] == "ắ" * 255
    assert pg_rig.links() == {(album, PHOTO_A)}


def test_pg_u012_concurrent_rename_is_stopped_by_unique_constraint(pg_rig):
    first, second = create(pg_rig, "Một"), create(pg_rig, "Hai")
    request = uuid4()
    with ThreadPoolExecutor(max_workers=1) as pool:
        with pg_rig.uow.transaction() as transaction:
            # Cả hai đều qua bước kiểm tra trước khi có bên nào commit.
            assert pg_rig.repository.rename(OWNER_A, first, "Chung", transaction)
            racing = pool.submit(pg_rig.service.rename_album, OWNER_A, second, "Chung", request)
            pg_rig.wait_until_blocked(racing)
        with pytest.raises(AlbumError) as caught:
            racing.result(timeout=10)
    assert caught.value.code == "ALBUM_NAME_EXISTS"
    assert pg_rig.names() == {first: "Chung", second: "Hai"}
    assert pg_rig.stored_status(OWNER_A, request) == 409


def test_pg_u014_delete_cascades_only_this_albums_links(pg_rig):
    album = create(pg_rig, photos=[PHOTO_A, PHOTO_UNPROCESSED])
    other = create(pg_rig, "Gia đình", [PHOTO_A])
    expect_error("ALBUM_NOT_FOUND", 404, pg_rig.service.delete_album, OWNER_B, album, uuid4())
    request = uuid4()
    first = pg_rig.service.delete_album(OWNER_A, album, request)
    assert first == {"requestId": str(request), "albumId": str(album)}
    assert pg_rig.names() == {other: "Gia đình"}
    assert pg_rig.links() == {(other, PHOTO_A)}
    assert pg_rig.service.delete_album(OWNER_A, album, request) == first
    expect_error("ALBUM_NOT_FOUND", 404, pg_rig.service.delete_album, OWNER_A, album, uuid4())


def test_pg_u013_add_rejects_foreign_or_unavailable_photo_atomically(pg_rig):
    album = create(pg_rig, photos=[PHOTO_A])
    added_at = pg_rig.scalar("SELECT added_at FROM album_photos WHERE photo_id=%s", (PHOTO_A,))
    pg_rig.photos.photos[PHOTO_UNPROCESSED] = (OWNER_A, "DELETING", "FAILED")
    for bad in (PHOTO_B, PHOTO_UNPROCESSED, UUID(int=999)):
        request = uuid4()
        expect_error("PHOTO_UNAVAILABLE", 404, pg_rig.service.add_photos, OWNER_A, album, [PHOTO_A2, bad], request)
        assert pg_rig.links() == {(album, PHOTO_A)}
        assert pg_rig.stored_status(OWNER_A, request) == 404
        calls = len(pg_rig.photos.calls)
        expect_error("PHOTO_UNAVAILABLE", 404, pg_rig.service.add_photos, OWNER_A, album, [PHOTO_A2, bad], request)
        assert len(pg_rig.photos.calls) == calls
    result = pg_rig.service.add_photos(OWNER_A, album, [PHOTO_A2, PHOTO_A], uuid4())
    assert (result["addedPhotoIds"], result["skippedPhotoIds"]) == ([str(PHOTO_A2)], [str(PHOTO_A)])
    assert pg_rig.links() == {(album, PHOTO_A), (album, PHOTO_A2)}
    assert pg_rig.scalar("SELECT added_at FROM album_photos WHERE photo_id=%s", (PHOTO_A,)) == added_at


def test_pg_u013_second_link_failure_rolls_back_whole_add(pg_rig):
    from api.albums.postgres import PostgresAlbumRepository

    class FailingRepository(PostgresAlbumRepository):
        def add_photo(self, owner_id, album_id, photo_id, added_at, transaction):
            linked = super().add_photo(owner_id, album_id, photo_id, added_at, transaction)
            if photo_id == PHOTO_A2:
                raise AlbumError("ALBUM_STORAGE_ERROR", "Lỗi ghi thử nghiệm.", 503, True)
            return linked

    album = create(pg_rig)
    pg_rig.service.repository = FailingRepository()
    request = uuid4()
    expect_error("ALBUM_STORAGE_ERROR", 503, pg_rig.service.add_photos, OWNER_A, album, [PHOTO_A, PHOTO_A2], request)
    assert pg_rig.links() == set()
    assert pg_rig.stored_status(OWNER_A, request) == 503


def test_pg_u013_remove_only_unlinks_and_respects_owner(pg_rig):
    album = create(pg_rig, photos=[PHOTO_A, PHOTO_UNPROCESSED])
    other = create(pg_rig, "Gia đình", [PHOTO_A])
    expect_error("ALBUM_NOT_FOUND", 404, pg_rig.service.remove_photos, OWNER_B, album, [PHOTO_A], uuid4())
    result = pg_rig.service.remove_photos(OWNER_A, album, [PHOTO_A, PHOTO_B], uuid4())
    assert (result["removedPhotoIds"], result["skippedPhotoIds"]) == ([str(PHOTO_A)], [str(PHOTO_B)])
    assert pg_rig.links() == {(album, PHOTO_UNPROCESSED), (other, PHOTO_A)}
    assert set(pg_rig.names()) == {album, other}


def test_pg_u013_add_waiting_on_concurrent_delete_reports_album_not_found(pg_rig):
    album = create(pg_rig)
    request = uuid4()
    with ThreadPoolExecutor(max_workers=1) as pool:
        with pg_rig.uow.transaction() as transaction:
            assert pg_rig.repository.delete(OWNER_A, album, transaction)
            racing = pool.submit(pg_rig.service.add_photos, OWNER_A, album, [PHOTO_A], request)
            pg_rig.wait_until_blocked(racing)
        with pytest.raises(AlbumError) as caught:
            racing.result(timeout=10)
    # Không biến thành lỗi FK/503: thao tác thấy album đã xóa và lưu 404 theo requestId.
    assert (caught.value.code, caught.value.status) == ("ALBUM_NOT_FOUND", 404)
    assert pg_rig.links() == set()
    assert pg_rig.stored_status(OWNER_A, request) == 404
