"""Producer contract checks runnable before the shared root/common are supplied.

Full OpenAPI/JSON Schema validation belongs to Cương's contract harness. These
checks catch broken references, missing examples and incompatible wire shapes
without substituting fake common schemas for the provider's final contract.
"""

import json
from datetime import datetime
from pathlib import Path
from uuid import UUID

import pytest


ROOT = Path(__file__).resolve().parents[4]
DOCUMENTS = [ROOT / "contracts/openapi" / f"{domain}.yaml" for domain in ("albums", "assistant")]
EXPECTED_OPERATIONS = {
    "createAlbum", "listAlbums", "getAlbum", "renameAlbum", "deleteAlbum",
    "addAlbumPhotos", "removeAlbumPhotos", "createConversation",
    "getConversation", "sendMessage", "submitConditions", "getProposal",
    "editProposal", "cancelProposal", "confirmProposal", "retryProposalExecution",
}


def load(path):
    # JSON is a valid YAML 1.2 document and avoids adding a YAML dependency.
    return json.loads(path.read_text(encoding="utf-8"))


def walk(value):
    yield value
    if isinstance(value, dict):
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def resolve(document, pointer):
    result = document
    for key in pointer.removeprefix("#/").split("/"):
        result = result[key.replace("~1", "/").replace("~0", "~")]
    return result


@pytest.mark.parametrize("path", DOCUMENTS, ids=lambda path: path.stem)
def test_contract_references_and_wire_configuration(path):
    document = load(path)
    assert document["openapi"] == "3.1.0"
    assert document["servers"] == [{"url": "/v1"}]
    assert document["security"] == [{"bearerAuth": []}]
    shared = set()
    for node in walk(document):
        if not isinstance(node, dict) or "$ref" not in node:
            continue
        pointer = node["$ref"]
        if pointer.startswith("#/"):
            assert resolve(document, pointer)
        else:
            assert pointer.startswith("./common.yaml#/components/schemas/")
            shared.add(pointer.rsplit("/", 1)[1])
    assert shared <= {"Error", "RequestStatus"}
    assert "Error" in shared


def operations():
    for path in DOCUMENTS:
        document = load(path)
        for route, methods in document["paths"].items():
            for method, operation in methods.items():
                yield path, document, route, method, operation


def test_operation_inventory_unique_and_scoped():
    all_operations = list(operations())
    ids = [operation["operationId"] for *_, operation in all_operations]
    assert set(ids) == EXPECTED_OPERATIONS
    assert len(ids) == len(set(ids))
    assert not any(route.startswith("/requests/") for _, _, route, _, _ in all_operations)


@pytest.mark.parametrize("entry", list(operations()), ids=lambda entry: entry[-1]["operationId"])
def test_each_endpoint_has_readable_success_and_error_examples(entry):
    path, document, route, method, operation = entry
    assert set(operation["responses"]) >= {"401", "404", "409", "422", "503"}
    success = []
    errors = []
    for status, response in operation["responses"].items():
        media = response["content"]["application/json"]
        if not status.startswith("2"):
            assert media["schema"] == {"$ref": "./common.yaml#/components/schemas/Error"}
        for example in media.get("examples", {}).values():
            body = load(path.parent / example["externalValue"])
            if status.startswith("2"):
                success.append(body)
                schema = resolve(document, media["schema"]["$ref"])
                assert set(schema["required"]) <= body.keys()
                assert set(body) <= schema["properties"].keys()
            else:
                errors.append(body)
                assert set(body) == {"code", "message", "retryable"}
                assert body["code"] and body["message"]
                assert isinstance(body["retryable"], bool)
            for node in walk(body):
                if not isinstance(node, dict):
                    continue
                assert "ownerId" not in node
                for key, value in node.items():
                    if key.endswith("Id") or key == "resultRef":
                        if value is not None:
                            UUID(value)
                    if key.endswith("At") and value is not None:
                        assert datetime.fromisoformat(value).tzinfo is not None
    assert len(success) == 1
    assert len(errors) >= 1
    if method != "get":
        media = operation["requestBody"]["content"]["application/json"]
        schema = resolve(document, media["schema"]["$ref"])
        assert "requestId" in schema["required"]
        assert schema["additionalProperties"] is False
        assert "ownerId" not in schema["properties"]
        body = load(ROOT / "contracts/examples" / path.stem / f'{operation["operationId"]}.request.json')
        assert set(schema["required"]) <= body.keys()
        assert set(body) <= schema["properties"].keys()
        UUID(body["requestId"])
    for param in operation.get("parameters", []):
        if param["in"] == "path":
            assert "{" + param["name"] + "}" in route
            assert param["required"] is True
            assert param["schema"]["format"] == "uuid"


def test_proposal_and_context_boundaries_match_template2():
    document = load(DOCUMENTS[1])
    schemas = document["components"]["schemas"]
    selected = schemas["CreateAlbumProposal"]["properties"]["photoIds"]
    assert selected["minItems"] == 1
    assert selected["maxItems"] == 100
    assert selected["uniqueItems"] is True
    # Empty edit must reach the service's EMPTY_SELECTION rule while persisted
    # proposals always have at least one photo.
    assert schemas["EditProposalInput"]["properties"]["photoIds"].get("minItems", 0) == 0
    clarification = schemas["ConversationState"]["properties"]["clarificationCount"]
    assert clarification["maximum"] == 2
    assert schemas["ConfirmProposalInput"]["required"] == ["requestId", "version"]
    assert schemas["CancelProposalInput"]["required"] == ["requestId", "expectedVersion"]
    assert schemas["Message"]["properties"]["proposalSnapshot"]["oneOf"][0] == {
        "$ref": "#/components/schemas/ProposalSnapshot"
    }
    assert schemas["ProposalSnapshot"]["required"] == [
        "proposalId", "version", "actionType", "parameters", "targets", "expiresAt"
    ]
