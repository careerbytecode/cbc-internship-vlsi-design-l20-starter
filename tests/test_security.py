"""Level 11 Guardian: 6 tests for the security work (bad length, injection, escaping, headers, lockout, privacy). CareerByteCode Team."""
import io
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tools import sec_check as S   # noqa: E402
from tools.sqli import payloads, scan   # noqa: E402


class TestSecurity(unittest.TestCase):
    def test_bad_length_is_400_not_500(self):
        with S.Practice(10) as (app, safe):
            for cl in ("abc", "-5", "1e3"):
                env = {"REQUEST_METHOD": "POST", "PATH_INFO": "/api/predict", "CONTENT_LENGTH": cl, "wsgi.input": io.BytesIO(b"{}"), "HTTP_X_API_KEY": S.KEY}
                got = {}
                b"".join(app(env, lambda s, h: got.update(s=s)))
                self.assertTrue(got["s"].startswith("400"), (cl, got["s"]))

    def test_no_sql_built_from_text_and_payloads_find_nothing(self):
        bad, n = scan()
        self.assertEqual(bad, []); self.assertGreater(n, 0)
        self.assertEqual(payloads()[0], 0)

    def test_page_escapes_every_payload(self):
        n, live, esc = S.xss()
        self.assertEqual(live, 0); self.assertGreater(esc, 0)

    def test_security_headers(self):
        hd, nostore = S.headers()
        self.assertTrue(all(hd.values()), hd); self.assertTrue(nostore)

    def test_wrong_key_lockout(self):
        locked, later, other = S.lockout()
        self.assertEqual(locked, 429); self.assertNotEqual(later, 429); self.assertNotEqual(other, 429)

    def test_strangers_see_no_inputs(self):
        pv = S.privacy()
        self.assertTrue(pv)
        for route, (stranger, owner) in pv.items():
            self.assertFalse(stranger, route); self.assertTrue(owner, route)


if __name__ == "__main__":
    unittest.main()
