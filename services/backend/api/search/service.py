import math
import os
import logging
import psycopg
from collections import deque
from contextlib import contextmanager
from threading import Lock
from time import monotonic
from uuid import uuid4
from . import store
from .types import Failure
from .query_cache import QueryVectorCache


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
    def __init__(self, connect, requests, translate, model, budget, *, query_cache=None):
        self.connect, self.requests, self.translate = connect, requests, translate
        self.model, self.budget = model, budget
        self.query_cache = query_cache if query_cache is not None else QueryVectorCache()

    def direct(self, owner, body):
        def execute(db):
            with self.budget.turn(owner):
                ids, status, missing = self._rank(db, owner, body.criteria, body.allowPartial)
                search_id = uuid4()
                return save(db, dict(searchId=str(search_id), status=status, missing=missing,
                                     ranked=[str(i) for i in ids]))

        def save(db, ranked):
            try:
                with db.transaction():
                    store.save(db, owner, ranked["searchId"], body.criteria, ranked["status"],
                               ranked["missing"], ranked["ranked"])
            except psycopg.Error as exc:
                if db.closed or isinstance(exc, (psycopg.ProgrammingError, psycopg.IntegrityError)):
                    raise
                logging.getLogger(__name__).warning("Search history write deferred (%s)", type(exc).__name__)
                return ranked
            return store.page(db, owner, ranked["searchId"])

        snapshot = self.requests.run(
            owner, body.requestId, {"source": "DIRECT", **body.model_dump(mode="json")}, execute, save
        )
        with self.connect() as db:
            return self.visible_page(db, owner, snapshot)

    @staticmethod
    def visible_page(db, owner, snapshot, offset=0):
        if "ranked" in snapshot:
            rows = [(photo, pos, True) for pos, photo in enumerate(snapshot["ranked"], 1)]
            snapshot = store.partition(snapshot["searchId"], snapshot["status"], snapshot["missing"], rows, offset)
            snapshot["historySaved"] = False
        return store.current_availability(db, owner, snapshot)

    def read_page(self, owner, search_id, offset):
        with self.connect() as db:
            try:
                return store.page(db, owner, search_id, offset)
            except Failure as exc:
                if exc.status != 404:
                    raise
                pending = self.requests.pending_page(db, owner, search_id)
                if pending is None:
                    raise
                return self.visible_page(db, owner, pending, offset)

    def for_agent(self, db, owner, criteria, allow_partial=False):
        # The outer chat turn owns the budget, transaction, requestId and conversation snapshot.
        ids, status, missing = self._rank(db, owner, criteria, allow_partial)
        return dict(photoIds=[str(p) for p in ids], status=status, missing=missing)

    def _rank(self, db, owner, criteria, allow_partial):
        embedding, missing = None, []
        if criteria.contentText:
            try:
                def encode():
                    translation = self.translate(criteria.contentText)
                    if not isinstance(translation, str) or not translation.strip():
                        raise Failure("TRANSLATION_UNAVAILABLE", "Chưa dịch được mô tả.", 503, True)
                    return self.model.text(translation)
                embedding = self.query_cache.get_or_compute(owner, (self.model.model, id(self.translate)), self.model.revision,
                                                           criteria.contentText, encode)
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
