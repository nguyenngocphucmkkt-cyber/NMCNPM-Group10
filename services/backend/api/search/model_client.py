import math
import os
import httpx
from .types import Failure


class ModelServiceClient:
    def __init__(self, client: httpx.Client, revision: str):
        self.client, self.revision = client, revision
        self.model = "PE-Core-L14-336"

    def post(self, path, **kwargs):
        try:
            response = self.client.post(path, **kwargs)
            result = response.json()
            if not response.is_success:
                raise Failure(result["code"], result["message"], response.status_code, result["retryable"])
            if (result["model"], result["revision"]) != (self.model, self.revision):
                raise ValueError("model identity")
            return result
        except (httpx.HTTPError, ValueError, TypeError, KeyError) as exc:
            raise Failure("MODEL_UNAVAILABLE", "Dịch vụ mã hóa ảnh chưa sẵn sàng.", 503, True) from exc

    def vector(self, result):
        v = result.get("vector")
        if (
            not isinstance(v, list)
            or len(v) != 1024
            or any(type(x) not in (int, float) or not math.isfinite(x) for x in v)
            or not any(v)
        ):
            raise Failure("INVALID_EMBEDDING", "Dịch vụ trả vector không hợp lệ.", 503)
        return v

    def text(self, value):
        n = self.post("/tokenize", json={"text": value}).get("tokenCount")
        if type(n) is not int or n < 2:
            raise Failure("INVALID_TOKEN_COUNT", "Dịch vụ trả số token không hợp lệ.", 503)
        if n > int(os.getenv("SEARCH_MAX_QUERY_TOKENS", 32)):
            raise Failure("QUERY_TOO_LONG", "Hãy rút gọn mô tả.", 422)
        return self.vector(self.post("/encode/text", json={"text": value}))

    def image(self, data, media_type):
        return self.vector(self.post("/encode/image", content=data, headers={"Content-Type": media_type}))
