"""Repeat the GPU-dependent portions of U016 on a local model and disposable pgvector DB.

The two photos are encoded by the live model. Auth, translations and the library projection
are fixtures. Upload, worker, external LLM and Android must still be checked on the demo stack.
"""

import json
import os
from datetime import UTC, datetime
from uuid import uuid4

import httpx
from fastapi.testclient import TestClient
from services.backend.api.search.model_client import ModelServiceClient

from .sandbox import ROOT, A, isolated, photo


def main():
    files = ["bien_nha_trang.jpg", "thac_datanla.jpg"]
    names = {str(photo(index)): name for index, name in enumerate(files, 101)}
    translations = {"biển": "beach"}
    translations.update({" ".join(["biển"] * n): " ".join(["beach"] * n) for n in (30, 31)})
    with (
        isolated() as (app, service),
        TestClient(app) as api,
        httpx.Client(base_url=os.environ["MODEL_SERVICE_URL"], timeout=90) as http,
    ):
        model = ModelServiceClient(http, os.environ["MODEL_REVISION"])
        service.model = model
        service.translate = translations.__getitem__

        def search(text):
            return api.post(
                "/v1/searches",
                headers={"Authorization": "Bearer fixture-a"},
                json={"criteria": {"contentText": text}, "requestId": str(uuid4())},
            )

        with service.connect() as db:
            for photo_id, name in names.items():
                payload = (ROOT / "demo/fixtures/images/natural" / name).read_bytes()
                vector = model.image(payload, "image/jpeg")
                db.execute(
                    """INSERT INTO library_search_photos(photo_id,owner_id,lifecycle,metadata_status,
                       ocr_status,embedding_status,uploaded_at,model_name,model_version,embedding)
                       VALUES (%s,%s,'ACTIVE','SUCCEEDED','SUCCEEDED','SUCCEEDED',now(),%s,%s,%s::vector)""",
                    (photo_id, A, model.model, model.revision, json.dumps(vector)),
                )
            query = model.text(translations["biển"])
            scores = db.execute(
                """SELECT photo_id, 1-(embedding <=> %s::vector) AS cosine
                   FROM library_search_photos WHERE owner_id=%s AND model_name=%s AND model_version=%s
                   ORDER BY cosine DESC""",
                (json.dumps(query), A, model.model, model.revision),
            ).fetchall()

        result = search("biển")
        result.raise_for_status()
        positions = {r["photoId"]: r["position"] for r in result.json()["items"]}
        photos = [
            {"file": names[str(pid)], "cosine": round(score, 6), "rank": positions.get(str(pid))}
            for pid, score in scores
        ]
        limits = []
        for n in (30, 31):
            source = " ".join(["biển"] * n)
            tokens = model.post("/tokenize", json={"text": translations[source]})["tokenCount"]
            reply = search(source)
            limits.append(
                {"tokens": tokens, "http": reply.status_code, "code": reply.json().get("code")}
            )
        sea, fall = (positions.get(str(photo(i))) for i in (101, 102))
        rank_ok = sea is not None and (fall is None or sea < fall)
        limits_ok = limits == [
            {"tokens": 32, "http": 200, "code": None},
            {"tokens": 33, "http": 422, "code": "QUERY_TOO_LONG"},
        ]
        print(
            json.dumps(
                {
                    "observedAtUtc": datetime.now(UTC).isoformat(timespec="seconds"),
                    "model": model.model,
                    "revision": model.revision,
                    "translation": "fixed: biển -> beach",
                    "cosineThreshold": float(os.getenv("SEARCH_MIN_COSINE", "0.16")),
                    "TC-U016-01": {
                        "http": result.status_code,
                        "status": result.json()["status"],
                        "total": result.json()["total"],
                        "photos": photos,
                        "matchesExpected": rank_ok,
                    },
                    "TC-U016-04": {"boundaries": limits, "matchesExpected": limits_ok},
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0 if rank_ok and limits_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
