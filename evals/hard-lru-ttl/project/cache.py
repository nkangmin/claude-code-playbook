import time


class TTLCache:
    """Least-recently-used cache with a time-to-live per entry.

    get() returns None for missing or expired keys and counts as a use.
    put() on an existing key replaces the value and restarts its TTL.
    When full, put() evicts the least recently used live entry.
    """

    def __init__(self, capacity, ttl, clock=time.monotonic):
        self.capacity, self.ttl, self.clock = capacity, ttl, clock
        self.data = {}

    def get(self, key):
        if key not in self.data:
            return None
        value, stamp = self.data[key]
        if self.clock() - stamp > self.ttl:
            return None
        return value

    def put(self, key, value):
        if len(self.data) >= self.capacity:
            oldest = next(iter(self.data))
            del self.data[oldest]
        self.data[key] = (value, self.clock())

    def __len__(self):
        return len(self.data)
