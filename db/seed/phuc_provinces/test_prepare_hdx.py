"""Protect national province codes and reject an unverified source archive."""

import pytest

from prepare_hdx import assign_provider_codes, prepare, transform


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


@pytest.mark.parametrize("codes,error", [
    (["A"], "missing"), (["A", "X", "Z"], "Unexpected"), (["A", "A", "X"], "Unexpected"),
    (["B", "X"], "Unexpected"),
])
def test_pinned_provider_layer_rejects_drift(codes, error):
    source = {"provider_codes": {"A": {"code": "01", "name": "Hà Nội"}}, "excluded_codes": ["X"], "name_property": "name"}
    collection = {"features": [{"properties": {"adm1_pcode": key, "name": "Hà Nội"}} for key in codes]}
    with pytest.raises(ValueError, match=error):
        assign_provider_codes(collection, source)


def test_pinned_provider_layer_keeps_catalog_and_checks_name():
    source = {"provider_codes": {"A": {"code": "01", "name": "Hà Nội"}}, "excluded_codes": ["X"], "name_property": "name"}
    collection = {"features": [{"properties": {"adm1_pcode": "A", "name": "Hà Nội"}}, {"properties": {"adm1_pcode": "X"}}]}
    assign_provider_codes(collection, source)
    assert [f["properties"]["province_code"] for f in collection["features"]] == ["01"]
    collection["features"][0]["properties"]["name"] = "Changed"
    with pytest.raises(ValueError, match="name differs"):
        assign_provider_codes(collection, source)
