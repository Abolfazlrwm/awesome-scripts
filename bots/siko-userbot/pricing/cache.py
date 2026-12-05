"""In-memory TTL cache capped at N entries (oldest write evicted first)."""
from . import clock, config

class TTLCache:
    def __init__(self, max_entries=None):
        self.max = max_entries or config.CACHE_MAX_ENTRIES
        self._d = {}

    def get(self, key, ttl_sec):
        e = self._d.get(key)
        if e is None:
            return None
        if clock.time_ms() - e[1] >= ttl_sec * 1000:
            return None
        return e[0]

    def get_entry(self, key, ttl_sec):
        """-> (value, age_ms) or None."""
        e = self._d.get(key)
        if e is None:
            return None
        age = clock.time_ms() - e[1]
        return None if age >= ttl_sec * 1000 else (e[0], age)

    def set(self, key, val):
        self._d.pop(key, None)
        if len(self._d) >= self.max:
            self._d.pop(next(iter(self._d)))
        self._d[key] = (val, clock.time_ms())

    def delete(self, key):
        self._d.pop(key, None)

    def clear(self):
        self._d.clear()

    def __len__(self):
        return len(self._d)

    def __contains__(self, key):
        return key in self._d

CACHE = TTLCache()
