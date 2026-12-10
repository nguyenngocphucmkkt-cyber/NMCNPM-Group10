"""Fixture validation must still reject bad input with Python optimization enabled."""
import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_samples import HERE, InvalidFixture, verify  # noqa: E402


@pytest.fixture
def rows():
    return json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))["items"]


def test_valid_fixture_manifest(rows):
    assert verify(rows)["fixtureIntegrity"] == "PASS"


@pytest.mark.parametrize("mutation,message", [
    (lambda rows: rows.append(copy.deepcopy(rows[0])), "Duplicate"),
    (lambda rows: rows[0].update(path="../escaped.jpg"), "escaped"),
    (lambda rows: rows[0].update(sha256="0" * 64), "Checksum"),
    (lambda rows: rows[0].update(sizeBytes=-1), "Size"),
])
def test_rejects_bad_manifest(rows, mutation, message):
    mutation(rows)
    with pytest.raises(InvalidFixture, match=message):
        verify(rows)


def test_optimized_python_still_rejects_duplicate_ids():
    result = subprocess.run(
        [sys.executable, "-O", "-c", "from verify_samples import verify; verify([{'id': 'x'}, {'id': 'x'}])"],
        cwd=HERE, capture_output=True, check=False,
    )
    assert result.returncode != 0
    assert b"InvalidFixture: Duplicate fixture IDs" in result.stderr
