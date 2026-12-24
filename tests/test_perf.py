"""Level 10 Optimizer: 4 tests for the speed work (index, stats, cache, gzip). CareerByteCode Team."""
import gzip
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from app.cache import LRU               # noqa: E402
from app.client import call             # noqa: E402
from app.compress import gzip_app       # noqa: E402
from app.store import Store             # noqa: E402
from app.v2 import make_app2            # noqa: E402
from tools.seed import seed             # noqa: E402


class TestPerf(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(); cls.db = os.path.join(cls.tmp, "p.db"); seed(cls.db, 300)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_search_by_label_uses_the_index(self):
        db = Store(self.db).db
        plan = " ".join(r[-1] for r in db.execute("EXPLAIN QUERY PLAN SELECT id FROM answers WHERE label = ? ORDER BY id DESC LIMIT 5", ("x",)))
        db.close()
        self.assertIn("idx_answers_label", plan)

    def test_stats_match_a_count_in_python(self):
        app = make_app2(self.db, keys=[]); st, _, body = call(app, "GET", "/api/stats"); res = json.loads(body)
        rows = [json.loads(o) for (o,) in app.store.db.execute("SELECT output FROM answers")]
        nums = [r.get("score") for r in rows if isinstance(r.get("score"), (int, float)) and not isinstance(r.get("score"), bool)]
        self.assertEqual(res["total"], len(rows))
        self.assertEqual(res["avg_score"], round(sum(nums) / len(nums), 1) if nums else None)

    def test_cache_gives_copies(self):
        c = LRU(2); a = c.get("k", lambda: {"v": 1}); a["v"] = 9
        self.assertEqual(c.get("k", lambda: {"v": 2}), {"v": 1}); self.assertEqual((c.hits, c.misses), (1, 1))
        c.get("a", dict); c.get("b", dict); self.assertNotIn("k", c.data)

    def test_gzip_only_when_asked_and_big(self):
        app = gzip_app(make_app2(self.db, keys=[]))
        env = lambda enc: {"REQUEST_METHOD": "GET", "PATH_INFO": "/api/search", "QUERY_STRING": "limit=100", "CONTENT_LENGTH": "0", "wsgi.input": io.BytesIO(b""), **({"HTTP_ACCEPT_ENCODING": "gzip"} if enc else {})}
        h = {}
        z = b"".join(app(env(True), lambda s, hh: h.update(dict(hh))))
        p = b"".join(app(env(False), lambda s, hh: None))
        self.assertEqual(h.get("Content-Encoding"), "gzip"); self.assertEqual(gzip.decompress(z), p); self.assertLess(len(z), len(p))


if __name__ == "__main__":
    unittest.main()
