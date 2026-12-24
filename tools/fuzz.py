"""Fuzz test (Level 11 Guardian): sends hundreds of wrong, strange and broken requests to every route of your app and counts the
answers that are server errors (500). A safe app answers every bad request with a 4xx and a clear message, never a crash.
Practice database only. Usage: python tools/fuzz.py [how many] (default 300)."""
import io
import json
import os
import random
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
KEY = "cbk_fuzz_practice_key_0001"
BAD_BODIES = [b"", b"null", b"[1,2,3]", b'"text"', b"{", b"\xff\xfe\x00", b'{"a":' + b"9" * 400 + b"}", json.dumps({"x": "A" * 5000}).encode(),
              json.dumps({"x": {"y": [1, {"z": None}]}}).encode(), "{\"name\": \"\u0928\u092e\u0938\u094d\u0924\u0947 \U0001F600\"}".encode()]
BAD_LENGTHS = ["abc", "-5", "1e3", " "]
BAD_QUERY = ["limit=abc", "limit=-1", "limit=99999999999999999999", "label=%27+OR+%271%27%3D%271", "id=0", "id=-3", "id=abc",
             "from=zz&to=yy", "q=%3Cscript%3E", "label=" + "x" * 3000, "limit=", "a=1&a=2"]


def routes(app):
    from app.f_docs import V1
    out = [(m, p, k) for m, p, k, _ in V1]
    out += [(m, p, bool(mod.NEED_KEY)) for (m, p), mod in sorted(app.routes.items())]
    return out


def fuzz(n=300, seed=1):
    """Returns (requests sent, [(method, path, what was sent)] that got a 500)."""
    from app.v2 import make_app2
    from tools.seed import seed as make
    tmp = tempfile.mkdtemp(); db = os.path.join(tmp, "fuzz.db")
    try:
        make(db, 60)
        app = make_app2(db_path=db, keys=[KEY], per_minute=1_000_000)
        rnd = random.Random(seed); rs = routes(app); crashes = []
        for i in range(n):
            m, p, need = rs[i % len(rs)]
            body = rnd.choice(BAD_BODIES); qs = rnd.choice(BAD_QUERY); cl = str(len(body))
            if rnd.random() < 0.15:
                cl = rnd.choice(BAD_LENGTHS)
            env = {"REQUEST_METHOD": m, "PATH_INFO": p, "QUERY_STRING": qs, "CONTENT_LENGTH": cl, "wsgi.input": io.BytesIO(body), "REMOTE_ADDR": "10.0.0.1"}
            if need or rnd.random() < 0.5:
                env["HTTP_X_API_KEY"] = KEY if rnd.random() < 0.8 else "cbk_wrong"
            if m == "POST" and p == "/":
                env["CONTENT_TYPE"] = "application/x-www-form-urlencoded"
            got = {}
            b"".join(app(env, lambda s, h: got.update(s=s)))
            if got["s"].startswith("500"):
                crashes.append((m, p, f"Content-Length {cl!r}" if not cl.isdigit() else f"body {body[:30]!r} query {qs[:30]}"))
        return n, crashes
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sent, bad = fuzz(int(sys.argv[1]) if len(sys.argv) > 1 else 300)
    for m, p, what in bad[:10]:
        print(f"500 from {m} {p}: {what}")
    print(f"fuzz: {sent} bad requests, {len(bad)} server errors")
    sys.exit(1 if bad else 0)
