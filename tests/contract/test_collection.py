"""Hồi quy thứ tự thu thập và thiếu cấu hình DB; không gọi dịch vụ thật."""

import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "services/backend"
CONTRACT = ROOT / "tests/contract"
AFFECTED = [
    BACKEND / "tests/assistant" / name
    for name in (
        "test_intent_guard.py",
        "test_conversations.py",
        "test_proposals.py",
        "test_postgres_assistant.py",
    )
] + [
    BACKEND / "tests/library" / name
    for name in ("test_units.py", "test_p1_regressions.py", "test_upload_api.py")
]


def run_pytest(arguments, *, cwd=ROOT, environment=None):
    environment = dict(os.environ) if environment is None else environment
    environment.update(RUN_LLM_LIVE_TESTS="0", PYTEST_ADDOPTS="")
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-c",
            str(BACKEND / "pyproject.toml"),
            "-p",
            "no:cacheprovider",
            *arguments,
        ],
        cwd=cwd,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=45,
        check=False,
    )


@pytest.mark.parametrize(
    "paths,cwd",
    [
        ([BACKEND / "tests", CONTRACT], ROOT),
        ([CONTRACT, BACKEND / "tests"], BACKEND),
        ([CONTRACT, *AFFECTED], ROOT),
    ],
    ids=["backend-first", "contract-first-from-backend", "mixed-files"],
)
def test_collection_is_independent_of_suite_order(paths, cwd):
    result = run_pytest(
        ["--collect-only", "-q", *(str(path) for path in paths)], cwd=cwd
    )
    assert result.returncode == 0, (result.stdout + result.stderr)[-5000:]
    for path in AFFECTED:
        assert path.name + "::" in result.stdout, (
            f"Không thu thập test trong {path.name}"
        )


def test_missing_search_database_is_reported_as_skip(tmp_path):
    environment = dict(os.environ)
    environment.pop("TEST_DATABASE_URL", None)
    report = tmp_path / "search.xml"
    result = run_pytest(
        [
            "-q",
            str(BACKEND / "tests/search/test_filters.py") + "::test_ocr_province_and_upload_day_must_all_match",
            str(BACKEND / "tests/search/test_recorded.py"),
            f"--junitxml={report}",
        ],
        environment=environment,
    )
    assert result.returncode == 0, (result.stdout + result.stderr)[-5000:]
    cases = ET.parse(report).findall(".//testcase")
    assert len(cases) == 2
    assert all(case.find("skipped") is not None for case in cases)
