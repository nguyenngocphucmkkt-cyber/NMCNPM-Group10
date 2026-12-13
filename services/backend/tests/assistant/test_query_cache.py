from uuid import uuid4

import pytest

from api.search.query_cache import QueryVectorCache


def test_cache_is_partitioned_by_owner_model_revision_and_expires():
    now = [0]
    calls = []
    cache = QueryVectorCache(capacity=2, ttl_seconds=10, clock=lambda: now[0])
    def compute():
        calls.append(1)
        return [1., 2.]
    owner = uuid4()
    args = owner, "encoder", "r1", "biển"
    result = cache.get_or_compute(*args, compute)
    result[0] = 999  # Caller mutation must not poison cached vectors.
    assert cache.get_or_compute(*args, compute) == [1., 2.]
    assert len(calls) == 1
    cache.get_or_compute(uuid4(), "encoder", "r1", "biển", compute)
    cache.get_or_compute(owner, "encoder", "r2", "biển", compute)
    assert len(calls) == 3 and len(cache.entries) == 2
    now[0] = 11
    cache.get_or_compute(owner, "encoder", "r2", "biển", compute)
    assert len(calls) == 4


def test_failures_are_not_cached():
    cache = QueryVectorCache()
    def fail():
        raise RuntimeError("encoder unavailable")
    with pytest.raises(RuntimeError):
        cache.get_or_compute("owner", "model", "revision", "query", fail)
    assert not cache.entries


def test_refining_filters_reuses_vector_but_ranks_fresh_photos(monkeypatch):
    from types import SimpleNamespace
    from api.search.service import SearchService, AccountBudget
    from api.search.types import Criteria
    calls = {"translate": 0, "encode": 0, "rank": 0}
    def translate(text):
        calls["translate"] += 1
        return "beach"
    def encode(text):
        calls["encode"] += 1
        return [1., 2.]
    def rank(*args):
        calls["rank"] += 1
        return [uuid4()]
    monkeypatch.setattr("api.search.service.store.rank", rank)
    monkeypatch.setattr("api.search.service.store.indexing_in_progress", lambda *args: False)
    service = SearchService(None, None, translate, SimpleNamespace(model="encoder", revision="r1", text=encode), AccountBudget())
    owner = uuid4()
    first = service._rank(None, owner, Criteria(contentText="biển"), False)
    second = service._rank(None, owner, Criteria(contentText="biển", provinceCode="79"), False)
    assert first[0] != second[0]
    assert calls == {"translate": 1, "encode": 1, "rank": 2}
