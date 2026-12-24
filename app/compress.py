"""gzip (Level 10 Optimizer): big answers (over 1 KB) are sent compressed when the browser says it can read gzip.
Small answers stay plain (compressing them costs more than it saves). Wraps any WSGI app: gzip_app(make_app2(...))."""
import gzip

MIN = 1024


def gzip_app(app):
    def wrapped(env, start):
        if "gzip" not in env.get("HTTP_ACCEPT_ENCODING", ""):
            return app(env, start)
        got = {}

        def keep(status, headers):
            got["status"] = status; got["headers"] = headers
        body = b"".join(app(env, keep))
        headers = [(k, v) for k, v in got["headers"] if k.lower() != "content-length"]
        if len(body) >= MIN:
            body = gzip.compress(body, 6, mtime=0); headers += [("Content-Encoding", "gzip"), ("Vary", "Accept-Encoding")]
        start(got["status"], headers + [("Content-Length", str(len(body)))])
        return [body]
    for a in ("metrics", "store", "routes"):
        if hasattr(app, a):
            setattr(wrapped, a, getattr(app, a))
    return wrapped
