"""Dữ liệu và adapter trong bộ nhớ dùng chung cho test trợ lý."""

from collections import deque
from dataclasses import dataclass, field
from uuid import uuid4

from api.albums.domain import AlbumError
from api.assistant.ports import SearchResult
from api.integrations.llm.models import ParsedIntent

OWNER_A, OWNER_B = uuid4(), uuid4()


PHOTO_A, PHOTO_A2, PHOTO_B = uuid4(), uuid4(), uuid4()


def intent(task="SEARCH", changes=None, missing=(), references=(), name=None, out=False):
    return ParsedIntent.model_validate(
        {
            "task": task,
            "criteriaChanges": [{"field": k, "value": v} for k, v in (changes or {}).items()],
            "references": list(references),
            "missingInfo": list(missing),
            "outOfScope": out,
            "albumName": name,
        }
    )


class Parser:
    def __init__(self):
        self.values = deque()
        self.contexts = []

    def parse(self, context):
        self.contexts.append(context)
        value = self.values.popleft()
        if isinstance(value, Exception):
            raise value
        return value


class Photos:
    def __init__(self):
        self.owners = {PHOTO_A: OWNER_A, PHOTO_A2: OWNER_A, PHOTO_B: OWNER_B}

    def available_ids(self, owner_id, ids, transaction):
        return {p for p in ids if self.owners.get(p) == owner_id}

    def require_available(self, owner_id, ids, transaction):
        if len(self.available_ids(owner_id, ids, transaction)) != len(set(ids)):
            raise AlbumError("PHOTO_UNAVAILABLE", "Ảnh không khả dụng.", 404)


@dataclass
class Limiter:
    acquisitions: list = field(default_factory=list)
    releases: list = field(default_factory=list)

    def ensure_idle(self, owner):
        pass

    def acquire(self, owner):
        permit = (owner, uuid4())
        self.acquisitions.append(permit)
        return permit

    def release(self, permit):
        self.releases.append(permit)


class Validator:
    def validate(self, criteria):
        if criteria.get("provinceCode") not in {None, "01", "79"}:
            raise ValueError("Unknown province")


class Counter:
    def count(self, text):
        # Deterministic test tokenizer. Production must inject the LLM tokenizer.
        return len(text)


class Search:
    def __init__(self):
        self.calls = []
        self.result = SearchResult("COMPLETE", (PHOTO_A, PHOTO_A2))

    def search(self, owner, criteria, *, origin, permit):
        self.calls.append((owner, criteria, origin, permit))
        if isinstance(self.result, Exception):
            raise self.result
        return self.result
