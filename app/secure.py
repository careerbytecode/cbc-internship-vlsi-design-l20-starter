"""Security wrapper (Level 11 Guardian). Wraps any WSGI app: secure_app(make_app2(...)).
1. Security headers on every answer (no framing, no outside scripts, no referrer, API answers never cached).
2. Wrong-key lockout: 10 wrong API keys from one address in a minute = that address waits (429). Others are not affected.
3. Privacy: without a valid key, public API answers never show what people typed (the "input" part is left out)."""
import json
import os
import time

from app.auth import key_hash, key_ok

HEADERS = [("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; form-action 'self'"),
           ("X-Frame-Options", "DENY"), ("Referrer-Policy", "no-referrer"), ("Permissions-Policy", "camera=(), microphone=(), geolocation=()")]
MAX_FAILS = 10


def _strip(x):
    if isinstance(x, dict):
        return {k: _strip(v) for k, v in x.items() if k != "input"}
    if isinstance(x, list):
        return [_strip(v) for v in x]
    return x


def secure_app(app, keys=None, clock=None, max_fails=MAX_FAILS):
    raw = keys if keys is not None else [k for k in os.environ.get("APP_KEY", "").split(",") if k]
    hashes = [key_hash(k) for k in raw]; clock = clock or time.time; fails = {}

    def wrapped(env, start):
        who = env.get("REMOTE_ADDR", "?"); now = clock()
        recent = [t for t in fails.get(who, []) if now - t < 60]; fails[who] = recent
        key = env.get("HTTP_X_API_KEY", "")
        path = env.get("PATH_INFO", "/").split("?", 1)[0]
        if key and len(recent) >= max_fails:
            data = json.dumps({"error": "too many wrong keys from your address, wait a minute"}).encode()
            start("429 Too Many Requests", [("Content-Type", "application/json; charset=utf-8"), ("Content-Length", str(len(data)))] + HEADERS)
            return [data]
        got = {}

        def keep(status, headers):
            got["status"] = status; got["headers"] = headers
        body = b"".join(app(env, keep))
        code = int(got["status"].split()[0])
        if key and code == 401:
            recent.append(now)
        headers = [(k, v) for k, v in got["headers"] if k.lower() != "content-length"]
        ctype = dict((k.lower(), v) for k, v in headers).get("content-type", "")
        if env.get("REQUEST_METHOD", "GET") == "GET" and path.startswith("/api/") and ctype.startswith("application/json") and not key_ok(key, hashes):
            try:
                body = json.dumps(_strip(json.loads(body))).encode()
            except ValueError:
                pass
        extra = list(HEADERS) + ([("Cache-Control", "no-store")] if path.startswith("/api/") else [])
        names = {k.lower() for k, _ in headers}
        headers += [(k, v) for k, v in extra if k.lower() not in names]
        start(got["status"], headers + [("Content-Length", str(len(body)))])
        return [body]
    for a in ("metrics", "store", "routes"):
        if hasattr(app, a):
            setattr(wrapped, a, getattr(app, a))
    wrapped.fails = fails
    return wrapped
