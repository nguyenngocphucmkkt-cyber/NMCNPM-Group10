"""Worker/model HTTP compatibility; Huy's server runs with an explicitly fake encoder.

No database, Storage, checkpoint download, CUDA, or real embedding inference is used.
Run in a checkout containing services/model from the Search owner's branch.
"""

import importlib.util
import io
import sys
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
MODEL = ROOT / "services/model"
pytestmark = pytest.mark.skipif(
    not (MODEL / "server.py").is_file(),
    reason="Model service source not in this checkout",
)


def load_module(name, file, monkeypatch):
    spec = importlib.util.spec_from_file_location(name, file)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, name, module)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    "out_of_memory", [False, True], ids=["vector-1024", "oom-not-retried"]
)
def test_worker_client_calls_model_owner_server(monkeypatch, out_of_memory):
    monkeypatch.syspath_prepend(str(ROOT / "services/worker"))
    from image_worker.config import WorkerSettings
    from image_worker.encoder import ExpectedModel, ModelServiceClient
    from image_worker.errors import ProcessingError
    from image_worker.preflight import check_model

    encoder = load_module("encoder", MODEL / "encoder.py", monkeypatch)
    server = load_module(
        "_group10_model_handoff_server", MODEL / "server.py", monkeypatch
    )
    seen = []

    class FakeEncoder:
        revision = encoder.REVISION

        def count(self, text):
            assert text == "a"
            return 3

        def encode(self, value, *, image=False):
            assert image and isinstance(value, Image.Image)
            if out_of_memory:
                raise encoder.ModelError(
                    "MODEL_OUT_OF_MEMORY", "Fixture OOM", 503, retryable=True
                )
            return {
                "vector": [1.0] + [0.0] * 1023,
                "model": encoder.MODEL,
                "revision": self.revision,
            }

    with TestClient(server.create_app(factory=FakeEncoder)) as app:

        def handle(request):
            seen.append(
                (request.method, request.url.path, request.headers["content-type"])
            )
            response = app.post(
                request.url.path,
                content=request.content,
                headers={"Content-Type": request.headers["content-type"]},
            )
            return httpx.Response(response.status_code, json=response.json())

        settings = WorkerSettings.from_env(
            {
                "MODEL_REVISION": encoder.REVISION,
                "MODEL_CHECKPOINT": "C:/models/local.pt",
            }
        )
        transport = httpx.MockTransport(handle)
        assert check_model(settings, transport)["ok"] is True
        client = ModelServiceClient(
            "http://127.0.0.1:8002",
            ExpectedModel(encoder.MODEL, encoder.REVISION, 1024),
            transport=transport,
        )
        data = io.BytesIO()
        Image.new("RGB", (8, 8), "white").save(data, "JPEG")
        try:
            if out_of_memory:
                with pytest.raises(ProcessingError) as failure:
                    client.encode_image(data.getvalue(), "image/jpeg")
                assert failure.value.code == "MODEL_OUT_OF_MEMORY"
                assert failure.value.retryable is False
            else:
                result = client.encode_image(data.getvalue(), "image/jpeg")
                assert len(result.vector) == 1024
                assert (
                    result.model_name == encoder.MODEL
                    and result.model_version == encoder.REVISION
                )
        finally:
            client.close()
    assert seen == [
        ("POST", "/tokenize", "application/json"),
        ("POST", "/encode/image", "image/jpeg"),
    ]
