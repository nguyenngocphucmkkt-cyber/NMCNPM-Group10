import httpx
import pytest

from image_worker.config import WorkerSettings, load_dotenv
from image_worker.errors import NEVER_RETRY, ProcessingError, unexpected
from image_worker.steps import JobType, StepRunner
from image_worker.storage import SupabaseStorageReader


def test_never_retry_codes_cannot_be_marked_retryable():
    for code in NEVER_RETRY:
        assert ProcessingError(code, "x", True).retryable is False


def test_unexpected_error_hides_message():
    error = unexpected(ValueError("chứa dữ liệu riêng 0912345678"), step="OCR")
    assert "0912345678" not in error.reason and error.retryable


def test_worker_memory_error_is_bounded_retry(image_factory):
    class Exploding:
        name = "fake"

        def recognize(self, image):
            raise MemoryError

    with pytest.raises(ProcessingError) as error:
        StepRunner(ocr_engine=Exploding(), encoder=None, max_pixels=10**7).run(JobType.OCR, image_factory())
    assert error.value.retryable


def base_env(**extra):
    env = {"APP_ENV": "test", "TEST_DATABASE_URL": "postgresql://u@localhost/db"}
    env.update(extra)
    return env


def test_defaults_follow_env_example():
    settings = WorkerSettings.from_env(base_env())
    assert (settings.lease_seconds, settings.heartbeat_seconds, settings.max_attempts) == (120, 30, 3)
    assert settings.retry_delays == (5, 15)
    assert settings.storage_bucket == "photos-test"
    assert settings.ocr_languages == ("vi", "en")


def test_checkpoint_file_does_not_change_wire_model_identity():
    from image_worker.__main__ import _encoder

    settings = WorkerSettings.from_env(base_env(MODEL_CHECKPOINT="C:/models/local.pt", MODEL_REVISION="revision-1"))
    client = _encoder(settings)
    try:
        assert settings.model_name == client.expected.name == "PE-Core-L14-336"
        assert client.expected.revision == "revision-1"
    finally:
        client.close()


def test_describe_does_not_leak_secrets():
    settings = WorkerSettings.from_env(
        base_env(SUPABASE_URL="https://x.supabase.co", SUPABASE_SERVICE_ROLE_KEY="sb_secret_SHOULD_NOT_LEAK")
    )
    assert "SHOULD_NOT_LEAK" not in repr(settings)
    assert "SHOULD_NOT_LEAK" not in str(settings.describe())
    assert "postgresql://" not in str(settings.describe())


@pytest.mark.parametrize(
    "extra",
    [
        {"APP_ENV": "prod"},
        {"MAX_JOB_ATTEMPTS": "4"},
        {"WORKER_HEARTBEAT_SECONDS": "90"},
        {"WORKER_RETRY_DELAYS_SECONDS": "5"},
        {"TEST_DATABASE_SCHEMA": "public"},
        {"TEST_STORAGE_BUCKET": "photos"},
        {"MODEL_EMBEDDING_DIM": "768"},
    ],
)
def test_invalid_config_rejected(extra):
    with pytest.raises(ProcessingError):
        WorkerSettings.from_env(base_env(**extra))


def test_live_requires_verify_full():
    settings = WorkerSettings.from_env(
        {"APP_ENV": "live", "DATABASE_URL": "postgresql://u@h/db?sslmode=require"}
    )
    with pytest.raises(ProcessingError):
        settings.connection_kwargs()


def test_test_profile_search_path():
    options = WorkerSettings.from_env(base_env(TEST_DATABASE_SCHEMA="test_group10")).connection_kwargs()
    assert "search_path=test_group10,extensions" in options["options"]


def storage(handler):
    return SupabaseStorageReader(
        "https://demo.supabase.co", "sb_secret_x", "photos-test", transport=httpx.MockTransport(handler)
    )


def test_storage_reader_uses_bucket_path_and_secret_header():
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        seen["apikey"] = request.headers.get("apikey")
        seen["auth"] = request.headers.get("authorization")
        return httpx.Response(200, content=b"abc")

    assert storage(handler).read("owner/photo.jpg", 10) == b"abc"
    assert seen["url"] == "https://demo.supabase.co/storage/v1/object/photos-test/owner/photo.jpg"
    assert seen["apikey"] == "sb_secret_x" and seen["auth"] is None


@pytest.mark.parametrize(
    "status, code, retryable",
    [
        (404, "STORAGE_NOT_FOUND", False),
        (403, "STORAGE_FORBIDDEN", False),
        (503, "STORAGE_UNAVAILABLE", True),
    ],
)
def test_storage_errors_classified(status, code, retryable):
    with pytest.raises(ProcessingError) as error:
        storage(lambda r: httpx.Response(status)).read("a/b.jpg", 10)
    assert (error.value.code, error.value.retryable) == (code, retryable)


def test_storage_reader_limits_size_and_rejects_traversal():
    with pytest.raises(ProcessingError) as error:
        storage(lambda r: httpx.Response(200, content=b"x" * 11)).read("a/b.jpg", 10)
    assert error.value.code == "IMAGE_TOO_LARGE"
    with pytest.raises(ProcessingError):
        storage(lambda r: httpx.Response(200)).read("../x", 10)


def test_dotenv_expands_references_like_backend(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    file = tmp_path / ".env"
    file.write_text("DATABASE_URL=postgresql://u@h/db\nTEST_DATABASE_URL=${DATABASE_URL}\n", encoding="utf-8")
    assert load_dotenv(file)["TEST_DATABASE_URL"] == "postgresql://u@h/db"
