"""Repository/transaction tests on a disposable schema in the configured test DB."""

from contextlib import contextmanager
from datetime import datetime, timezone
import os
from pathlib import Path
from uuid import UUID, uuid4

import pytest

from api.albums.domain import Album, AlbumError
from .conftest import OWNER_A, OWNER_B, PHOTO_A, PHOTO_B


@pytest.fixture
def postgres_album():
    if not os.environ.get("TEST_DATABASE_URL"):
        pytest.skip("TEST_DATABASE_URL is not configured")
    import psycopg
    from psycopg import sql
    from psycopg.rows import dict_row
    from api.albums.postgres import PostgresAlbumRepository, PostgresUnitOfWork

    schema = "album_repository_test_" + uuid4().hex
    root = Path(__file__).resolve().parents[4]
    with psycopg.connect(os.environ["TEST_DATABASE_URL"], autocommit=True,
                         row_factory=dict_row) as connection:
        connection.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        try:
            connection.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
            with connection.transaction():
                connection.execute((root / "db/migrations/004_albums.sql").read_text(encoding="utf-8"),
                                   prepare=False)

            @contextmanager
            def connect():
                yield connection

            yield connection, PostgresAlbumRepository(), PostgresUnitOfWork(connect)
        finally:
            connection.execute("SET search_path TO public")
            connection.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))


def make_album(owner=OWNER_A, name="Du lịch"):
    return Album(uuid4(), owner, name, datetime(2026, 12, 2, tzinfo=timezone.utc))


def test_postgres_owner_scope_case_sensitive_unique_and_paging(postgres_album):
    _, repository, uow = postgres_album
    albums = [make_album(), make_album(name="du lịch"), make_album(owner=OWNER_B)]
    with uow.transaction() as tx:
        for album in albums:
            repository.insert(album, tx)
        repository.add_photo(OWNER_A, albums[0].album_id, PHOTO_A, albums[0].created_at, tx)
        repository.add_photo(OWNER_A, albums[0].album_id, PHOTO_A, albums[0].created_at, tx)
    with uow.transaction(read_only=True) as tx:
        summary = repository.get(OWNER_A, albums[0].album_id, tx)
        assert summary.photo_count == 1 and summary.cover_photo_id == PHOTO_A
        assert repository.get(OWNER_B, albums[0].album_id, tx) is None
        assert repository.photo_ids(OWNER_B, albums[0].album_id, 0, 30, tx) == []
        rows = repository.list(OWNER_A, 0, 1, tx) + repository.list(OWNER_A, 1, 1, tx)
        assert [row.album.album_id for row in rows] == sorted(a.album_id for a in albums[:2])
    with pytest.raises(AlbumError) as caught:
        with uow.transaction() as tx:
            repository.insert(make_album(), tx)
    assert caught.value.code == "ALBUM_NAME_EXISTS"
    with uow.transaction(read_only=True) as tx:
        assert len(repository.list(OWNER_A, 0, 30, tx)) == 2


def test_postgres_savepoint_rolls_back_album_links_but_preserves_outer_work(postgres_album):
    _, repository, uow = postgres_album
    survivor, rolled_back = make_album(name="Giữ"), make_album(name="Rollback")
    with uow.transaction() as tx:
        repository.insert(survivor, tx)
        with pytest.raises(RuntimeError):
            with uow.savepoint(tx):
                repository.insert(rolled_back, tx)
                repository.add_photo(OWNER_A, rolled_back.album_id, PHOTO_A, rolled_back.created_at, tx)
                repository.add_photo(OWNER_A, rolled_back.album_id, PHOTO_B, rolled_back.created_at, tx)
                raise RuntimeError("Injected second-link failure")
    with uow.transaction(read_only=True) as tx:
        assert repository.get(OWNER_A, rolled_back.album_id, tx) is None
        assert repository.get(OWNER_A, survivor.album_id, tx) is not None
        assert repository.photo_ids(OWNER_A, rolled_back.album_id, 0, 30, tx) == []


def test_postgres_write_isolation_and_read_snapshot(postgres_album):
    connection, _, uow = postgres_album
    with uow.transaction() as tx:
        assert tx is connection
        assert tx.execute("SHOW transaction_isolation").fetchone()["transaction_isolation"] == "read committed"
    with uow.transaction(read_only=True) as tx:
        assert tx.execute("SHOW transaction_isolation").fetchone()["transaction_isolation"] == "repeatable read"
        assert tx.execute("SHOW transaction_read_only").fetchone()["transaction_read_only"] == "on"


def test_postgres_link_order_and_foreign_owner_mutation_is_denied(postgres_album):
    _, repository, uow = postgres_album
    album = make_album()
    photo_ids = [UUID(int=number + 100) for number in range(31)]
    with uow.transaction() as tx:
        repository.insert(album, tx)
        for photo_id in reversed(photo_ids):
            repository.add_photo(OWNER_A, album.album_id, photo_id, album.created_at, tx)
    with pytest.raises(AlbumError) as caught:
        with uow.transaction() as tx:
            repository.add_photo(OWNER_B, album.album_id, PHOTO_B, album.created_at, tx)
    assert caught.value.status == 404
    with uow.transaction(read_only=True) as tx:
        assert repository.photo_ids(OWNER_A, album.album_id, 0, 30, tx) == photo_ids[:30]
        assert repository.photo_ids(OWNER_A, album.album_id, 30, 30, tx) == photo_ids[30:]
        assert repository.get(OWNER_A, album.album_id, tx).photo_count == 31
