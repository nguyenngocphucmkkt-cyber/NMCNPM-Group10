"""Check the supplied metadata/OCR fixtures without DB, Storage, or account secrets.

Run with any local Python; the launcher selects the prepared worker environment.
Use --metadata-only when the model cannot be initialized. Each run saves new evidence.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORKSPACE = ROOT.parents[1]
FIXTURES = ROOT / "demo/fixtures/images"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata-only", action="store_true")
    parser.add_argument("--worker-process", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not args.worker_process:
        candidates = [
            ROOT / "services/worker/.venv/Scripts/python.exe",
            WORKSPACE / "agent-review-env/worker313/Scripts/python.exe",
        ]
        python = next((p for p in candidates if p.is_file()), None)
        if python is None:
            parser.error("Worker environment missing; see services/worker/README.md.")
        env = os.environ.copy()
        ocr_profile = WORKSPACE / "agent-review-env/ocr-profile"
        ocr_profile.mkdir(parents=True, exist_ok=True)
        for name in (
            "DATABASE_URL",
            "TEST_DATABASE_URL",
            "LIBRARY_TEST_DATABASE_URL",
            "WORKER_TEST_DATABASE_URL",
            "PGPASSWORD",
            "SUPABASE_SERVICE_ROLE_KEY",
            "SUPABASE_URL",
            "DEMO_ACCOUNT_A_PASSWORD",
            "DEMO_ACCOUNT_B_PASSWORD",
        ):
            env.pop(name, None)
        # PaddleX's one-second health probe can fail while the model URL is reachable.
        # BOS is an official source. TLS verification remains enabled.
        env.update(
            # Vendor Paddle datasets use the Windows profile for caches at import time.
            # Scope this profile to the diagnostic child; no Windows/user settings change.
            USERPROFILE=str(ocr_profile),
            PADDLE_PDX_CACHE_HOME=str(WORKSPACE / "agent-review-env/pdx"),
            PADDLE_PDX_MODEL_SOURCE="bos",
            PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK="True",
            PADDLE_EXTENSION_DIR=str(WORKSPACE / "agent-review-env/paddle-extensions"),
            OMP_NUM_THREADS="1",
        )
        command = [str(python), "-X", "utf8", str(Path(__file__).resolve()), "--worker-process"]
        if args.metadata_only:
            command.append("--metadata-only")
        persistent_cache = WORKSPACE / "agent-review-env/pdx"
        staged_cache = None
        stage = None
        if os.name == "nt" and not args.metadata_only and not str(persistent_cache).isascii():
            # Paddle's native model loader fails on this machine's non-ASCII path.
            # Stage only the model cache in an ASCII Temp directory for this run.
            stage = Path(tempfile.mkdtemp(prefix="ocr-"))
            if not str(stage).isascii():
                parser.error("Windows OCR needs an ASCII Temp directory for native model files.")
            staged_cache = stage / "pdx"
            for name in ("PP-OCRv6_medium_det", "PP-OCRv6_medium_rec"):
                source = persistent_cache / "official_models" / name
                if source.is_dir():
                    shutil.copytree(source, staged_cache / "official_models" / name)
            profile = stage / "profile"
            profile.mkdir()
            env.update(
                USERPROFILE=str(profile),
                PADDLE_PDX_CACHE_HOME=str(staged_cache),
                PADDLE_EXTENSION_DIR=str(stage / "extensions"),
            )
        try:
            return subprocess.run(command, env=env, check=False, timeout=180).returncode
        except subprocess.TimeoutExpired:
            print("OCR diagnostic stopped after 180 seconds; no successful result recorded.")
            return 1
        finally:
            if staged_cache is not None:
                for name in ("PP-OCRv6_medium_det", "PP-OCRv6_medium_rec"):
                    source = staged_cache / "official_models" / name
                    target = persistent_cache / "official_models" / name
                    if source.is_dir() and not target.exists():
                        shutil.copytree(source, target)
            if stage is not None:
                # Delete only this freshly created staging directory, never the
                # persistent cache or an existing user-selected Temp directory.
                resolved = stage.resolve()
                if resolved.parent == Path(tempfile.gettempdir()).resolve() and resolved.name.startswith("ocr-"):
                    shutil.rmtree(resolved)

    if not (3, 12) <= sys.version_info[:2] < (3, 14):
        parser.error("Worker requires Python 3.12 or 3.13.")
    sys.path.insert(0, str(ROOT / "services/worker"))
    from image_worker.imaging import decode
    from image_worker.ocr import PaddleOcrEngine, normalize_text

    manifest = json.loads((FIXTURES / "manifest.json").read_text(encoding="utf-8"))
    report = {
        "recordedAtUtc": datetime.now(UTC).isoformat(),
        "python": sys.version.split()[0],
        "versions": {name: version(name) for name in ("Pillow", "paddleocr", "paddlepaddle", "paddlex")},
        "metadata": [],
        "ocr": {"status": "NOT_RUN"},
        "storageReal": "NOT_RUN",
        "modelServiceReal": "NOT_RUN",
    }
    for row in manifest["items"]:
        if row["kind"] != "synthetic_controlled":
            continue
        path = (FIXTURES / row["path"]).resolve()
        if not path.is_relative_to(FIXTURES.resolve()):
            raise ValueError("Fixture path escaped its directory.")
        got = decode(path.read_bytes(), max_pixels=64_000_000).metadata
        actual = {
            "capturedAt": got.captured_at.isoformat() if got.captured_at else None,
            "gps": [got.latitude, got.longitude] if got.latitude is not None else None,
            "orientation": got.orientation,
        }
        expected = {key: row["expected"][key] for key in actual}
        report["metadata"].append(
            {"id": row["id"], "expected": expected, "actual": actual, "passed": actual == expected}
        )

    if not args.metadata_only:
        started = time.monotonic()
        checks = []
        try:
            engine = PaddleOcrEngine(("vi", "en"))
            engine.warm_up()
            report["ocr"]["initializationSeconds"] = round(time.monotonic() - started, 3)
            for row in manifest["items"]:
                if row["id"] not in ("SYN-002", "SYN-003", "SYN-009"):
                    continue
                image = decode((FIXTURES / row["path"]).read_bytes(), max_pixels=64_000_000)
                started = time.monotonic()
                actual = engine.recognize(image.rgb)
                expected = normalize_text(row["expected"]["ocrText"])
                passed = expected in actual.normalized if expected else not actual.normalized
                checks.append(
                    {
                        "id": row["id"],
                        "expectedText": row["expected"]["ocrText"],
                        "actualText": actual.text,
                        "normalized": actual.normalized,
                        "passed": passed,
                        "seconds": round(time.monotonic() - started, 3),
                    }
                )
            report["ocr"].update(
                status="PASS" if len(checks) == 3 and all(c["passed"] for c in checks) else "FAIL",
                checks=checks,
            )
        except Exception as exc:
            cause = exc.__context__ or exc
            report["ocr"].update(
                status="BLOCKED",
                errorType=type(cause).__name__,
                code=getattr(exc, "code", "OCR_CHECK_ERROR"),
                checks=checks,
            )
            print(
                "OCR could not finish: " + type(cause).__name__ + "; inspect the local console/environment."
            )
            # No DB/account settings are loaded by this diagnostic; keep the actual
            # initialization traceback visible so a blocked run can be investigated.
            traceback.print_exception(cause)

    report["metadataStatus"] = (
        "PASS" if len(report["metadata"]) == 18 and all(c["passed"] for c in report["metadata"]) else "FAIL"
    )
    evidence = ROOT / "reports/Template3/evidence/TC-U006-05"
    evidence.mkdir(parents=True, exist_ok=True)
    target = evidence / ("windows-ocr-" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ") + ".json")
    with target.open("x", encoding="utf-8") as output:
        json.dump(report, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print("Metadata: " + report["metadataStatus"] + "; OCR: " + report["ocr"]["status"])
    print("Evidence: " + str(target))
    return (
        0
        if report["metadataStatus"] == "PASS" and (args.metadata_only or report["ocr"]["status"] == "PASS")
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())
