"""Prepare the pinned, attributed HDX province layer locally; never connect to a DB.

Raw geometry stays unchanged. VN48 becomes provinceCode 48 to match Search;
leading zeroes are preserved. Large source/GeoJSON files stay in demo/private.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

from import_provinces import validate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = HERE / "hdx-vnm-adm1-2026.source.json"


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def transform(collection: dict, expected_count: int) -> dict:
    """Add national two-digit codes without changing provider names or geometry."""
    if collection.get("type") != "FeatureCollection":
        raise ValueError("Source layer is not a FeatureCollection.")
    features = collection.get("features", [])
    if len(features) != expected_count:
        raise ValueError("Source province count differs from the pinned dataset.")
    for feature in features:
        props = feature["properties"]
        pcode = props.get("adm1_pcode", "")
        if not isinstance(pcode, str) or not re.fullmatch(r"VN[0-9]{2}", pcode):
            raise ValueError("Expected a provider P-code of the form VN plus two digits.")
        props["province_code"] = pcode[2:]
    return collection


def write_once(path: Path, raw: bytes) -> None:
    if path.exists():
        if path.read_bytes() != raw:
            raise ValueError(f"Existing file differs; keep it and choose another output: {path.name}")
        return
    with path.open("xb") as output:
        output.write(raw)


def assign_provider_codes(collection: dict, source: dict) -> None:
    mapping = source["provider_codes"]
    excluded = set(source["excluded_codes"])
    seen, retained = set(), []
    for feature in collection["features"]:
        props = feature["properties"]
        key = props["adm1_pcode"]
        if key in seen or (key not in mapping and key not in excluded):
            raise ValueError(f"Unexpected province identifier: {key}")
        seen.add(key)
        if key in mapping:
            if props[source["name_property"]] != mapping[key]["name"]:
                raise ValueError(f"Province name differs for {key}")
            props["province_code"] = mapping[key]["code"]
            retained.append(feature)
    if seen != set(mapping) | excluded:
        raise ValueError("Source is missing a pinned region")
    collection["features"] = retained


def prepare(archive: bytes, source: dict, output: Path) -> tuple[Path, Path]:
    if len(archive) != source["archive_size_bytes"] or digest(archive) != source["archive_sha256"]:
        raise ValueError("Archive does not match the pinned size/SHA-256.")
    with zipfile.ZipFile(io.BytesIO(archive)) as zipped:
        info = zipped.getinfo(source["layer"])
        if info.file_size > 64 * 1024 * 1024:
            raise ValueError("Province layer exceeds the size limit.")
        raw = zipped.read(info)
    if digest(raw) != source["layer_sha256"]:
        raise ValueError("Province layer does not match the pinned SHA-256.")
    collection = json.loads(raw)
    if "provider_codes" in source:
        assign_provider_codes(collection, source)
    else:
        collection = transform(collection, source["feature_count"])
    manifest = {
        "source": source["dataset_url"],
        "version": source["version"],
        "license": source["license"],
        "license_url": source["license_url"],
        "attribution": source["attribution"],
        "retrieved_at": source["retrieved_at"],
        "code_property": "province_code",
        "name_property": source.get("name_property", "adm1_name1"),
        "code_transformation": ("Pinned provider ID to national two-digit code" if "provider_codes" in source
                                else "VNdd -> dd, preserving both digits including leading zeroes"),
        "geometry_transformation": "none",
        "archive_sha256": source["archive_sha256"],
        "source_layer_sha256": source["layer_sha256"],
    }
    rows = validate(collection, manifest)
    if len(rows) != source["feature_count"]:
        raise ValueError("Validated province count differs from the pinned dataset.")
    prepared = json.dumps(collection, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    manifest["data_sha256"] = digest(prepared)
    output.mkdir(parents=True, exist_ok=True)
    geometry_path = output / "vnm_admin1.geojson"
    manifest_path = output / "vnm_admin1.manifest.json"
    write_once(geometry_path, prepared)
    write_once(manifest_path, (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return geometry_path, manifest_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE, help="Pinned source manifest")
    parser.add_argument("--archive", type=Path, help="Reuse an already downloaded, matching ZIP.")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "demo/private/provinces")
    args = parser.parse_args(argv)
    try:
        source = json.loads(args.source.read_text(encoding="utf-8"))
        if args.archive:
            if args.archive.stat().st_size != source["archive_size_bytes"]:
                raise ValueError("Archive size differs from the source manifest.")
            archive = args.archive.read_bytes()
        else:
            with urllib.request.urlopen(source["resource_url"], timeout=35) as response:
                archive = response.read(source["archive_size_bytes"] + 1)
        geometry, manifest = prepare(archive, source, args.output_dir)
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, urllib.error.URLError) as exc:
        print(f"Province preparation failed: {exc}", file=sys.stderr)
        return 2
    print(f"Prepared {source['feature_count']} real province boundaries; DB unchanged.")
    print(f"GeoJSON: {geometry}")
    print(f"Manifest: {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
