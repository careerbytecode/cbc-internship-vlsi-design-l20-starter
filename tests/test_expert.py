"""Level 16 Expert: 6 edge tests, one for each bug in tools/expert.py (B1 to B6). Run: python -m unittest tests.test_expert"""
import os
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.auth import RateLimit   # after the sys.path line, so Python finds app/
from app.check import validate
from app.core import FIELDS, sample
from app.store import Store


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class ExpertTest(unittest.TestCase):
    def test_min_is_allowed(self):          # B1
        for name, f in FIELDS.items():
            if f["type"] in ("int", "float"):
                x = dict(sample(1, 0)); x[name] = f["min"]
                self.assertEqual(validate(x, FIELDS)[1], [], name)

    def test_max_len_is_allowed(self):      # B2
        for name, f in FIELDS.items():
            if f["type"] == "str":
                x = dict(sample(1, 0)); x[name] = "a" * f.get("max_len", 200)
                self.assertEqual(validate(x, FIELDS)[1], [], name)

    def test_limit_is_exact(self):          # B3
        r = RateLimit(3, Clock())
        self.assertEqual([r.allow("k") for _ in range(4)], [True, True, True, False])

    def test_limit_window_is_a_minute(self):  # B4
        c = Clock(); r = RateLimit(2, c)
        r.allow("k"); r.allow("k"); c.t += 30
        self.assertFalse(r.allow("k"))

    def test_recent_is_newest_first(self):  # B5
        st = Store(os.path.join(tempfile.mkdtemp(), "t.db"))
        ids = [st.save(sample(1, k), {"label": str(k)}) for k in range(3)]
        self.assertEqual(st.recent(1)[0]["id"], ids[-1])

    def test_empty_is_missing(self):        # B6
        name = next(iter(FIELDS)); x = dict(sample(1, 0)); x[name] = ""
        self.assertIn(f"{name}: missing", validate(x, FIELDS)[1])


if __name__ == "__main__":
    unittest.main()
