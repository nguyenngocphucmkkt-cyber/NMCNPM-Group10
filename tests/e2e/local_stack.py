"""Chạy cả hệ thống trên một máy không có GPU và khóa Supabase/OpenAI, để thử app Android và smoke.

Thật: FastAPI, PostgreSQL + pgvector + PostGIS với 001-008, worker, PaddleOCR, ranh giới tỉnh (nếu đã
chuẩn bị). Thay thế, xem fixture_services.py: Storage trên đĩa, LLM theo mẫu câu, encoder màu.
--real-model-url kết nối PE-Core trên máy thay encoder màu; --translations dùng bản dịch đã ghi.

    $env:LOCAL_STACK_DATABASE_URL = "postgresql://...@127.0.0.1:5432/ten_db_rieng"
    $env:DEMO_ACCOUNT_A_PASSWORD = "..."; $env:DEMO_ACCOUNT_B_PASSWORD = "..."
    services\\backend\\.venv\\Scripts\\python.exe tests\\e2e\\local_stack.py

--real-llm dùng OPENAI_API_KEY trong môi trường thay cho LLM theo mẫu câu.
--real-model-url http://127.0.0.1:8002 --translations <json> dùng PE-Core với bản dịch cố định.
"""

import argparse
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).parent))
import fixture_services as fx  # noqa: E402
import psycopg  # noqa: E402
import uvicorn  # noqa: E402
from api.adapters import ProvinceCatalog  # noqa: E402
from api.auth.seed import seed_accounts  # noqa: E402
from api.composition import Gateways  # noqa: E402
from api.core.config import Settings  # noqa: E402
from api.main import create_app  # noqa: E402
from encoder import REVISION
from psycopg.rows import dict_row  # noqa: E402

sys.path.insert(0, str(fx.ROOT / "db"))
sys.path.insert(0, str(fx.ROOT / "db/seed/phuc_provinces"))
import import_provinces  # noqa: E402
import migrate  # noqa: E402

PROVINCES = fx.ROOT / "demo/private/provinces"


def prepare_database(settings):
    with psycopg.connect(
        **settings.connection_kwargs(), autocommit=True, row_factory=dict_row
    ) as conn:
        conn.execute("CREATE SCHEMA IF NOT EXISTS extensions")
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector SCHEMA extensions")
        conn.execute("CREATE EXTENSION IF NOT EXISTS postgis SCHEMA extensions")
        migrate.apply(conn, fx.ROOT / "db/migrations")
        seed_accounts(conn, settings)
        if conn.execute("SELECT count(*) n FROM provinces").fetchone()["n"] == 0:
            geojson, manifest = PROVINCES / "vnm_admin1.geojson", PROVINCES / "vnm_admin1.manifest.json"
            if not geojson.is_file():
                print("Chưa có ranh giới tỉnh (db/seed/phuc_provinces/README.md); ảnh có GPS sẽ không có tỉnh.")
                return
            rows = import_provinces.validate(
                json.loads(geojson.read_text(encoding="utf-8")),
                json.loads(manifest.read_text(encoding="utf-8")),
            )
            print(f"Đã nạp {import_provinces.apply(conn, rows)} tỉnh/thành.")


def serve(app, port):
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    while not server.started:
        if not thread.is_alive():
            raise SystemExit(f"Không mở được cổng {port}.")
        time.sleep(0.05)
    return server, thread


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--model-port", type=int, default=8012)
    parser.add_argument("--storage", type=Path, default=fx.ROOT / "demo/private/local-stack")
    parser.add_argument("--real-llm", action="store_true")
    parser.add_argument("--worker-python", type=Path, help="Python đã cài phụ thuộc OCR của worker")
    parser.add_argument("--real-model-url", help="Dịch vụ PE-Core trên loopback, dùng thay encoder màu")
    parser.add_argument("--translations", type=Path, help="JSON các cặp mô tả tiếng Việt và bản dịch cố định")
    args = parser.parse_args()
    if args.real_model_url:
        if urlparse(args.real_model_url).hostname not in ("127.0.0.1", "localhost", "::1"):
            parser.error("PE-Core phải chạy trên loopback")
        if not (args.real_llm or args.translations):
            parser.error("Cần --real-llm hoặc --translations để biết nguồn bản dịch")
    url = os.environ.get("LOCAL_STACK_DATABASE_URL", "")
    if urlparse(url).hostname not in ("127.0.0.1", "localhost", "::1"):
        raise SystemExit("Cần LOCAL_STACK_DATABASE_URL trỏ tới PostgreSQL trên máy này.")

    # Giá trị truyền thẳng có ưu tiên cao hơn .env, nên stack không bao giờ dùng DB hay bucket thật.
    settings = Settings(
        app_env="test",
        database_url=None,
        test_database_url=url,
        test_database_schema=None,
        demo_storage_limit_bytes=100 * 1024 * 1024,
        model_service_url=args.real_model_url or f"http://127.0.0.1:{args.model_port}",
        model_revision=REVISION if args.real_model_url else fx.FIXTURE_REVISION,
        supabase_url=None,
        supabase_service_role_key=None,
    )
    if args.real_llm and settings.openai_api_key is None:
        raise SystemExit("--real-llm cần OPENAI_API_KEY.")
    prepare_database(settings)
    args.storage.mkdir(parents=True, exist_ok=True)
    storage = fx.DiskStorage(args.storage, f"http://localhost:{args.port}/v1")
    translations = json.loads(args.translations.read_text("utf-8")) if args.translations else None
    llm = None if args.real_llm else fx.RuleLlm(ProvinceCatalog().items, translations)
    app = create_app(settings, routers=(storage.router(),), gateways=Gateways(storage=storage, llm=llm))

    model = None if args.real_model_url else serve(fx.model_app(), args.model_port)
    api = serve(app, args.port)
    python = fx.ROOT / "services/worker/.venv/Scripts/python.exe"
    if not python.is_file():
        python = fx.ROOT / "services/worker/.venv/bin/python"
    if args.worker_python is not None:
        python = args.worker_python
    worker = subprocess.Popen(
        [str(python), str(fx.ROOT / "tests/e2e/local_worker.py"), str(args.storage)],
        env={
            **os.environ,
            "PYTHONUTF8": "1",
            "APP_ENV": "test",
            "DATABASE_URL": "",
            "TEST_DATABASE_URL": url,
            "TEST_DATABASE_SCHEMA": "",
            "MODEL_SERVICE_URL": settings.model_service_url,
            "MODEL_REVISION": settings.model_revision,
        },
    )
    print(
        f"API http://localhost:{args.port}/v1 | LLM {'OpenAI' if args.real_llm else 'THEO MẪU CÂU'}"
        f" | encoder {'PE-Core' if args.real_model_url else 'MÀU'} | Storage ĐĨA | OCR PaddleOCR. Ctrl+C để dừng.",
        flush=True,
    )
    try:
        while worker.poll() is None:
            time.sleep(1)
        raise SystemExit(f"Worker dừng với mã {worker.returncode}.")
    except KeyboardInterrupt:
        pass
    finally:
        worker.terminate()
        for server, thread in ([api, model] if model is not None else [api]):
            server.should_exit = True
            thread.join(10)


if __name__ == "__main__":
    main()
