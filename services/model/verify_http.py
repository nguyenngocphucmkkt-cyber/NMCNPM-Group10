"""Probe three loopback endpoints with real PE-Core after starting one service process."""

from io import BytesIO
import json
import os
import math
import httpx
from PIL import Image, ImageDraw


def main():
    base = os.getenv("MODEL_SERVICE_URL", "http://127.0.0.1:8002")
    with httpx.Client(base_url=base, timeout=60) as client:

        def post(path, **data):
            res = client.post(path, **data)
            res.raise_for_status()
            return res.json()

        counts = []
        for n in (30, 31):
            text = " ".join(["cat"] * n)
            counts.append(post("/tokenize", json={"text": text})["tokenCount"])
            response = client.post("/encode/text", json={"text": text})
            if n == 30:
                response.raise_for_status()
            else:
                assert response.status_code == 422 and response.json()["code"] == "QUERY_TOO_LONG"
        assert counts == [32, 33]
        image = Image.new("RGB", (336, 336), "white")
        ImageDraw.Draw(image).ellipse((55, 55, 281, 281), fill="red")
        img = BytesIO()
        image.save(img, format="PNG")
        a = post("/encode/image", content=img.getvalue(), headers={"Content-Type": "image/png"})
        b = post("/encode/text", json={"text": "a red circle"})
        assert a["model"] == b["model"] == "PE-Core-L14-336"
        assert a["revision"] == b["revision"] == os.environ["MODEL_REVISION"]
        for item in (a, b):
            assert len(item["vector"]) == 1024
            assert all(math.isfinite(v) for v in item["vector"])
        print(
            json.dumps(
                {
                    "tokens": counts,
                    "overLimitCode": "QUERY_TOO_LONG",
                    "imageDims": len(a["vector"]),
                    "textDims": len(b["vector"]),
                    "revision": a["revision"],
                }
            )
        )


if __name__ == "__main__":
    main()
