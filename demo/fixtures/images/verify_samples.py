"""Verify fixture bytes and controlled EXIF references; does not run OCR or an upload API."""
import hashlib
import io
import json
from pathlib import Path
import sys
from PIL import Image, UnidentifiedImageError

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "services/worker"))
from image_worker.imaging import decode


def main():
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    rows = manifest["items"]
    assert len({row["id"] for row in rows}) == len(rows)
    for row in rows:
        path = (HERE / row["path"]).resolve()
        assert path.is_relative_to(HERE.resolve()), "Path escaped fixture directory"
        data = path.read_bytes()
        assert len(data) == row["sizeBytes"]
        assert hashlib.sha256(data).hexdigest() == row["sha256"]
        if not row["validImage"]:
            try:
                Image.open(io.BytesIO(data)).verify()
            except (UnidentifiedImageError, OSError):
                continue
            raise AssertionError("Invalid fixture decoded successfully")
        Image.open(io.BytesIO(data)).verify()
        if row["kind"] == "synthetic_controlled":
            got = decode(data, max_pixels=64_000_000).metadata
            expected = row["expected"]
            actual_date = got.captured_at.isoformat() if got.captured_at else None
            assert actual_date == expected["capturedAt"], row["id"]
            gps = [got.latitude, got.longitude] if got.latitude is not None else None
            assert gps == expected["gps"], row["id"]
            assert got.orientation == expected["orientation"], row["id"]
    by_id = {row["id"]: row for row in rows}
    assert by_id["SYN-001"]["sha256"] == by_id["SYN-017"]["sha256"]
    assert by_id["SYN-013"]["sha256"] != by_id["SYN-014"]["sha256"]
    result = {"fixtureIntegrity": "PASS", "controlledMetadata": "PASS", "validImages": sum(r["validImage"] for r in rows), "invalidFiles": sum(not r["validImage"] for r in rows), "naturalImagesDownloaded": sum(r["kind"] == "natural" for r in rows), "ocrReal": "NOT_RUN", "apiUploadReal": "NOT_RUN", "retrievalBenchmark": "NOT_COMPLETE"}
    (HERE / "verification.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
