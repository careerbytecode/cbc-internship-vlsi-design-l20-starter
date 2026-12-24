"""Answer cache (Level 10 Optimizer): the same input always gets the same answer, so the app keeps the last 256 answers in
memory and skips the model for a repeat. Every caller gets its own copy, so nobody can change the cached answer."""
import copy
import json
from collections import OrderedDict

from app.core import predict as _predict


class LRU:
    def __init__(self, size=256):
        self.size = size; self.data = OrderedDict(); self.hits = 0; self.misses = 0

    def get(self, key, make):
        if key in self.data:
            self.hits += 1; self.data.move_to_end(key)
        else:
            self.misses += 1; self.data[key] = make()
            if len(self.data) > self.size:
                self.data.popitem(last=False)          # the least recently used answer goes first
        return copy.deepcopy(self.data[key])


CACHE = LRU()


def cached_predict(x):
    return CACHE.get(json.dumps(x, sort_keys=True), lambda: _predict(x))
