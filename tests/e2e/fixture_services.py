"""Bản thay thế Storage, LLM và PE-Core để chạy cả hệ thống khi không có khóa dịch vụ hoặc GPU.

Dùng cho test tích hợp và stack cục bộ. Kết quả chạy với các lớp này KHÔNG chứng minh Supabase
Storage, OpenAI hay PE-Core hoạt động, và không dùng để đánh giá chất lượng tìm kiếm hay hiểu câu.
"""

import hashlib
import hmac
import io
import re
import secrets
import sys
import time
import unicodedata
from pathlib import Path
from urllib.parse import quote

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
for path in ("services/backend", "services/worker", "services/model"):
    if str(ROOT / path) not in sys.path:
        sys.path.append(str(ROOT / path))

from api.integrations.llm.models import ParsedIntent  # noqa: E402
from api.library.errors import storage_unavailable  # noqa: E402
from api.library.storage import StorageError  # noqa: E402

# Tên revision riêng để vector thử không bao giờ lẫn với vector PE-Core thật.
FIXTURE_REVISION = "fixture-colors-v1"


def plain(text):
    text = unicodedata.normalize("NFD", text.casefold()).replace("đ", "d")
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).split())


class DiskStorage:
    """Storage trên đĩa; URL ký hết hạn do chính API phục vụ. Worker đọc cùng thư mục."""

    def __init__(self, root, public_base):
        self.root, self.public_base = Path(root), public_base.rstrip("/")
        self.secret = secrets.token_bytes(32)
        # Tạo tệp này để lần ghi kế tiếp lỗi đúng một lần (ca TC-U006-05).
        self.fail_next = self.root / "fail-next-put"

    def path(self, key):
        target = (self.root / key).resolve()
        if not target.is_relative_to(self.root.resolve()):
            raise StorageError("Đường dẫn không hợp lệ.", False)
        return target

    def put(self, key, data, content_type):
        if self.fail_next.exists():
            self.fail_next.unlink()
            raise StorageError("Fixture: Storage lỗi tạm thời.")
        target = self.path(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        data.seek(0)
        target.write_bytes(data.read())

    def delete(self, key):
        self.path(key).unlink(missing_ok=True)
        return True

    def _signature(self, key, expires):
        return hmac.new(self.secret, f"{key}:{expires}".encode(), hashlib.sha256).hexdigest()

    def sign(self, key, ttl_seconds):
        if not self.path(key).is_file():
            raise storage_unavailable("Không thể cấp URL lúc này.")
        expires = int(time.time()) + ttl_seconds
        return f"{self.public_base}/fixture-storage/{quote(key)}?expires={expires}&sig={self._signature(key, expires)}"

    def router(self):
        router = APIRouter()

        @router.get("/fixture-storage/{key:path}", include_in_schema=False)
        def read(key: str, expires: int, sig: str):
            if expires < time.time() or not hmac.compare_digest(sig, self._signature(key, expires)):
                raise HTTPException(403)
            if not self.path(key).is_file():
                raise HTTPException(404)
            return FileResponse(self.path(key))

        return router


# Mỗi màu là một trục; mô tả khớp ảnh theo màu chủ đạo, không phải theo nội dung thật.
COLORS = {
    "red": ((200, 40, 40), ("do", "red", "hoa hong")),
    "orange": ((240, 140, 40), ("cam", "orange", "hoang hon", "sunset")),
    "yellow": ((240, 220, 70), ("vang", "yellow", "nang", "lua")),
    "green": ((50, 140, 60), ("xanh la", "green", "cay", "rung", "nui", "forest")),
    "blue": ((50, 110, 200), ("xanh duong", "blue", "bien", "troi", "ho", "sea", "beach")),
    "black": ((20, 20, 25), ("den", "black", "dem", "night")),
    "white": ((245, 245, 245), ("trang", "white", "giay", "bien bao", "document")),
}


class ColorEncoder:
    """Thay PE-Core sau đúng hợp đồng HTTP của services/model."""

    revision = FIXTURE_REVISION

    def count(self, text):
        return len(text.split()) + 2

    def encode(self, value, *, image=False):
        from encoder import CONTEXT, DIMENSION, MODEL, ModelError

        vector = [0.0] * DIMENSION
        if image:
            pixels = value.convert("RGB").resize((16, 16)).tobytes()
            for start in range(0, len(pixels), 3):
                rgb = pixels[start : start + 3]
                nearest = min(
                    range(len(COLORS)),
                    key=lambda i: sum((a - b) ** 2 for a, b in zip(rgb, list(COLORS.values())[i][0], strict=True)),
                )
                vector[nearest] += 1.0
        else:
            if self.count(value) > CONTEXT:
                raise ModelError("QUERY_TOO_LONG", "Hãy rút gọn mô tả đã dịch còn tối đa 32 token.")
            words = f" {plain(value)} "
            for index, (_, names) in enumerate(COLORS.values()):
                vector[index] = float(any(f" {name} " in words for name in names))
            if not any(vector):
                vector[-1] = 1.0  # Không nhận ra màu: vuông góc với mọi ảnh.
        norm = sum(x * x for x in vector) ** 0.5
        return {"vector": [x / norm for x in vector], "model": MODEL, "revision": self.revision}


def model_app():
    from server import create_app

    return create_app(factory=ColorEncoder)


class RuleLlm:
    """Thay LLM bằng vài mẫu câu cố định, đủ để chạy các luồng tìm ảnh và tạo album."""

    def __init__(self, provinces=(), translations=None):
        self.translations = translations
        self.provinces = tuple((name, plain(name)) for _, name in provinces)
        self.calls = 0
        self.error = None

    def close(self):
        pass

    def translateDescription(self, text):
        if self.error:
            raise self.error
        if self.translations is not None:
            if text not in self.translations:
                raise ValueError("Thiếu bản dịch thử nghiệm cho mô tả này.")
            return self.translations[text]
        return text

    def parseIntent(self, context):
        self.calls += 1
        if self.error:
            raise self.error
        text, words = context.text.strip().rstrip("."), f" {plain(context.text)} "
        current = context.state.currentTask
        task = None
        if " tao album " in words:
            task = "CREATE_ALBUM"
        elif re.search(r" (tim|loc|kiem) ", words):
            task = "SEARCH"
        elif current == "NONE" or re.search(r" (thoi tiet|bong da|gia vang) ", words):
            return self._intent(None, out=True)
        changes, references, name = {}, [], None
        if task == "CREATE_ALBUM":
            match = re.search(
                r"album\s+(?:tên\s+|mới\s+)?(.+?)(?=\s+(?:từ|gồm|với)\s|$)", text, re.IGNORECASE
            )
            name = match.group(1) if match else None
            if re.search(r" (nay|do|vua tim|da chon) ", words):
                references.append({"kind": "FOCUS_PHOTOS", "position": None, "name": None})
        elif current == "CREATE_ALBUM" and task is None:
            name = re.sub(r"^\s*(?:đặt\s+)?(?:tên|là)\s+(?:là\s+)?", "", text, flags=re.IGNORECASE)
        match = re.search(r"có chữ\s+(.+)$", text, re.IGNORECASE)
        rest = text[: match.start()] if match else text
        if match:
            changes["ocrKeyword"] = match.group(1).strip(" \"'“”")
        if task == "SEARCH" or (task is None and current == "SEARCH"):
            for label, key in self.provinces:
                if f" {key} " in words and not (match and key in plain(match.group(1))):
                    changes["provinceCode"] = label
                    rest = re.sub(rf"\s*(?:ở|tại)?\s*{re.escape(label)}", "", rest, flags=re.IGNORECASE)
            rest = re.sub(
                r"\b(?:tìm|lọc|kiếm|cho tôi|giúp tôi|các|những|bức|tấm|ảnh|hình)\b", " ", rest, flags=re.IGNORECASE
            )
            if rest := " ".join(rest.split()):
                changes["contentText"] = rest
        return self._intent(task, changes, references, name)

    @staticmethod
    def _intent(task, changes=None, references=(), name=None, out=False):
        return ParsedIntent.model_validate(
            {
                "task": task,
                "criteriaChanges": [{"field": k, "value": v} for k, v in (changes or {}).items()],
                "references": list(references),
                "missingInfo": [],
                "outOfScope": out,
                "albumName": name,
            }
        )


class SizeOcr:
    """Thay PaddleOCR trong test: chữ trả về tra theo kích thước ảnh."""

    name = "fixture-ocr"

    def __init__(self):
        self.lines = {}

    def recognize(self, image):
        from image_worker.ocr import build_result

        return build_result(self.lines.get(image.size, []))


def picture(color, size=(80, 60)):
    buffer = io.BytesIO()
    Image.new("RGB", size, COLORS[color][0]).save(buffer, "PNG")
    return buffer.getvalue()
