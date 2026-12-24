"""Level 15 Innovator: 6 tests for your own idea (Try other values). Run: python -m unittest tests.test_idea"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.client import call   # after the sys.path line, so Python finds app/
from app.core import FIELDS, sample
from app.v2 import make_app2
from tools.idea import scored, values_for


class IdeaTest(unittest.TestCase):
    def setUp(self):
        self.app = make_app2(db_path=":memory:", keys=["k1"], per_minute=1000); self.x = sample(1, 0); self.f = list(FIELDS)[0]

    def post(self, body, key=True):
        return call(self.app, "POST", "/api/whatif", json.dumps(body), {"X-API-Key": "k1"} if key else {})

    def test_tries_other_values(self):
        st, _h, b = self.post({"input": self.x, "field": self.f}); r = json.loads(b)
        self.assertEqual(st, 200); self.assertTrue(r["tries"]); self.assertNotIn(self.x[self.f], [t["value"] for t in r["tries"]])

    def test_changed_first(self):
        tries = json.loads(self.post({"input": self.x, "field": self.f})[2])["tries"]
        flags = [t["changed"] for t in tries]; self.assertEqual(flags, sorted(flags, reverse=True))

    def test_rank_every_field(self):
        r = json.loads(self.post({"input": self.x})[2])["rank"]; self.assertEqual(sorted(x["field"] for x in r), sorted(FIELDS))

    def test_bad_requests_are_400(self):
        for body in ({"input": self.x, "field": "nope"}, {"input": {}, "field": self.f}, {"input": self.x, "limit": 11}):
            self.assertEqual(self.post(body)[0], 400, body)

    def test_needs_the_key(self):
        self.assertEqual(self.post({"input": self.x, "field": self.f}, key=False)[0], 401)

    def test_rice_and_values(self):
        self.assertTrue(scored()[0][1].startswith("Try other values")); self.assertLessEqual(len(values_for(self.f, 1, 5)), 5)


if __name__ == "__main__":
    unittest.main()
