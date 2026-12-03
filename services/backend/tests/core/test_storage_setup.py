import httpx
import pytest

from api.core.config import Settings
from api.core.storage_setup import ensure_private_bucket


def settings(profile="live", server_key="test-only-key"):
    return Settings(
        _env_file=None,
        app_env=profile,
        supabase_url="https://test.invalid",
        supabase_service_role_key=server_key,
    )


@pytest.mark.parametrize("profile,expected_bucket", [("live", "photos"), ("test", "photos-test")])
@pytest.mark.parametrize("server_key", ["test-only-key", "sb_secret_test-only-key"])
def test_bucket_creation_is_private_and_repeatable(profile, expected_bucket, server_key):
    bucket = None
    calls = []

    def respond(request):
        nonlocal bucket
        calls.append(request.method)
        assert request.headers["apikey"] == server_key
        if server_key.startswith("sb_secret_"):
            assert "authorization" not in request.headers
        else:
            assert request.headers["authorization"] == "Bearer " + server_key
        if request.method == "POST":
            import json

            bucket = json.loads(request.content)
            assert bucket["id"] == bucket["name"] == expected_bucket
            assert bucket["public"] is False
            return httpx.Response(200, json={"name": bucket["name"]})
        assert request.url.path.endswith("/bucket/" + expected_bucket)
        return httpx.Response(200, json=bucket) if bucket else httpx.Response(404)

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        ensure_private_bucket(settings(profile, server_key), client)
        ensure_private_bucket(settings(profile, server_key), client)
    assert calls.count("POST") == 1


def test_public_bucket_is_not_silently_reused_or_modified():
    with httpx.Client(
        transport=httpx.MockTransport(
            lambda request: httpx.Response(200, json={"id": "photos", "public": True})
        )
    ) as client:
        with pytest.raises(ValueError, match="public"):
            ensure_private_bucket(settings(), client)
