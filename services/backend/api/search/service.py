import math
import os
from collections import deque
from contextlib import contextmanager
from threading import Lock
from time import monotonic
from uuid import uuid4
from . import store
from .types import Failure


class AccountBudget:
    """One shared instance for direct searches and outer chat turns in the single API worker."""

    def __init__(self, clock=monotonic):
        self.clock, self.lock = clock, Lock()
        self.starts, self.running = {}, set()

    def busy(self, owner):
        with self.lock:
            return owner in self.running

    @contextmanager
    def turn(self, owner):
        with self.lock:
            now = self.clock()
            for key in list(self.starts):
                entries = self.starts[key]
                while entries and entries[0] <= now - 60:
                    entries.popleft()
                if not entries:
                    del self.starts[key]
            recent = self.starts.setdefault(owner, deque())
            if owner in self.running or len(recent) >= int(os.getenv("REQUEST_RATE_LIMIT_PER_MINUTE", 10)):
                delay = 1 if owner in self.running else max(1, math.ceil(recent[0] + 60 - now))
                raise Failure("RATE_LIMITED", "Vui lòng đợi trước khi gửi yêu cầu mới.", 429, True, delay)
            recent.append(now)
            self.running.add(owner)
        try:
            yield
        finally:
            with self.lock:
                self.running.remove(owner)


class SearchService:
    def __init__(self, connect, requests, translate, model, budget):
        self.connect, self.requests, self.translate = connect, requests, translate
        self.model, self.budget = model, budget

    def direct(self, owner, body):
        def execute(db):
            with self.budget.turn(owner):
                ids, status, missing = self._rank(db, owner, body.criteria, body.allowPartial)
                search_id = uuid4()
                store.save(db, owner, search_id, body.criteria, status, missing, ids)
                return store.page(db, owner, search_id)

        snapshot = self.requests.run(
            owner, body.requestId, {"source": "DIRECT", **body.model_dump(mode="json")}, execute
        )
        with self.connect() as db:
            return store.current_availability(db, owner, snapshot)

    def for_agent(self, db, owner, criteria, allow_partial=False):
        # The outer chat turn owns the budget, transaction, requestId and conversation snapshot.
        ids, status, missing = self._rank(db, owner, criteria, allow_partial)
        return dict(photoIds=[str(p) for p in ids], status=status, missing=missing)

    def _rank(self, db, owner, criteria, allow_partial):
        embedding, missing = None, []
        if criteria.contentText:
            try:
                translation = self.translate(criteria.contentText)
                if not isinstance(translation, str) or not translation.strip():
                    raise Failure("TRANSLATION_UNAVAILABLE", "Chưa dịch được mô tả.", 503, True)
                embedding = self.model.text(translation)
            except Failure as exc:
                if exc.status < 500 or not (
                    criteria.ocrKeyword or criteria.provinceCode or criteria.dateFrom or criteria.dateTo
                ):
                    raise
                if not allow_partial:
                    raise Failure(
                        "PARTIAL_CONSENT_REQUIRED", "Tìm bằng các điều kiện còn lại?", 409
                    ) from exc
                missing.append("contentText")
        ids = store.rank(db, owner, criteria, embedding, self.model.model, self.model.revision)
        if store.indexing_in_progress(db, owner):
            missing.append("indexing")
        return ids, ("PARTIAL" if missing else "COMPLETE" if ids else "EMPTY"), missing
