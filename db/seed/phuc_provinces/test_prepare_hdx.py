"""Protect national province codes and reject an unverified source archive."""

import pytest

from prepare_hdx import prepare, transform


def test_provider_codes_match_search_and_keep_leading_zeroes():
    collection = {
        "type": "FeatureCollection",
        "features": [
            {"properties": {"adm1_pcode": "VN48"}},
            {"properties": {"adm1_pcode": "VN01"}},
        ],
    }
    result = transform(collection, expected_count=2)
    assert [f["properties"]["province_code"] for f in result["features"]] == ["48", "01"]


def test_unknown_source_code_is_rejected_instead_of_guessed():
    collection = {"type": "FeatureCollection", "features": [{"properties": {"adm1_pcode": "VN-HN"}}]}
    with pytest.raises(ValueError, match="provider P-code"):
        transform(collection, expected_count=1)


def test_changed_archive_is_rejected_before_any_output(tmp_path):
    source = {"archive_size_bytes": 3, "archive_sha256": "0" * 64}
    with pytest.raises(ValueError, match="SHA-256"):
        prepare(b"bad", source, tmp_path / "output")
    assert not (tmp_path / "output").exists()
