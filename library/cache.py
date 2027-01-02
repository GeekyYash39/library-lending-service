
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int = 5):
        if capacity <= 0:
            raise ValueError("Cache capacity must be greater than zero")

        self.capacity = capacity
        self.cache = OrderedDict()

        self.hits = 0
        self.misses = 0

    def get(self, key):
        if key not in self.cache:
            self.misses += 1
            return None

        self.hits += 1

        # Move recently accessed item to the end.
        self.cache.move_to_end(key)

        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)

        self.cache[key] = value

        # Remove least recently used item.
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)

    def invalidate(self):
        self.cache.clear()

    def stats(self):
        return {
            "hits": self.hits,
            "misses": self.misses,
            "size": len(self.cache),
            "capacity": self.capacity,
        }
