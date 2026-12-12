"""Measure login, library, OCR search and PE search with 1, 5 and 10 independent local users.

Run against a disposable local_stack (PE-Core and fixed translations for “biển”).
Seeded test accounts and their photos remain in that test database so runs can be inspected.
"""

import argparse
import json
import math
import os
import secrets
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from itertools import repeat
from pathlib import Path
from threading import Barrier
from time import monotonic, sleep
from urllib.parse import urlparse
from uuid import uuid4

import httpx
import psycopg
from api.core.config import Settings
from api.core.security import PASSWORDS

ROOT = Path(__file__).resolve().parents[2]


def upload(client, headers, name, data):
    request, item = str(uuid4()), str(uuid4())
    body = {
        "requestId": request,
        "items": [{"name": name, "itemId": item, "sizeBytes": len(data)}],
    }
    client.post("uploads", headers=headers, json=body).raise_for_status()
    media = "image/png" if name.endswith(".png") else "image/jpeg"
    response = client.put(
        f"uploads/{request}/items/{item}",
        headers={**headers, "Content-Type": media},
        content=data,
    )
    response.raise_for_status()
    return response.json()["photo"]["photoId"]


def login(client, email, password):
    response = client.post("auth/login", json={"email": email, "password": password})
    response.raise_for_status()
    return {"Authorization": "Bearer " + response.json()["accessToken"]}


def measure(base, db_url):
    run_id = uuid4().hex[:12]
    password = secrets.token_urlsafe(28)
    encoded = PASSWORDS.hash(password)
    emails = [f"load-{run_id}-{index}@example.invalid" for index in range(10)]
    fixtures = ROOT / "demo/fixtures/images"
    ocr = (fixtures / "controlled/ocr_vietnamese_lines.png").read_bytes()
    sea = (fixtures / "natural/bien_nha_trang.jpg").read_bytes()
    accounts = {}
    with (
        psycopg.connect(db_url, autocommit=True) as conn,
        httpx.Client(base_url=base, timeout=60) as client,
    ):
        plan = conn.execute(
            "SELECT plan_id FROM users WHERE email='demo.a@example.com'"
        ).fetchone()[0]
        for email in emails:
            owner = uuid4()
            with conn.transaction():
                conn.execute(
                    "INSERT INTO users(user_id,email,display_name,plan_id) VALUES(%s,%s,%s,%s)",
                    (owner, email, "Test tải đồng thời", plan),
                )
                conn.execute(
                    "INSERT INTO login_credentials(user_id,password_hash) VALUES(%s,%s)",
                    (owner, encoded),
                )
            try:
                headers = login(client, email, password)
            except httpx.HTTPStatusError as error:
                if error.response.status_code != 429:
                    raise
                sleep(int(error.response.headers["Retry-After"]) + 1)
                headers = login(client, email, password)
            accounts[email] = (
                upload(client, headers, "Đà Lạt.png", ocr),
                upload(client, headers, "Biển.jpg", sea),
            )
        ids = [i for pair in accounts.values() for i in pair]
        deadline = monotonic() + 300
        while conn.execute(
            "SELECT count(*) FROM photos WHERE photo_id=ANY(%s::uuid[]) AND ocr_status='SUCCEEDED' AND embedding_status='SUCCEEDED'",
            (ids,),
        ).fetchone()[0] < len(ids):
            if monotonic() > deadline:
                raise RuntimeError("Indexing deadline exceeded")
            sleep(1)

    def journey(email, gate):
        with httpx.Client(base_url=base, timeout=60) as client:
            gate.wait(timeout=30)
            durations = {}

            def timed(step, fn):
                start = monotonic()
                value = fn()
                durations[step] = (monotonic() - start) * 1000
                return value

            headers = timed("login", lambda: login(client, email, password))
            library = timed("library", lambda: client.get("photos", headers=headers))
            library.raise_for_status()
            expected = accounts[email]
            if {i["photoId"] for i in library.json()["items"]} != set(expected):
                raise RuntimeError("Library differs from isolated account")
            for step, query, target in [
                ("ocr", {"ocrKeyword": "Đà Lạt"}, expected[0]),
                ("pe", {"contentText": "biển"}, expected[1]),
            ]:

                def search(query=query):
                    return client.post(
                        "searches",
                        headers=headers,
                        json={"requestId": str(uuid4()), "criteria": query},
                    )

                response = timed(step, search)
                response.raise_for_status()
                hits = [h["photoId"] for h in response.json()["items"]]
                if not hits or hits[0] != target or not set(hits).issubset(expected):
                    raise RuntimeError("Unexpected ranked result for " + step)
            return durations

    # All clients share localhost: keep fixture setup and preceding cohorts out of the
    # login rate-limit window. Each measured cohort still issues simultaneous logins.
    rate = Settings()
    rows = []
    admitted = len(accounts)
    for count in (1, 5, 10):
        if admitted + count > rate.auth_login_rate_limit:
            sleep(rate.auth_login_rate_window_seconds + 1)
            admitted = 0
        admitted += count
        gate = Barrier(count)
        with ThreadPoolExecutor(max_workers=count) as pool:
            observations = list(
                pool.map(journey, emails[:count], repeat(gate, count))
            )
        rows.append(
            {
                "accounts": count,
                "successfulJourneys": len(observations),
                "p95ms": {
                    k: round(
                        sorted(row[k] for row in observations)[
                            math.ceil(0.95 * count) - 1
                        ]
                    )
                    for k in observations[0]
                },
                "samplesMs": [
                    {k: round(v) for k, v in row.items()} for row in observations
                ],
            }
        )
    return {
        "finishedAt": datetime.now(UTC).isoformat(timespec="seconds"),
        "imagesPerAccount": 2,
        "encoder": "PE-Core-L14-336",
        "translations": "fixed",
        "runs": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    dsn = os.environ["LOCAL_STACK_DATABASE_URL"]
    if any(
        urlparse(u).hostname not in ("localhost", "127.0.0.1", "::1")
        for u in (args.base, dsn)
    ):
        parser.error("Use a disposable database and API on loopback")
    args.output.write_text(
        json.dumps(measure(args.base.rstrip("/") + "/", dsn), indent=2) + "\n",
        encoding="utf-8",
    )
