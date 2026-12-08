"""Optional integration with a live PE-Core HTTP server and a disposable PostgreSQL database."""

from io import BytesIO
import json
import os
from uuid import uuid4
import httpx
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw
from services.backend.api.search.model_client import ModelServiceClient
from .sandbox import A, isolated, photo


def main():
    image = Image.new("RGB", (336, 336), "white")
    ImageDraw.Draw(image).ellipse((55, 55, 281, 281), fill="red")
    data = BytesIO()
    image.save(data, format="PNG")
    with (
        isolated() as (app, svc),
        TestClient(app) as http,
        httpx.Client(base_url=os.environ["MODEL_SERVICE_URL"], timeout=60) as client,
    ):
        model = ModelServiceClient(client, os.environ["MODEL_REVISION"])
        svc.model = model
        svc.translate = {"hình tròn đỏ": "a red circle", "mô tả dài": " ".join(["cat"] * 31)}.__getitem__
        image_vector = model.image(data.getvalue(), "image/png")
        with svc.connect() as db:
            db.execute(
                """INSERT INTO library_search_photos(photo_id,owner_id,lifecycle,metadata_status,
                ocr_status,embedding_status,uploaded_at,model_name,model_version,embedding)
                VALUES (%s,%s,'ACTIVE','SUCCEEDED','SUCCEEDED','SUCCEEDED',now(),%s,%s,%s::vector)""",
                (photo(101), A, model.model, model.revision, json.dumps(image_vector)),
            )

        def search(value):
            return http.post(
                "/v1/searches",
                headers={"Authorization": "Bearer fixture-a"},
                json={"criteria": {"contentText": value}, "requestId": str(uuid4())},
            )

        response = search("hình tròn đỏ")
        response.raise_for_status()
        assert response.json()["items"][0]["photoId"] == str(photo(101))
        over = search("mô tả dài")
        assert over.status_code == 422 and over.json()["code"] == "QUERY_TOO_LONG"
        print(
            json.dumps(
                {
                    "actualRank": 1,
                    "tokenLimitHttp": 422,
                    "tokenLimitCode": over.json()["code"],
                    "revision": model.revision,
                    "translation": "fixture",
                    "database": "PostgreSQL/pgvector",
                }
            )
        )


if __name__ == "__main__":
    main()
