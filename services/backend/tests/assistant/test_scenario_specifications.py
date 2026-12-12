"""Validate the specification artifacts, without claiming their scenarios ran."""

import json
from datetime import datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest


ROOT = Path(__file__).resolve().parents[4]
FIXTURES = ROOT / "demo/fixtures/conversations"
IDS = json.loads((FIXTURES / "ids.json").read_text(encoding="utf-8"))
SCENARIOS = sorted(path for path in FIXTURES.glob("*.json") if path.name != "ids.json")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def calls(steps):
    for step in steps:
        if step["type"] == "http":
            yield step
        elif step["type"] == "concurrent":
            yield from calls(step["calls"])


def test_fixed_ids_match_contract_examples_and_do_not_reuse_upload_request():
    assert len(set(IDS.values())) == len(IDS)
    for value in IDS.values():
        UUID(value)
    examples = ROOT / "contracts/examples/assistant"
    confirm = load(examples / "confirmProposal.success.json")
    assert confirm["requestId"] == IDS["R2"]
    assert confirm["resultRef"] == IDS["A1"]
    assert load(examples / "getProposal.success.json")["photoIds"][0] == IDS["P"]
    for path in SCENARIOS:
        for call in calls(load(path)["steps"]):
            assert call.get("body", {}).get("requestId") != IDS["R1"]


@pytest.mark.parametrize("path", SCENARIOS, ids=lambda path: path.stem)
def test_fixture_http_requests_follow_owned_contract_inventory(path):
    scenario = load(path)
    assert scenario["mode"] == "SPECIFICATION_ONLY"
    assert scenario["actualOutput"] == scenario["result"] == "Chưa chạy"
    assert datetime.fromisoformat(scenario["seed"]["clock"]).utcoffset() == timedelta(hours=7)
    operations = []
    for domain in ("albums", "assistant"):
        document = load(ROOT / "contracts/openapi" / (domain + ".yaml"))
        operations.extend((route, method, operation, document) for route, methods in document["paths"].items()
                          for method, operation in methods.items())
    import re
    for call in calls(scenario["steps"]):
        assert call["actor"] in ("A", "B")
        assert isinstance(call["expect"]["httpStatus"], int)
        assert isinstance(call["expect"]["fields"], dict)
        route = call["path"].removeprefix("/v1")
        if route.startswith("/requests/"):
            # GET status is supplied by Cương, never implemented in this module.
            assert call["method"] == "GET" and "body" not in call
            continue
        matched = [(op, doc) for template, method, op, doc in operations
                   if method.upper() == call["method"]
                   and re.fullmatch(re.sub(r"\{[^}]+\}", "[^/]+", template), route)]
        assert len(matched) == 1, (call["method"], route)
        operation, document = matched[0]
        assert str(call["expect"]["httpStatus"]) in operation["responses"]
        if "body" in call:
            ref = operation["requestBody"]["content"]["application/json"]["schema"]["$ref"]
            schema = document["components"]["schemas"][ref.rsplit("/", 1)[1]]
            assert set(schema["required"]) <= call["body"].keys()
            assert set(call["body"]) <= schema["properties"].keys()
            assert "ownerId" not in call["body"]
            UUID(call["body"]["requestId"])


def test_all_ten_evidence_cases_match_recorded_results():
    recorded = {case["id"]: case for case in load(ROOT / "reports/Template3/evidence/local-stack/results.json")["cases"]}
    for use_case in ("U011", "U018"):
        for number in range(1, 6):
            case_id = f"TC-{use_case}-{number:02}"
            scenario = load(FIXTURES / (case_id.lower() + ".json"))
            assert scenario["id"] == case_id
            evidence = (ROOT / "reports/Template3/evidence" / case_id / "README.md").read_text(encoding="utf-8")
            for field in ("Test case", "Related Use case", "Context", "Input Data", "Expected Output", "Test steps"):
                assert field in evidence
            assert f"| Actual Output | {recorded[case_id]['actual']} |" in evidence
            assert f"| Result | {recorded[case_id]['result']} |" in evidence
            assert f"{case_id.lower()}.json" in evidence
