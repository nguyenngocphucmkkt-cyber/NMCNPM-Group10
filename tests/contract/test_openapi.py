import json
from functools import cache
from pathlib import Path
from urllib.parse import unquote

import pytest
import yaml
from api.main import create_app
from jsonschema import Draft202012Validator, FormatChecker, ValidationError
from openapi_spec_validator import validate

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "contracts/openapi/root.yaml"
HTTP_METHODS = {"get", "post", "put", "patch", "delete"}


@cache
def read(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def dereference(node, source=SPEC):
    if isinstance(node, list):
        return [dereference(value, source) for value in node]
    if not isinstance(node, dict):
        return node
    if "externalValue" in node:
        target = (source.parent / node["externalValue"]).resolve()
        if not target.is_relative_to(ROOT / "contracts"):
            raise ValueError("Example reference must remain inside contracts/.")
        return {"value": read(target)}
    if "$ref" in node:
        filename, _, pointer = node["$ref"].partition("#")
        target = (source.parent / unquote(filename)).resolve() if filename else source
        if not target.is_relative_to(ROOT / "contracts"):
            raise ValueError("Contract reference must remain inside contracts/.")
        value = read(target)
        for part in pointer.lstrip("/").split("/") if pointer else []:
            value = value[unquote(part).replace("~1", "/").replace("~0", "~")]
        result = dereference(value, target)
        for key, child in node.items():
            if key != "$ref":
                result[key] = dereference(child, source)
        return result
    return {key: dereference(value, source) for key, value in node.items()}


def validate_body(schema, body):
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(body)


@cache
def runtime_paths():
    return create_app().openapi()["paths"]


@cache
def operations():
    document = dereference(read(SPEC))
    return [
        (path, method, operation, item)
        for path, item in document["paths"].items()
        for method, operation in item.items()
        if method in HTTP_METHODS
    ]


def test_spec_is_valid_and_all_local_refs_resolve():
    validate(read(SPEC), base_uri=SPEC.as_uri())
    assert len(operations()) >= 10


@pytest.mark.parametrize(
    "path", [p for p in SPEC.parent.glob("*.yaml") if "openapi" in read(p)]
)
def test_standalone_domain_documents(path):
    validate(read(path), base_uri=path.as_uri())
    dereference(read(path), path)


@pytest.mark.parametrize("path,method,operation,item", operations())
def test_every_endpoint_has_success_and_error_examples(path, method, operation, item):
    seen_success, seen_error = False, False
    for status, response in operation["responses"].items():
        for media in response.get("content", {}).values():
            for example in media.get("examples", {}).values():
                value = (
                    example["value"]
                    if isinstance(example, dict) and "value" in example
                    else example
                )
                validate_body(media["schema"], value)
                seen_success |= status.startswith("2")
                seen_error |= status.startswith(("4", "5"))
    assert seen_success and seen_error, f"Missing examples: {method} {path}"
    for media in operation.get("requestBody", {}).get("content", {}).values():
        for example in media.get("examples", {}).values():
            value = example.get("value", example)
            validate_body(media["schema"], value)


@pytest.mark.parametrize("path,method,operation,item", operations())
def test_fastapi_exposes_exact_contract_operations(path, method, operation, item):
    runtime = runtime_paths()
    prefix = "" if item.get("servers") == [{"url": "/"}] else "/v1"
    assert operation.get("x-implementation-status") != "planned"
    assert runtime[prefix + path][method]["operationId"] == operation["operationId"]


@pytest.mark.parametrize(
    "schema_name,body",
    [
        ("GoogleLoginInput", {}),
        ("GoogleLoginInput", {"idToken": ""}),
        (
            "GoogleLoginInput",
            {"idToken": "TEST_ONLY", "ownerId": "another-user"},
        ),
        (
            "GoogleLoginInput",
            {"idToken": "TEST_ONLY", "email": "forged@example.com"},
        ),
        ("GoogleLoginInput", {"idToken": "TEST_ONLY", "googleSub": "forged"}),
        ("GoogleLinkInput", {"password": "TEST_ONLY"}),
        ("GoogleLinkInput", {"linkChallengeId": "not-a-uuid", "password": "TEST_ONLY"}),
        (
            "GoogleLinkInput",
            {
                "linkChallengeId": "00000000-0000-4000-8000-000000000401",
                "password": "",
            },
        ),
        (
            "GoogleLinkInput",
            {
                "linkChallengeId": "00000000-0000-4000-8000-000000000401",
                "password": "TEST_ONLY",
                "googleSub": "forged",
            },
        ),
    ],
)
def test_google_contract_rejects_missing_proof_or_client_identity_override(
    schema_name, body
):
    document = dereference(read(SPEC.parent / "auth.yaml"), SPEC.parent / "auth.yaml")
    with pytest.raises(ValidationError):
        validate_body(document["components"]["schemas"][schema_name], body)


@pytest.mark.parametrize("token_field", ["accessToken", "refreshToken", "sessionId"])
def test_link_required_cannot_include_session_credentials(token_field):
    document = dereference(read(SPEC))
    media = document["paths"]["/auth/google"]["post"]["responses"]["409"]["content"][
        "application/json"
    ]
    body = dict(media["examples"]["linkRequired"]["value"])
    body[token_field] = "TEST_ONLY"
    with pytest.raises(ValidationError):
        validate_body(media["schema"], body)


def test_google_link_examples_reuse_challenge_and_do_not_require_session():
    document = dereference(read(SPEC))
    google = document["paths"]["/auth/google"]["post"]
    link = document["paths"]["/auth/google/link"]["post"]
    challenge = google["responses"]["409"]["content"]["application/json"]["examples"][
        "linkRequired"
    ]["value"]
    proof = link["requestBody"]["content"]["application/json"]["examples"]["example"][
        "value"
    ]
    assert challenge["linkChallengeId"] == proof["linkChallengeId"]
    assert google["security"] == link["security"] == []


def test_invalid_owner_field_is_not_part_of_login_contract():
    document = dereference(read(SPEC))
    schema = document["paths"]["/auth/login"]["post"]["requestBody"]["content"][
        "application/json"
    ]["schema"]
    body = {
        "email": "demo.a@example.com",
        "password": "test",
        "ownerId": "00000000-0000-4000-8000-000000000102",
    }
    assert list(Draft202012Validator(schema).iter_errors(body))


@pytest.mark.integration
def test_real_auth_responses_match_contract(client, pool):
    document = dereference(read(SPEC))
    login = client.post(
        "/v1/auth/login",
        json={"email": "demo.a@example.com", "password": "TestOnlyA2026!"},
    )
    assert login.status_code == 200
    tokens = login.json()
    headers = {"Authorization": "Bearer " + tokens["accessToken"]}
    responses = [
        ("/auth/login", "post", login),
        ("/me", "get", client.get("/v1/me", headers=headers)),
        (
            "/auth/refresh",
            "post",
            client.post(
                "/v1/auth/refresh", json={"refreshToken": tokens["refreshToken"]}
            ),
        ),
    ]
    new_headers = {"Authorization": "Bearer " + responses[-1][2].json()["accessToken"]}
    responses.extend(
        [
            (
                "/auth/logout",
                "post",
                client.post("/v1/auth/logout", headers=new_headers),
            ),
            ("/me", "get", client.get("/v1/me", headers=new_headers)),
        ]
    )
    for path, method, response in responses:
        schema = document["paths"][path][method]["responses"][
            str(response.status_code)
        ]["content"]["application/json"]["schema"]
        validate_body(schema, response.json())


@pytest.mark.integration
def test_real_google_responses_match_contract(client):
    from datetime import UTC, datetime, timedelta

    from api.auth.google_identity import GoogleIdentity
    from api.core.errors import ApiError

    class Proof:
        def verify(self, token):
            if token != "fixture-google-token":
                raise ApiError(401, "INVALID_GOOGLE_TOKEN", "Thông tin Google không hợp lệ.")
            return GoogleIdentity("fixture-sub", "demo.a@example.com", "Member",
                                  datetime.now(UTC) + timedelta(minutes=30))

    client.app.state.google_auth.verifier = Proof()
    document = dereference(read(SPEC))
    pending = client.post("/v1/auth/google", json={"idToken": "fixture-google-token"})
    assert pending.status_code == 409
    body = {"linkChallengeId": pending.json()["linkChallengeId"], "password": "wrong"}
    rejected = client.post("/v1/auth/google/link", json=body)
    assert rejected.status_code == 401
    linked = client.post("/v1/auth/google/link", json={**body, "password": "TestOnlyA2026!"})
    assert linked.status_code == 200
    invalid = client.post("/v1/auth/google", json={"idToken": "invalid"})
    assert invalid.status_code == 401
    for path, response in [("/auth/google", pending), ("/auth/google/link", rejected),
                           ("/auth/google/link", linked), ("/auth/google", invalid)]:
        schema = document["paths"][path]["post"]["responses"][str(response.status_code)][
            "content"]["application/json"]["schema"]
        validate_body(schema, response.json())
        assert response.headers["cache-control"] == "no-store"


@pytest.mark.integration
def test_real_status_and_sse_match_contract(client, pool, auth_header):
    from uuid import UUID

    from api.core.requests import begin_request, update_request

    ids = json.loads((ROOT / "demo/fixtures/accounts/accounts.json").read_text(encoding="utf-8"))[
        "crossModuleIds"
    ]
    request_id, owner = UUID(ids["R2"]), UUID("00000000-0000-4000-8000-000000000101")
    with pool.connection() as conn, conn.transaction():
        begin_request(
            conn,
            owner,
            request_id,
            "createAlbum",
            {"targets": [{"target_type": "photo", "target_id_history": ids["P"]}]},
        )
        update_request(
            conn,
            owner,
            request_id,
            status="SUCCEEDED",
            result_type="album",
            result_ref=UUID(ids["A1"]),
            result_patch={
                "items": [
                    {
                        "position": 1,
                        "target_type": "photo",
                        "target_id_history": ids["P"],
                        "status": "SUCCEEDED",
                        "error_code": None,
                        "can_retry": False,
                    }
                ]
            },
        )
    document = dereference(read(SPEC))
    status = client.get(f"/v1/requests/{request_id}", headers=auth_header)
    schema = document["paths"]["/requests/{requestId}"]["get"]["responses"]["200"][
        "content"
    ]["application/json"]["schema"]
    validate_body(schema, status.json())
    stream = client.get(f"/v1/requests/{request_id}/events", headers=auth_header)
    assert stream.headers["content-type"].startswith("text/event-stream")
    payload = next(
        line[6:] for line in stream.text.splitlines() if line.startswith("data: ")
    )
    validate_body(schema, json.loads(payload))
    assert json.loads(payload) == status.json()


@pytest.mark.integration
def test_health_and_auth_failures_use_shared_contract(client):
    document = dereference(read(SPEC))
    for path in ["/health/live", "/health/ready"]:
        response = client.get(path)
        assert response.status_code == 200
        validate_body(
            document["paths"][path]["get"]["responses"]["200"]["content"][
                "application/json"
            ]["schema"],
            response.json(),
        )
    error_schema = document["paths"]["/me"]["get"]["responses"]["401"]["content"][
        "application/json"
    ]["schema"]
    validate_body(error_schema, client.get("/v1/me").json())
