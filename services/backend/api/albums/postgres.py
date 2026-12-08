"""Repository for migration 004. Auth, photo checks and RequestStore are injected."""

from contextlib import contextmanager

import psycopg
from psycopg.rows import tuple_row

from .domain import Album, AlbumError, AlbumSummary


class PostgresUnitOfWork:
    def __init__(self, connect):
        """connect() returns a fresh idle psycopg connection (or a pool context)."""
        self.connect = connect

    @contextmanager
    def transaction(self, *, read_only=False):
        try:
            with self.connect() as connection:
                with connection.transaction():
                    if read_only:
                        # Read pages share a snapshot; write requests use READ COMMITTED
                        # so a waiter sees the request committed by the lock holder.
                        connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
                    else:
                        connection.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED, READ WRITE")
                    yield connection
        except psycopg.Error:
            raise AlbumError("ALBUM_STORAGE_ERROR", "Không thể truy cập dữ liệu album.", 503, True) from None

    @contextmanager
    def savepoint(self, transaction):
        with transaction.transaction():
            yield


def _rows(transaction, query, parameters):
    # A composition root may use dict_row; repository queries require tuples.
    with transaction.cursor(row_factory=tuple_row) as cursor:
        cursor.execute(query, parameters)
        return cursor.fetchall()


class PostgresAlbumRepository:
    def name_exists(self, owner_id, name, transaction):
        return bool(_rows(transaction, "SELECT 1 FROM albums WHERE owner_id=%s AND name=%s",
                          (owner_id, name)))

    def insert(self, album, transaction):
        try:
            transaction.execute(
                "INSERT INTO albums (album_id,owner_id,name,created_at) VALUES (%s,%s,%s,%s)",
                (album.album_id, album.owner_id, album.name, album.created_at),
            )
        except psycopg.errors.UniqueViolation as error:
            if error.diag.constraint_name == "albums_owner_name_unique":
                raise AlbumError("ALBUM_NAME_EXISTS", "Tên album đã tồn tại.", 409) from None
            raise

    def add_photo(self, owner_id, album_id, photo_id, added_at, transaction):
        rows = _rows(transaction,
                     "INSERT INTO album_photos (album_id,photo_id,added_at) "
                     "SELECT album_id,%s,%s FROM albums WHERE owner_id=%s AND album_id=%s "
                     "ON CONFLICT (album_id,photo_id) DO NOTHING RETURNING album_id",
                     (photo_id, added_at, owner_id, album_id))
        if not rows and self.get(owner_id, album_id, transaction) is None:
            raise AlbumError("ALBUM_NOT_FOUND", "Không tìm thấy album.", 404)
        return bool(rows)

    def lock_album(self, owner_id, album_id, transaction):
        # Xung đột với DELETE album: thêm/gỡ chờ xóa commit rồi thấy album không còn,
        # thay vì lỗi FK ở giữa lô; không chặn đọc và không đụng bảng ảnh.
        return bool(_rows(transaction, "SELECT 1 FROM albums WHERE owner_id=%s AND album_id=%s "
                                       "FOR NO KEY UPDATE", (owner_id, album_id)))

    def rename(self, owner_id, album_id, name, transaction):
        try:
            rows = _rows(transaction, "UPDATE albums SET name=%s WHERE owner_id=%s AND album_id=%s "
                                      "RETURNING album_id", (name, owner_id, album_id))
        except psycopg.errors.UniqueViolation as error:
            # Hai lần đổi tên đồng thời: lần commit sau gặp ràng buộc và bị từ chối.
            if error.diag.constraint_name == "albums_owner_name_unique":
                raise AlbumError("ALBUM_NAME_EXISTS", "Tên album đã tồn tại.", 409) from None
            raise
        return bool(rows)

    def delete(self, owner_id, album_id, transaction):
        # album_photos có ON DELETE CASCADE; ảnh gốc và quota thuộc bảng của Phúc, không bị chạm.
        return bool(_rows(transaction, "DELETE FROM albums WHERE owner_id=%s AND album_id=%s "
                                       "RETURNING album_id", (owner_id, album_id)))

    def remove_photo(self, owner_id, album_id, photo_id, transaction):
        return bool(_rows(transaction,
                          "DELETE FROM album_photos p USING albums a "
                          "WHERE p.album_id=a.album_id AND a.owner_id=%s AND a.album_id=%s "
                          "AND p.photo_id=%s RETURNING p.photo_id",
                          (owner_id, album_id, photo_id)))

    _summary = (
        "SELECT a.album_id,a.owner_id,a.name,a.created_at,"
        "(SELECT count(*) FROM album_photos p WHERE p.album_id=a.album_id),"
        "(SELECT photo_id FROM album_photos p WHERE p.album_id=a.album_id "
        "ORDER BY added_at,photo_id LIMIT 1) FROM albums a "
    )

    @staticmethod
    def _summary_from_row(row):
        return AlbumSummary(Album(*row[:4]), row[4], row[5])

    def get(self, owner_id, album_id, transaction):
        rows = _rows(transaction, self._summary + "WHERE a.owner_id=%s AND a.album_id=%s",
                     (owner_id, album_id))
        return self._summary_from_row(rows[0]) if rows else None

    def list(self, owner_id, offset, limit, transaction):
        rows = _rows(transaction, self._summary + "WHERE a.owner_id=%s "
                     "ORDER BY a.created_at DESC,a.album_id LIMIT %s OFFSET %s",
                     (owner_id, limit, offset))
        return [self._summary_from_row(row) for row in rows]

    def photo_ids(self, owner_id, album_id, offset, limit, transaction):
        rows = _rows(transaction,
                     "SELECT p.photo_id FROM album_photos p JOIN albums a USING(album_id) "
                     "WHERE a.owner_id=%s AND a.album_id=%s "
                     "ORDER BY p.added_at,p.photo_id LIMIT %s OFFSET %s",
                     (owner_id, album_id, limit, offset))
        return [row[0] for row in rows]

