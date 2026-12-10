"""Verify fixture bytes and controlled EXIF references; does not run OCR or an upload API."""
import hashlib
import io
import json
import sys
from pathlib import Path

from PIL import Image, UnidentifiedImageError

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "services/worker"))
from image_worker.imaging import decode  # noqa: E402


class InvalidFixture(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise InvalidFixture(message)


def verify(rows, directory=HERE):
    require(len({row["id"] for row in rows}) == len(rows), "Duplicate fixture IDs")
    for row in rows:
        path = (directory / row["path"]).resolve()
        require(path.is_relative_to(directory.resolve()), "Path escaped fixture directory")
        data = path.read_bytes()
        require(len(data) == row["sizeBytes"], f"Size mismatch: {row['id']}")
        require(hashlib.sha256(data).hexdigest() == row["sha256"], f"Checksum mismatch: {row['id']}")
        if not row["validImage"]:
            try:
                with Image.open(io.BytesIO(data)) as image:
                    image.verify()
            except (UnidentifiedImageError, OSError):
                continue
            raise InvalidFixture("Invalid fixture decoded successfully")
        with Image.open(io.BytesIO(data)) as image:
            image.verify()
        if row["kind"] == "synthetic_controlled":
            got = decode(data, max_pixels=64_000_000).metadata
            expected = row["expected"]
            actual_date = got.captured_at.isoformat() if got.captured_at else None
            require(actual_date == expected["capturedAt"], f"Date mismatch: {row['id']}")
            gps = [got.latitude, got.longitude] if got.latitude is not None else None
            require(gps == expected["gps"], f"GPS mismatch: {row['id']}")
            require(got.orientation == expected["orientation"], f"Orientation mismatch: {row['id']}")
    by_id = {row["id"]: row for row in rows}
    require(by_id["SYN-001"]["sha256"] == by_id["SYN-017"]["sha256"], "Duplicate-byte reference mismatch")
    require(by_id["SYN-013"]["sha256"] != by_id["SYN-014"]["sha256"], "Distinct-byte reference mismatch")
    return {"fixtureIntegrity": "PASS", "controlledMetadata": "PASS", "validImages": sum(r["validImage"] for r in rows), "invalidFiles": sum(not r["validImage"] for r in rows), "naturalImagesDownloaded": sum(r["kind"] == "natural" for r in rows), "ocrReal": "NOT_RUN", "apiUploadReal": "NOT_RUN", "retrievalBenchmark": "NOT_COMPLETE"}


def main():
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    result = verify(manifest["items"])
    (HERE / "verification.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
