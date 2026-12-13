"""Bounded per-account cache of query vectors. Photo results are never cached."""
from collections import OrderedDict
from hashlib import sha256
from threading import Lock
from time import monotonic


class QueryVectorCache:
    def __init__(self, *, capacity=128, ttl_seconds=300, clock=monotonic):
        if capacity < 1 or ttl_seconds <= 0:
            raise ValueError("Invalid query cache limits")
        self.capacity, self.ttl, self.clock = capacity, ttl_seconds, clock
        self.entries, self.lock = OrderedDict(), Lock()

    def get_or_compute(self, owner, model, revision, text, compute):
        key = (owner, model, revision, sha256(text.encode("utf-8")).digest())
        with self.lock:
            item = self.entries.get(key)
            if item and item[0] > self.clock():
                self.entries.move_to_end(key)
                return list(item[1])
            self.entries.pop(key, None)
        # Network work happens outside the lock, so another account can continue.
        result = tuple(compute())
        with self.lock:
            now = self.clock()
            for stale in [key for key, value in self.entries.items() if value[0] <= now]:
                del self.entries[stale]
            self.entries[key] = (now + self.ttl, result)
            self.entries.move_to_end(key)
            while len(self.entries) > self.capacity:
                self.entries.popitem(last=False)
        return list(result)
