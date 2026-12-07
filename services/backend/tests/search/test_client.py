import httpx
import pytest
from services.backend.api.search.model_client import ModelServiceClient
from services.backend.api.search.types import Failure


def test_bad_models_and_overlength_never_rank():
    for change, code in [
        ({"tokenCount": 33}, "QUERY_TOO_LONG"),
        ({"revision": "old"}, "MODEL_UNAVAILABLE"),
        ({"vector": [1] * 1023}, "INVALID_EMBEDDING"),
        ({"vector": [0] * 1024}, "INVALID_EMBEDDING"),
    ]:
        paths = []

        def reply(req):
            paths.append(req.url.path)
            data = dict(model="PE-Core-L14-336", revision="rev", tokenCount=32, vector=[1] + [0] * 1023)
            return httpx.Response(200, json={**data, **change})

        with httpx.Client(base_url="http://localhost", transport=httpx.MockTransport(reply)) as http:
            with pytest.raises(Failure) as exc:
                ModelServiceClient(http, "rev").text("a beach")
            assert exc.value.code == code
            if code == "QUERY_TOO_LONG":
                assert paths == ["/tokenize"]
