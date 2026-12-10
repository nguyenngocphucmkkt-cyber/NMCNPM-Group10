"""Kiểm tra importer bằng hình học TỔNG HỢP (không phải ranh giới thật).

Chạy: python -m pytest db/seed/phuc_provinces -q (dùng .venv của worker).
Ca PostGIS chỉ chạy khi có WORKER_TEST_DATABASE_URL.
"""

import copy
import json
import os
import secrets
import sys
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_provinces as importer  # noqa: E402

MANIFEST = {
    "source": "TONG HOP - fixture test",
    "version": "test-1",
    "license": "Không áp dụng (dữ liệu tự tạo cho test)",
    "retrieved_at": "2026-12-04",
    "code_property": "code",
    "name_property": "name",
}
SQUARE = {"type": "Polygon", "coordinates": [[[105, 20], [106, 20], [106, 21], [105, 21], [105, 20]]]}
COLLECTION = {
    "type": "FeatureCollection",
    "features": [{"type": "Feature", "properties": {"code": "T01", "name": "Vùng A"}, "geometry": SQUARE}],
}


def test_valid_collection():
    assert importer.validate(COLLECTION, MANIFEST)[0][:2] == ("T01", "Vùng A")


def test_android_catalog_matches_seed_source():
    seed_dir = Path(__file__).resolve().parent
    source = json.loads((seed_dir / "provinces.catalog.json").read_text(encoding="utf-8"))
    android = seed_dir.parents[2] / "android/app/src/main/assets/provinces.catalog.json"
    assert json.loads(android.read_text(encoding="utf-8")) == source


@pytest.mark.parametrize("result", [(True,), {"repaired": True}, (False,), {"repaired": False}])
def test_apply_reports_repairs_with_tuple_or_dict_rows(result, capsys):
    connection = SimpleNamespace(
        transaction=nullcontext,
        execute=lambda *args: SimpleNamespace(fetchone=lambda: result),
    )
    assert importer.apply(connection, importer.validate(COLLECTION, MANIFEST)) == 1
    repaired = result["repaired"] if isinstance(result, dict) else result[0]
    assert ("T01" in capsys.readouterr().out) == repaired


@pytest.mark.parametrize(
    "mutate",
    [
        lambda c, m: m.pop("license"),
        lambda c, m: c["features"].append(copy.deepcopy(c["features"][0])),
        lambda c, m: c["features"][0]["properties"].update(code="có dấu cách"),
        lambda c, m: c["features"][0].update(geometry={"type": "Point", "coordinates": [105, 20]}),
        lambda c, m: c["features"][0]["geometry"]["coordinates"][0].pop(),
        lambda c, m: c["features"][0]["geometry"]["coordinates"][0][1].__setitem__(1, 95),
        lambda c, m: c.update(crs={"type": "name", "properties": {"name": "EPSG:3405"}}),
    ],
)
def test_invalid_inputs_rejected(mutate):
    collection, manifest = copy.deepcopy(COLLECTION), copy.deepcopy(MANIFEST)
    mutate(collection, manifest)
    with pytest.raises(importer.InvalidProvinces):
        importer.validate(collection, manifest)


def test_dry_run_cli(tmp_path):
    (tmp_path / "p.geojson").write_text(json.dumps(COLLECTION), encoding="utf-8")
    (tmp_path / "m.json").write_text(json.dumps(MANIFEST), encoding="utf-8")
    assert importer.main(["--geojson", str(tmp_path / "p.geojson"), "--manifest", str(tmp_path / "m.json")]) == 0


@pytest.mark.integration
def test_apply_is_repeatable_and_postgis_checks_validity(capsys):
    url = os.environ.get("WORKER_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Chưa cấu hình WORKER_TEST_DATABASE_URL.")
    import psycopg

    schema = "test_prov_" + secrets.token_hex(5)
    with psycopg.connect(url, autocommit=True) as admin:
        admin.execute(f"CREATE SCHEMA {schema}")
    try:
        with psycopg.connect(url, options=f"-c search_path={schema},extensions,public") as conn:
            conn.execute(
                "CREATE TABLE provinces (province_code VARCHAR(20) PRIMARY KEY, name VARCHAR(255) NOT NULL,"
                " boundary geometry(MultiPolygon, 4326) NOT NULL CHECK (ST_IsValid(boundary)))"
            )
            rows = importer.validate(COLLECTION, MANIFEST)
            assert importer.apply(conn, rows) == 1
            assert importer.apply(conn, rows) == 1  # Chạy lại không nhân bản.
            assert conn.execute("SELECT count(*) FROM provinces").fetchone()[0] == 1
            # Nhánh tự chạm có diện tích bằng 0 được bỏ, phần đa giác vẫn giữ diện tích 4.
            spike = {"type": "Polygon", "coordinates": [
                [[0, 0], [2, 0], [2, 2], [1, 2], [1, 3], [1, 2], [0, 2], [0, 0]]
            ]}
            assert conn.execute("SELECT ST_IsValid(ST_GeomFromGeoJSON(%s))", (json.dumps(spike),)).fetchone()[0] is False
            assert importer.apply(conn, [("FIX", "Self-touching fixture", json.dumps(spike))]) == 1
            assert conn.execute(
                "SELECT ST_IsValid(boundary), ST_Area(boundary) FROM provinces WHERE province_code = 'FIX'"
            ).fetchone() == (True, 4.0)
            assert "FIX" in capsys.readouterr().out
            bow = {"type": "Polygon", "coordinates": [[[0, 0], [1, 1], [1, 0], [0, 1], [0, 0]]]}
            with pytest.raises(psycopg.errors.CheckViolation):
                importer.apply(conn, [("BAD", "Tự cắt", json.dumps(bow))])
    finally:
        with psycopg.connect(url, autocommit=True) as admin:
            admin.execute(f"DROP SCHEMA {schema} CASCADE")
