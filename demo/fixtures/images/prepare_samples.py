"""Build controlled U006 fixtures; optionally download eight licensed natural photos.

python demo/fixtures/images/prepare_samples.py --download
Original web photo bytes are retained. Controlled fixtures are explicitly synthetic.
"""
from __future__ import annotations
import argparse
import hashlib
import io
import json
from pathlib import Path
from urllib.request import Request, urlopen
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
MAX_BYTES = 20 * 1024 * 1024


def font(size):
    candidates = [Path("C:/Windows/Fonts/arial.ttf"), Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size=size)


def stamp(row):
    path = ROOT / row["path"]
    data = path.read_bytes()
    row = {**row, "sizeBytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    if row["validImage"]:
        with Image.open(io.BytesIO(data)) as image:
            image.verify()
        with Image.open(io.BytesIO(data)) as image:
            row.update(width=image.width, height=image.height, format=image.format)
    return row


def download(source):
    path = ROOT / source["path"]
    if not path.exists():
        request = Request(source["downloadUrl"], headers={"User-Agent": "Group10StudyFixtures/1.0 (educational local dataset)"})
        with urlopen(request, timeout=45) as response:
            data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("Natural fixture exceeds 20 MiB")
        with Image.open(io.BytesIO(data)) as image:
            image.verify()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return stamp({**source, "kind": "natural", "validImage": True, "ownerFixture": "B" if source["id"] == "NET-008" else "A", "expected": {"metadataStatus": "SUCCEEDED", "capturedAt": "UNLABELLED", "gps": "UNLABELLED", "ocrText": "UNLABELLED"}})


def controlled(regenerate=False):
    rows = []
    definitions = [
        ("SYN-001", "valid.jpg", "JPEG", "UPLOAD SAMPLE", {}),
        ("SYN-002", "english.png", "PNG", "HELLO PHOTO LIBRARY", {"ocrText": "HELLO PHOTO LIBRARY"}),
        ("SYN-003", "vietnamese.png", "PNG", "BIỂN NHA TRANG", {"ocrText": "BIỂN NHA TRANG"}),
        ("SYN-004", "captured_with_offset.jpg", "JPEG", "EXIF DATE", {"taken": "2026:11:20 09:30:00", "offset": "+07:00", "capturedAt": "2026-11-20T09:30:00+07:00"}),
        ("SYN-005", "missing_exif.jpg", "JPEG", "NO EXIF", {}),
        ("SYN-006", "gps_synthetic_nha_trang.jpg", "JPEG", "SYNTHETIC GPS", {"gps": [12.25, 109.2]}),
        ("SYN-007", "captured_no_gps.jpg", "JPEG", "DATE WITHOUT GPS", {"taken": "2026:10:15 14:00:00", "capturedAt": "2026-10-15T14:00:00+07:00"}),
        ("SYN-008", "orientation_6.jpg", "JPEG", "ROTATION FIXTURE", {"orientation": 6}),
        ("SYN-009", "blank.png", "PNG", "", {"ocrText": ""}),
        ("SYN-010", "modified_only.jpg", "JPEG", "MODIFIED DATE ONLY", {"modified": "2026:11:25 12:00:00"}),
        ("SYN-011", "offset_minus_five.jpg", "JPEG", "EXIF OFFSET", {"taken": "2026:11:21 10:00:00", "offset": "-05:00", "capturedAt": "2026-11-21T10:00:00-05:00"}),
        ("SYN-012", "invalid_exif_date.jpg", "JPEG", "INVALID EXIF DATE", {"taken": "0000:00:00 00:00:00"}),
        ("SYN-013", "duplicate_a/bien.jpg", "JPEG", "FIRST FILE", {"color": "#f1e5d0", "duplicateGroup": "same-name"}),
        ("SYN-014", "duplicate_b/bien.jpg", "JPEG", "SECOND FILE", {"color": "#cfe5f1", "duplicateGroup": "same-name"}),
        ("SYN-015", "ocr_vietnamese_lines.png", "PNG", "THƯ VIỆN ẢNH\nĐÀ LẠT 2026", {"ocrText": "THƯ VIỆN ẢNH\nĐÀ LẠT 2026"}),
        ("SYN-016", "portrait.jpg", "JPEG", "PORTRAIT FIXTURE", {"size": (600, 1000)}),
        ("SYN-017", "owner_b_same_content.jpg", "JPEG", "UPLOAD SAMPLE", {"owner": "B", "sameContentAs": "SYN-001"}),
        ("SYN-018", "uppercase.JPG", "JPEG", "UPPERCASE EXTENSION", {}),
    ]
    for ident, name, fmt, text, info in definitions:
        image = Image.new("RGB", info.get("size", (1000, 600)), info.get("color", "white"))
        if text:
            ImageDraw.Draw(image).multiline_text((50, 160), text, fill="black", font=font(56), spacing=30)
        exif = Image.Exif()
        if info.get("orientation"):
            exif[0x0112] = info["orientation"]
        if "taken" in info:
            sub = exif.get_ifd(0x8769)
            sub[0x9003] = info["taken"]
            if info.get("offset"):
                sub[0x9011] = info["offset"]
        if info.get("modified"):
            exif[0x0132] = info["modified"]
        if info.get("gps"):
            gps = exif.get_ifd(0x8825)
            gps[1], gps[2], gps[3], gps[4] = "N", (12.0, 15.0, 0.0), "E", (109.0, 12.0, 0.0)
        path = ROOT / "controlled" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        # Do not silently change previously generated fixture bytes when rebuilding.
        if regenerate or not path.exists():
            image.save(path, fmt, **({"quality": 90} if fmt == "JPEG" else {}), exif=exif)
        row = {"id": ident, "path": path.relative_to(ROOT).as_posix(), "kind": "synthetic_controlled", "validImage": True, "ownerFixture": info.get("owner", "A"), "sourcePage": "prepare_samples.py", "author": "Group10 test fixture generator", "license": "Project-generated diagnostic fixture", "syntheticMetadata": True, "expected": {"metadataStatus": "SUCCEEDED", "capturedAt": info.get("capturedAt"), "gps": info.get("gps"), "orientation": info.get("orientation", 1), "ocrText": info.get("ocrText", "UNLABELLED")}}
        if info.get("duplicateGroup"):
            row["duplicateGroup"] = info["duplicateGroup"]
        if info.get("sameContentAs"):
            row["sameContentAs"] = info["sameContentAs"]
        rows.append(stamp(row))
    invalid = [("ERR-001", "corrupt.jpg", b"not a jpeg\x00broken", "INVALID_IMAGE"), ("ERR-002", "empty.jpg", b"", "INVALID_IMAGE")]
    for ident, name, data, code in invalid:
        path = ROOT / "invalid" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_bytes(data)
        rows.append(stamp({"id": ident, "path": path.relative_to(ROOT).as_posix(), "kind": "synthetic_invalid", "validImage": False, "sourcePage": "prepare_samples.py", "license": "Project-generated diagnostic fixture", "expected": ({"reserveErrorCode": "INVALID_INPUT", "putEmptyBodyErrorCode": code, "photoStored": False} if not data else {"uploadErrorCode": code, "photoStored": False})}))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--regenerate-controlled", action="store_true", help="Replace only fixtures generated in controlled/ by this script")
    args = parser.parse_args()
    sources = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    rows = controlled(args.regenerate_controlled)
    failures = []
    blocked = False
    for source in sources:
        exists = (ROOT / source["path"]).exists()
        if not exists and (not args.download or blocked):
            failures.append({"id": source["id"], "status": "NOT_DOWNLOADED", "reason": "Run --download later; stop after HTTP 429"})
            continue
        try:
            rows.append(download(source))
        except Exception as exc:
            code = getattr(exc, "code", None)
            failures.append({"id": source["id"], "status": "DOWNLOAD_BLOCKED", "reason": type(exc).__name__, "httpStatus": code})
            if code == 429:
                blocked = True  # Respect source rate limiting; no retries or proxy changes.
            print(f"{source['id']}: download blocked ({code or type(exc).__name__})")
    rows.sort(key=lambda x: x["id"])
    (ROOT / "manifest.json").write_text(json.dumps({"schemaVersion": 1, "notes": "Expected labels are not runtime results. Synthetic GPS/dates are not real-world claims. Natural photo metadata/OCR stays UNLABELLED until independently checked. Not a full retrieval quality benchmark.", "downloadFailures": failures, "items": rows}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {sum(x['validImage'] for x in rows)} valid images + {sum(not x['validImage'] for x in rows)} invalid files")


if __name__ == "__main__":
    main()
