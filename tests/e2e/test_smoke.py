import json
from pathlib import Path
from tempfile import TemporaryDirectory
import httpx
import pytest
from .smoke import run, SmokeError


@pytest.mark.parametrize("leak", [True, False])
def test_smoke_checks_every_boundary(leak):
    confirmations = []
    logged_out = []

    def transport(req):
        path = req.url.path.removeprefix("/v1/")
        bearer = req.headers.get("Authorization")
        if path == "auth/login":
            body = json.loads(req.content)
            assert set(body) == {"email", "password"}  # API từ chối trường lạ bằng 422.
            token = "b" if body["email"] == "bob" else "a"
            return httpx.Response(200, json={"accessToken": token})
        if path == "auth/logout":
            logged_out.append(bearer)
            return httpx.Response(204)
        if path == "me":
            result = {"userId": bearer}
        elif bearer == "Bearer b":
            return httpx.Response(200 if leak else 404, json={})
        elif path == "uploads":
            result = {}
        elif path.startswith("uploads/"):
            result = {"photo": {"photoId": "p"}}
        elif path.startswith("requests/"):
            result = {
                "status": "SUCCEEDED",
                "resultRef": "al",
                "items": [{"targetType": "photo", "targetId": "p", "status": "SUCCEEDED"}],
            }
        elif path == "photos/p":
            result = {k: "SUCCEEDED" for k in ("metadataStatus", "ocrStatus", "embeddingStatus")}
        elif path == "searches":
            result = {"searchId": "s", "nextOffset": None, "items": [{"photoId": "p", "available": True}]}
        elif path == "conversations":
            result = {"conversationId": "c"}
        elif path.endswith("messages"):
            result = {"reply": {"content": ""}, "proposal": {"proposalId": "prop", "version": 1}}
        elif path.endswith("confirm"):
            confirmations.append(req.content)
            result = {}
        elif path == "albums/al":
            result = {"photoIds": ["p"]}
        else:
            raise AssertionError(path)
        return httpx.Response(200, json=result)

    with (
        TemporaryDirectory() as temp,
        httpx.Client(base_url="http://localhost/v1/", transport=httpx.MockTransport(transport)) as http,
    ):
        image = Path(temp) / "x.png"
        image.write_bytes(b"fixture")
        if leak:
            with pytest.raises(SmokeError, match="HTTP 200"):
                run(http, [("alice", "a"), ("bob", "b")], image, "DEMO")
        else:
            run(http, [("alice", "a"), ("bob", "b")], image, "DEMO")
        assert len(confirmations) == 2 and confirmations[0] == confirmations[1]
        assert logged_out == ["Bearer a", "Bearer b"]
