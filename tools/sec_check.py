"""Security checks (Level 11 Guardian), one function per check, practice database only. GitHub runs all of them on every push
(.github/workflows/security.yml). Usage: python tools/sec_check.py  (exit 1 when one fails)."""
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
KEY = "cbk_guardian_practice_key_01"
XSS = ['<script>alert(1)</script>', '"><img src=x onerror=alert(1)>', "javascript:alert(1)//<svg onload=alert(1)>"]
MUST = ["Content-Security-Policy", "X-Frame-Options", "Referrer-Policy", "X-Content-Type-Options", "Permissions-Policy"]


class Practice:
    """A practice app on a seeded throwaway database: with Practice() as (app, safe): app = make_app2, safe = secure_app(app)."""
    def __init__(self, n=40, clock=None):
        self.n = n; self.clock = clock

    def __enter__(self):
        from app.v2 import make_app2
        try:
            from app.secure import secure_app   # Day 6 adds it; before that the checks see the plain app
        except ImportError:
            secure_app = lambda a, **kw: a
        from tools.seed import seed
        self.tmp = tempfile.mkdtemp(); db = os.path.join(self.tmp, "sec.db"); seed(db, self.n)
        app = make_app2(db_path=db, keys=[KEY], per_minute=100000)
        return app, secure_app(app, keys=[KEY], clock=self.clock)

    def __exit__(self, *a):
        shutil.rmtree(self.tmp, ignore_errors=True)


def call(app, method, path, body=None, headers=None, form=False, addr="10.0.0.9"):
    import io
    from urllib.parse import urlencode
    data = b"" if body is None else (urlencode(body).encode() if form else json.dumps(body).encode())
    env = {"REQUEST_METHOD": method, "PATH_INFO": path, "CONTENT_LENGTH": str(len(data)), "wsgi.input": io.BytesIO(data), "REMOTE_ADDR": addr}
    if "?" in path:
        env["PATH_INFO"], env["QUERY_STRING"] = path.split("?", 1)
    for k, v in (headers or {}).items():
        env["HTTP_" + k.upper().replace("-", "_")] = v
    got = {}
    text = b"".join(app(env, lambda s, h: got.update(s=int(s.split()[0]), h=dict(h)))).decode("utf-8", "replace")
    return got["s"], got["h"], text


def xss():
    """[payloads, how many came back as live HTML (must be 0), how many came back escaped]."""
    from app.core import FIELDS
    live = esc = 0
    with Practice() as (app, safe):
        for p in XSS:
            form = {n: p for n in FIELDS}; form[p] = p
            _, _, page = call(safe, "POST", "/", form, form=True)
            _, _, page2 = call(safe, "GET", "/")
            live += p in page or p in page2
            esc += "&lt;" in page or "&quot;" in page
    return len(XSS), live, esc


def headers():
    """{header: present} on the page, an API answer and a 404."""
    with Practice() as (app, safe):
        seen = [call(safe, "GET", p)[1] for p in ("/", "/api/stats", "/no-such-page")]
    return {h: all(h in s for s in seen) for h in MUST}, seen[1].get("Cache-Control") == "no-store"


def lockout():
    """(status after 10 wrong keys from one address, status of the same address 61 s later, status of another address meanwhile)."""
    now = [1000.0]
    with Practice(clock=lambda: now[0]) as (app, safe):
        for _ in range(10):
            call(safe, "POST", "/api/predict", {}, {"X-API-Key": "cbk_wrong"}, addr="10.0.0.66")
        locked = call(safe, "POST", "/api/predict", {}, {"X-API-Key": KEY}, addr="10.0.0.66")[0]
        other = call(safe, "POST", "/api/predict", {}, {"X-API-Key": KEY}, addr="10.0.0.7")[0]
        now[0] += 61
        later = call(safe, "POST", "/api/predict", {}, {"X-API-Key": KEY}, addr="10.0.0.66")[0]
    return locked, later, other


def privacy():
    """{public route: (inputs shown to a stranger, inputs shown with the key)} for the GET routes that list answers."""
    out = {}
    with Practice() as (app, safe):
        aid = json.loads(call(safe, "GET", "/api/recent")[2])["recent"][0]["id"]
        for p in ("/api/recent", "/api/search?limit=5", "/api/range?limit=5", f"/api/answer?id={aid}"):
            st, _, t = call(safe, "GET", p)
            st2, _, t2 = call(safe, "GET", p, headers={"X-API-Key": KEY})
            if st == 200:
                out[p.split("?")[0]] = ('"input"' in t, '"input"' in t2)
    return out


def logs():
    """(log lines read, lines that carry a key, answers that show a stack trace)."""
    with Practice() as (app, safe):
        before = len(app.metrics.lines); bodies = []
        for i in range(25):
            bodies.append(call(safe, "POST", "/api/predict", {"bad": i}, {"X-API-Key": KEY})[2])
            bodies.append(call(safe, "GET", "/api/search?limit=abc", headers={"X-API-Key": "cbk_wrong_" + str(i)})[2])
        lines = app.metrics.lines[before:]
    return len(lines), sum(KEY in l or "cbk_wrong" in l for l in lines), sum("Traceback" in b or 'File "' in b for b in bodies)


def run_all(fuzz_n=120):
    from tools.fuzz import fuzz
    from tools.secret_scan import scan as secrets
    from tools.sqli import payloads, scan
    n, bad = fuzz(fuzz_n)
    sq, nq = scan(); rows, _ = payloads()
    xn, live, _ = xss()
    hd, nostore = headers()
    locked, later, other = lockout()
    pv = privacy()
    ln, leak, tb = logs()
    return [("fuzz: 0 server errors", not bad, f"{len(bad)} of {n}"), ("SQL: 0 queries built from changing text", not sq and not rows, f"{len(sq)} of {nq}"),
            ("page: every payload escaped", live == 0, f"{live} of {xn} ran"), ("security headers", all(hd.values()) and nostore, f"{sum(hd.values())} of {len(hd)}"),
            ("wrong-key lockout", locked == 429 and later != 429 and other != 429, f"{locked}/{later}/{other}"),
            ("strangers see no inputs", pv and not any(a for a, _ in pv.values()) and all(b for _, b in pv.values()), f"{len(pv)} routes"),
            ("no keys or stack traces in logs", leak == 0 and tb == 0, f"{leak} keys, {tb} traces"), ("secret scan", not secrets(), "")]


if __name__ == "__main__":
    res = run_all(); ok = sum(1 for _, g, _ in res if g)
    for name, good, why in res:
        print(("OK   " if good else "FAIL ") + name + (f" ({why})" if why else ""))
    print(f"sec_check: {ok} of {len(res)} security checks OK")
    sys.exit(0 if ok == len(res) else 1)
