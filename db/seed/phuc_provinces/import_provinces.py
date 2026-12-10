"""Kiểm tra và nạp ranh giới tỉnh/thành vào bảng provinces (migration 003).

Chủ: Ngọc Phúc. GeoJSON thật (HDX COD-AB v02) tạo bằng prepare_hdx.py vào demo/private, không đưa vào Git (xem README).
Đầu vào:
  --geojson  FeatureCollection, mỗi feature là Polygon/MultiPolygon WGS 84 (EPSG:4326).
  --manifest JSON gồm source, version, license, retrieved_at, code_property, name_property.
Mặc định chỉ kiểm tra (dry-run). --apply mới ghi DB, đọc DSN từ biến PROVINCES_DATABASE_URL,
dùng upsert nên chạy lại được. Không tự suy địa giới; dữ liệu không đạt kiểm tra thì dừng.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from collections.abc import Mapping
from pathlib import Path

REQUIRED_MANIFEST = ("source", "version", "license", "retrieved_at", "code_property", "name_property")
CODE = re.compile(r"^[A-Za-z0-9_-]{1,20}$")


class InvalidProvinces(ValueError):
    pass


def _positions(geometry: dict):
    kind = geometry.get("type")
    coordinates = geometry.get("coordinates")
    if kind == "Polygon":
        polygons = [coordinates]
    elif kind == "MultiPolygon":
        polygons = coordinates
    else:
        raise InvalidProvinces(f"Hình học {kind!r} không phải Polygon/MultiPolygon.")
    if not isinstance(polygons, list) or not polygons:
        raise InvalidProvinces("Thiếu tọa độ.")
    for polygon in polygons:
        for ring in polygon:
            if len(ring) < 4 or ring[0] != ring[-1]:
                raise InvalidProvinces("Vòng đa giác phải khép kín và có ít nhất 4 điểm.")
            yield from ring


def validate(collection: dict, manifest: dict) -> list[tuple[str, str, str]]:
    """Trả danh sách (code, name, geojson geometry) đã kiểm tra; lỗi thì ném InvalidProvinces."""
    missing = [key for key in REQUIRED_MANIFEST if not str(manifest.get(key) or "").strip()]
    if missing:
        raise InvalidProvinces(f"Manifest thiếu: {', '.join(missing)}.")
    if collection.get("type") != "FeatureCollection" or not collection.get("features"):
        raise InvalidProvinces("Cần FeatureCollection có ít nhất một feature.")
    crs = (collection.get("crs") or {}).get("properties", {}).get("name", "EPSG:4326")
    if "4326" not in crs and "CRS84" not in crs:
        raise InvalidProvinces(f"Hệ tọa độ {crs} không phải WGS 84.")
    rows, seen = [], set()
    for index, feature in enumerate(collection["features"]):
        props = feature.get("properties") or {}
        code = str(props.get(manifest["code_property"]) or "").strip()
        name = str(props.get(manifest["name_property"]) or "").strip()
        if not CODE.fullmatch(code):
            raise InvalidProvinces(f"Feature {index}: mã {code!r} không hợp lệ.")
        if code in seen:
            raise InvalidProvinces(f"Mã {code} bị trùng.")
        if not name or len(name) > 255:
            raise InvalidProvinces(f"Feature {index}: tên không hợp lệ.")
        geometry = feature.get("geometry") or {}
        for point in _positions(geometry):
            lon, lat = float(point[0]), float(point[1])
            if not (math.isfinite(lon) and math.isfinite(lat) and -180 <= lon <= 180 and -90 <= lat <= 90):
                raise InvalidProvinces(f"Mã {code}: tọa độ ngoài phạm vi WGS 84.")
        seen.add(code)
        rows.append((code, name, json.dumps(geometry)))
    return rows


# An Giang (91) trong bản v02 có một vòng tự chạm tại 104.578, 10.172 nên không qua CHECK ST_IsValid.
# Chỉ nhận bản ST_MakeValid khi diện tích không đổi; hình sai thật giữ nguyên để CHECK từ chối.
UPSERT = """WITH source AS (SELECT ST_Multi(ST_SetSRID(ST_GeomFromGeoJSON(%(geometry)s), 4326)) AS raw),
repaired AS (SELECT raw, CASE WHEN ST_IsValid(raw) THEN raw
    ELSE ST_Multi(ST_CollectionExtract(ST_MakeValid(raw), 3)) END AS valid FROM source)
INSERT INTO provinces (province_code, name, boundary)
SELECT %(code)s, %(name)s, CASE WHEN abs(ST_Area(valid) - ST_Area(raw)) < 1e-9 THEN valid ELSE raw END
FROM repaired
ON CONFLICT (province_code) DO UPDATE SET name = EXCLUDED.name, boundary = EXCLUDED.boundary
RETURNING (SELECT NOT ST_IsValid(raw) FROM source) AS repaired"""


def apply(conn, rows) -> int:
    """Ghi trong một giao dịch; PostGIS kiểm ST_IsValid qua CHECK của bảng."""
    repaired_codes = []
    with conn.transaction():
        for row in rows:
            result = conn.execute(UPSERT, dict(zip(("code", "name", "geometry"), row, strict=True))).fetchone()
            repaired = result["repaired"] if isinstance(result, Mapping) else result[0]
            if repaired:
                repaired_codes.append(row[0])
    if repaired_codes:
        print(f"Đã sửa hình học không hợp lệ: {', '.join(repaired_codes)}.")
    return len(rows)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--geojson", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    try:
        rows = validate(
            json.loads(args.geojson.read_text(encoding="utf-8")),
            json.loads(args.manifest.read_text(encoding="utf-8")),
        )
    except (OSError, json.JSONDecodeError, InvalidProvinces, TypeError, ValueError) as exc:
        print(f"Dữ liệu tỉnh không hợp lệ: {exc}", file=sys.stderr)
        return 2
    print(f"Đạt kiểm tra: {len(rows)} tỉnh/thành.")
    if not args.apply:
        return 0
    url = os.environ.get("PROVINCES_DATABASE_URL")
    if not url:
        print("Thiếu PROVINCES_DATABASE_URL; không ghi DB.", file=sys.stderr)
        return 2
    import psycopg

    with psycopg.connect(url) as conn:
        print(f"Đã ghi {apply(conn, rows)} tỉnh/thành.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
