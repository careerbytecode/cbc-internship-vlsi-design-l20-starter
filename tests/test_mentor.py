"""Level 14 Mentor: 6 tests for the mentoring tools. Run: python -m unittest tests.test_mentor"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools import mentor as M   # after the sys.path line, so Python finds tools/


class MentorTest(unittest.TestCase):
    def setUp(self):
        self.old = M.ROOT; M.ROOT = tempfile.mkdtemp(); M.setup_mentee(1, force=True)

    def tearDown(self):
        shutil.rmtree(M.ROOT, ignore_errors=True); M.ROOT = self.old

    def src(self):
        return open(os.path.join(M.ROOT, "mentee", "shop.py"), encoding="utf-8").read()

    def test_finds_all_six(self):
        self.assertEqual([c for c, _, _ in M.find(self.src())], ["M1", "M2", "M3", "M4", "M5", "M6"])

    def test_fixed_code_is_clean(self):
        M.session(1, 3); self.assertEqual(M.find(self.src()), [])

    def test_level1_hint_has_no_code(self):
        for code, *_ in M.MISTAKES:
            self.assertFalse(any(ch in M.hints(code)[0] for ch in "()[]="), code)

    def test_sessions_raise_the_tests(self):
        seen = []
        for n in (1, 2, 3):
            M.session(1, n); seen.append(M.run_tests()[0])
        self.assertEqual(seen, sorted(seen)); self.assertEqual(seen[-1], 6)

    def test_explains_every_error(self):
        for name, snippet, _w in M.ERRORS:
            r = subprocess.run([sys.executable, "-c", snippet], capture_output=True, text=True, cwd=M.ROOT)
            self.assertEqual(M.explain(r.stderr)[0], name)

    def test_each_set_has_its_own_mentee(self):
        self.assertNotEqual(M.mentee_for(1), M.mentee_for(2))


if __name__ == "__main__":
    unittest.main()
