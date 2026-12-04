import time
from collections import OrderedDict


class TTLCache:
    """Least-recently-used cache with a time-to-live per entry.

    get() returns None for missing or expired keys and counts as a use.
    put() on an existing key replaces the value and restarts its TTL.
    When full, put() evicts the least recently used live entry.
    """

    def __init__(self, capacity, ttl, clock=time.monotonic):
        if capacity < 1 or ttl <= 0:
            raise ValueError("capacity must be at least 1 and ttl above 0")
        self.capacity, self.ttl, self.clock = capacity, ttl, clock
        self.data = OrderedDict()

    def _expire(self):
        now = self.clock()
        for key in [k for k, (_, stamp) in self.data.items() if now - stamp >= self.ttl]:
            del self.data[key]

    def get(self, key):
        self._expire()
        if key not in self.data:
            return None
        self.data.move_to_end(key)
        return self.data[key][0]

    def put(self, key, value):
        self._expire()
        if key in self.data:
            del self.data[key]
        elif len(self.data) >= self.capacity:
            self.data.popitem(last=False)
        self.data[key] = (value, self.clock())

    def __len__(self):
        self._expire()
        return len(self.data)
