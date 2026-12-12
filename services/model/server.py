"""Start with python -m uvicorn server:app --host 127.0.0.1 --port 8002."""

import asyncio
import ipaddress
import os
import io
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, ConfigDict, StringConstraints
from typing import Annotated
from encoder import Encoder, ModelError, MODEL

MAX_BYTES = 20 * 1024 * 1024


class TextInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4096)]


def create_app(factory=Encoder):
    @asynccontextmanager
    async def lifespan(app):
        app.state.encoder = factory()
        app.state.image_slot = asyncio.Semaphore(1)
        yield
        del app.state.encoder

    app = FastAPI(title="Group10 PE-Core", lifespan=lifespan)

    @app.exception_handler(ModelError)
    async def model_error(request, exc):
        return JSONResponse(
            {"code": exc.code, "message": str(exc), "retryable": exc.retryable}, status_code=exc.status
        )

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return await model_error(request, ModelError("INVALID_INPUT", "Nội dung không hợp lệ."))

    @app.post("/tokenize")
    def tokenize(body: TextInput):
        return {
            "tokenCount": app.state.encoder.count(body.text),
            "model": MODEL,
            "revision": app.state.encoder.revision,
        }

    @app.post("/encode/text")
    def text(body: TextInput):
        return app.state.encoder.encode(body.text)

    @app.post("/encode/image")
    async def image(request: Request):
        async with app.state.image_slot:
            return await read_image(request)

    async def read_image(request):
        media = request.headers.get("content-type", "").split(";")[0].lower()
        if media not in ("image/jpeg", "image/png"):
            raise ModelError("INVALID_IMAGE", "Chỉ nhận ảnh JPEG hoặc PNG.", 415)
        buf = io.BytesIO()
        async for chunk in request.stream():
            if buf.tell() + len(chunk) > MAX_BYTES:
                raise ModelError("INVALID_IMAGE", "Tệp ảnh quá lớn.", 413)
            buf.write(chunk)
        buf.seek(0)

        def process():
            try:
                with Image.open(buf) as img:
                    # MPO là tệp JPEG kèm ảnh phụ; Pillow mặc định đọc ảnh chính.
                    kind = "JPEG" if img.format == "MPO" else img.format
                    if Image.MIME.get(kind) != media or img.width * img.height > 40_000_000:
                        raise ModelError("INVALID_IMAGE", "Định dạng hoặc kích thước ảnh không hợp lệ.")
                    img.load()
                    return app.state.encoder.encode(img, image=True)
            except (UnidentifiedImageError, Image.DecompressionBombError, OSError, ValueError):
                raise ModelError("INVALID_IMAGE", "Không đọc được ảnh.") from None

        return await run_in_threadpool(process)

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    host = os.getenv("MODEL_SERVICE_HOST", "127.0.0.1")
    if host != "localhost" and not ipaddress.ip_address(host).is_loopback:
        raise SystemExit("Dịch vụ mô hình chỉ lắng nghe trên loopback.")
    uvicorn.run(app, host=host, port=int(os.getenv("MODEL_SERVICE_PORT", 8002)))
