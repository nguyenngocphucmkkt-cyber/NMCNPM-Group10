"""U018 examples remain compatible with proposal version and retry semantics."""

import json
from pathlib import Path
from uuid import UUID


EXAMPLES = Path(__file__).resolve().parents[4] / "contracts/examples/assistant"


def example(operation, kind):
    return json.loads((EXAMPLES / f"{operation}.{kind}.json").read_text(encoding="utf-8"))


def test_confirm_and_retry_refer_to_same_official_request_and_album():
    confirm = example("confirmProposal", "success")
    retry = example("retryProposalExecution", "success")
    assert confirm["requestId"] == retry["requestId"]
    assert confirm["resultRef"] == retry["resultRef"]
    assert confirm["status"] == "SUCCEEDED"
    assert confirm["items"][0]["canRetry"] is False
    assert confirm["items"][0]["status"] == "SUCCEEDED"
    assert UUID(confirm["resultRef"]) != UUID(confirm["requestId"])


def test_edit_increments_version_cancel_creates_no_execution_result():
    original = example("getProposal", "success")
    edited = example("editProposal", "success")
    cancelled = example("cancelProposal", "success")
    assert original["proposalId"] == edited["proposalId"] == cancelled["proposalId"]
    assert edited["version"] == original["version"] + 1
    assert cancelled["status"] == "CANCELLED"
    assert "resultRef" not in cancelled
    assert example("editProposal", "error")["code"] == "EMPTY_SELECTION"
    assert example("confirmProposal", "error")["code"] == "PROPOSAL_VERSION_CONFLICT"
