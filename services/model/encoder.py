"""One PE-Core instance shared by image and text encoders."""

from contextlib import redirect_stdout
import hashlib
import os
from pathlib import Path
from threading import Lock

MODEL = "PE-Core-L14-336"
REVISION = "bafb0f76541d399057e980a25947f67acec76575"
WEIGHTS_SHA256 = "0cdab5b338cbaa1e7a5dcd1b2fb4c9f4d5df1abd289564658edbab64a650e7e8"
DIMENSION = 1024
CONTEXT = 32


class ModelError(Exception):
    def __init__(self, code, message, status=422, retryable=False):
        super().__init__(message)
        self.code, self.status, self.retryable = code, status, retryable


class Encoder:
    def __init__(self):
        import torch
        from core.vision_encoder.pe import CLIP
        from core.vision_encoder.transforms import get_image_transform, get_text_tokenizer
        from huggingface_hub import hf_hub_download

        self.torch = torch
        self.revision = os.environ["MODEL_REVISION"]
        if self.revision != REVISION or int(os.getenv("MODEL_EMBEDDING_DIM", DIMENSION)) != DIMENSION:
            raise RuntimeError("Unverified PE-Core revision or dimension")
        if os.getenv("MODEL_DEVICE", "cuda") != "cuda" or not torch.cuda.is_available():
            raise RuntimeError("PE-Core requires the approved CUDA profile")
        path = os.getenv("MODEL_CHECKPOINT", MODEL)
        if path == MODEL:
            path = hf_hub_download("facebook/" + MODEL, MODEL + ".pt", revision=self.revision)
        with Path(path).open("rb") as weights:
            if hashlib.file_digest(weights, "sha256").hexdigest() != WEIGHTS_SHA256:
                raise RuntimeError("Checkpoint SHA-256 mismatch")
        # Upstream prints checkpoint diagnostics; reserve stdout for benchmark JSON.
        import sys

        with redirect_stdout(sys.stderr):
            self.model = (
                CLIP.from_config(MODEL, pretrained=True, checkpoint_path=str(path)).float().eval().cuda()
            )
        self.tokenizer = get_text_tokenizer(CONTEXT)
        self.transform = get_image_transform(self.model.image_size)
        self.lock = Lock()

    def count(self, text):
        # PE-Core's SOT and EOT occupy two positions in its 32-position context.
        with self.lock:
            return len(self.tokenizer.encode(text)) + 2

    def encode(self, value, *, image=False):
        if not image and self.count(value) > CONTEXT:
            raise ModelError("QUERY_TOO_LONG", "Hãy rút gọn mô tả đã dịch còn tối đa 32 token.")
        torch = self.torch
        with (
            self.lock,
            torch.inference_mode(),
            torch.autocast("cuda", dtype=torch.float16, cache_enabled=False),
        ):
            try:
                if image:
                    features = self.model.encode_image(
                        self.transform(value).unsqueeze(0).cuda(), normalize=True
                    )
                else:
                    features = self.model.encode_text(self.tokenizer([value]).cuda(), normalize=True)
                features = features.squeeze(0).float()
                if (
                    features.shape != (DIMENSION,)
                    or not torch.isfinite(features).all()
                    or features.norm() == 0
                ):
                    raise ModelError("INVALID_EMBEDDING", "Vector không hợp lệ.", 503)
                return {"vector": features.cpu().tolist(), "model": MODEL, "revision": self.revision}
            except torch.cuda.OutOfMemoryError:
                raise ModelError("MODEL_OUT_OF_MEMORY", "Không đủ VRAM cho yêu cầu này.", 503) from None
