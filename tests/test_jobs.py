"""Level 13 Architect: 6 tests for the job queue and the API contract. Run: python -m unittest tests.test_jobs"""
import os
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.jobs import Queue   # after the sys.path line, so Python finds app/


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class JobsTest(unittest.TestCase):
    def setUp(self):
        self.clock = Clock(); self.q = Queue(sqlite3.connect(":memory:"), self.clock)

    def test_done(self):
        jid = self.q.add("ok", {}); self.assertEqual(self.q.run_once({"ok": lambda p: None}), (jid, "done"))

    def test_nothing_due(self):
        self.assertIsNone(self.q.run_once({}))

    def test_retry_then_dead(self):
        jid = self.q.add("bad", {})
        def bad(p):
            raise ValueError("no")
        for wait in (0, 2, 4):
            self.clock.t += wait
            self.q.run_once({"bad": bad})
        self.assertEqual(self.q.get(jid)["state"], "dead"); self.assertEqual(self.q.get(jid)["tries"], 3)

    def test_waits_before_retry(self):
        self.q.add("bad", {}); self.q.run_once({"bad": lambda p: 1 / 0})
        self.assertIsNone(self.q.run_once({"bad": lambda p: None}))   # not due yet: it waits 2 seconds

    def test_same_key_one_job(self):
        self.assertEqual(self.q.add("x", {}, key="k1"), self.q.add("x", {}, key="k1"))

    def test_contract_no_drift(self):
        from tools.contract import check
        c = check(); self.assertEqual((c["missing"], c["extra"]), ([], []))


if __name__ == "__main__":
    unittest.main()
