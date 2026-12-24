"""Your security fixes as small, repeatable edits (Level 11 Guardian). Each one checks first, so running it twice changes nothing,
and a fresh copy of your repo gets every fix again. Usage: python tools/harden.py (applies both)."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _edit(rel, test, old, new):
    p = os.path.join(ROOT, rel); s = open(p, encoding="utf-8").read()
    if test in s:
        return False
    assert old in s, f"{rel}: the line to change was not found"
    open(p, "w", encoding="utf-8").write(s.replace(old, new, 1))
    pyc = importlib.util.cache_from_source(p)
    if os.path.exists(pyc):
        os.remove(pyc)   # a same-size edit in the same second: Python could keep the old code from its cache
    return True


def length():
    """Day 3: a bad Content-Length (abc, -5) is the sender's mistake: 400, never a crash (500)."""
    a = _edit("app/web.py", "bad Content-Length", '        size = int(env.get("CONTENT_LENGTH") or 0)\n',
              '        cl = str(env.get("CONTENT_LENGTH") or "0").strip()\n'
              '        if not cl.isdigit():                       # v2.5: abc or -5 is the sender\'s mistake, not a crash\n'
              '            return send(start, 400, {"error": "bad Content-Length"})\n'
              '        size = int(cl)\n')
    b = _edit("app/v2.py", "bad Content-Length", '            size = int(env.get("CONTENT_LENGTH") or 0)\n            if size > MAX_BODY:\n',
              '            cl = str(env.get("CONTENT_LENGTH") or "0").strip()\n'
              '            size = int(cl) if cl.isdigit() else -1   # v2.5: abc or -5 is the sender\'s mistake, not a crash\n'
              '            if size < 0:\n                out, status = send(start, 400, {"error": "bad Content-Length"})\n'
              '            elif size > MAX_BODY:\n')
    return a or b


def secure():
    """Day 6: the real server wraps the app in app/secure.py (headers, wrong-key lockout, no inputs for strangers)."""
    a = _edit("app/serve2.py", "from app.secure import secure_app", "from app.v2 import make_app2\n", "from app.secure import secure_app\nfrom app.v2 import make_app2\n")
    b = _edit("app/serve2.py", "secure_app(make_app2", "gzip_app(make_app2(**kw))", "gzip_app(secure_app(make_app2(**kw)))")
    return a or b


STEPS = {"length": length, "secure": secure}


def apply(*names):
    """Applies the named fixes (all if none; secure only once app/secure.py is in). Returns the names that changed a file now."""
    names = names or tuple(n for n in STEPS if n != "secure" or os.path.exists(os.path.join(ROOT, "app/secure.py")))
    return [n for n in names if STEPS[n]()]


if __name__ == "__main__":
    done = apply()
    print("changed now:", ", ".join(done) or "nothing (all fixes were already in)")
    ready = sum(1 for n in STEPS if n != "secure" or os.path.exists(os.path.join(ROOT, "app/secure.py")))
    print(f"harden: {ready} of {len(STEPS)} security fixes in")
