"""Real DB checks for the library read interface requested by the Search owner."""

from uuid import uuid4

import psycopg
import pytest

pytestmark = pytest.mark.integration

COLUMNS = {
    "photo_id",
    "owner_id",
    "lifecycle",
    "metadata_status",
    "ocr_status",
    "embedding_status",
    "uploaded_at",
    "captured_at",
    "province_code",
    "latitude",
    "longitude",
    "ocr_normalized",
    "embedding",
    "model_name",
    "model_version",
}


def test_projection_preserves_photo_state_and_excludes_storage_keys(db):
    owner, photo = db.seed_owner(), uuid4()
    with db.connect() as conn:
        conn.execute(
            "INSERT INTO photos(photo_id,owner_id,name,storage_key,format,size_bytes,width,height) "
            "VALUES (%s,%s,%s,%s,'jpg',100,10,10)",
            (photo, owner, str(photo) + ".jpg", f"{owner}/{photo}/original.jpg"),
        )
        row = conn.execute(
            "SELECT * FROM library_search_photos WHERE photo_id=%s", (photo,)
        ).fetchone()
        assert set(row) == COLUMNS
        assert row["owner_id"] == owner and row["lifecycle"] == "ACTIVE"
        assert (
            row["metadata_status"]
            == row["ocr_status"]
            == row["embedding_status"]
            == "PENDING"
        )
        assert row["captured_at"] is None and row["embedding"] is None
        conn.execute(
            "UPDATE photos SET metadata_status='SUCCEEDED' WHERE photo_id=%s", (photo,)
        )
        assert (
            conn.execute(
                "SELECT metadata_status FROM library_search_photos WHERE photo_id=%s",
                (photo,),
            ).fetchone()["metadata_status"]
            == "SUCCEEDED"
        )
    with pytest.raises(psycopg.errors.ObjectNotInPrerequisiteState), db.connect() as conn:
        conn.execute("DELETE FROM library_search_photos WHERE photo_id=%s", (photo,))
    assert (
        db.one("SELECT photo_id FROM photos WHERE photo_id=%s", (photo,))["photo_id"]
        == photo
    )


def test_projection_uses_invoker_permissions_and_has_no_client_grants(db):
    with db.connect() as conn:
        row = conn.execute(
            "SELECT reloptions FROM pg_class WHERE oid='library_search_photos'::regclass"
        ).fetchone()
        assert "security_invoker=true" in row["reloptions"]
        assert (
            conn.execute(
                "SELECT is_updatable FROM information_schema.views "
                "WHERE table_schema=current_schema() AND table_name='library_search_photos'"
            ).fetchone()["is_updatable"]
            == "NO"
        )
        for role in ("anon", "authenticated", "service_role"):
            if not conn.execute(
                "SELECT 1 FROM pg_roles WHERE rolname=%s", (role,)
            ).fetchone():
                continue
            privileges = conn.execute(
                "SELECT has_table_privilege(%s,%s,'SELECT') AS can_read, "
                "has_table_privilege(%s,%s,'UPDATE') AS can_write",
                (
                    role,
                    f"{db.schema}.library_search_photos",
                    role,
                    f"{db.schema}.library_search_photos",
                ),
            ).fetchone()
            assert privileges["can_read"] == (role == "service_role")
            assert privileges["can_write"] is False
