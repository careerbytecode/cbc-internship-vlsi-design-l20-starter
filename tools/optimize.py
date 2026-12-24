"""Your speed changes as small, repeatable edits (Level 10 Optimizer). Each one checks first, so running it twice changes
nothing, and a fresh copy of your repo gets every change again. Usage: python tools/optimize.py (applies all 4)."""
import importlib.util
import os
import shutil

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


def index():
    """Day 4: an index on label (and id) for search by label."""
    return _edit("app/store.py", "idx_answers_label", "        self.db.commit()\n",
                 '        self.db.execute("CREATE INDEX IF NOT EXISTS idx_answers_label ON answers (label, id)")   # v2.4: search by label uses it\n        self.db.commit()\n')


def stats():
    """Day 5: /api/stats counted by the database (app/f_stats_fast.py becomes app/f_stats.py)."""
    p = os.path.join(ROOT, "app/f_stats.py")
    if "json_extract" in open(p, encoding="utf-8").read():
        return False
    shutil.copyfile(os.path.join(ROOT, "app/f_stats_fast.py"), p)
    pyc = importlib.util.cache_from_source(p)
    if os.path.exists(pyc):
        os.remove(pyc)
    return True


def cache():
    """Day 6: the app answers repeats from app/cache.py."""
    return _edit("app/web.py", "cached_predict", "from app.core import FIELDS, TITLE, predict\n",
                 "from app.core import FIELDS, TITLE\nfrom app.cache import cached_predict as predict   # v2.4: repeats come from the cache\n")


def gzip():
    """Day 7: the real server sends big answers gzip-compressed."""
    a = _edit("app/serve2.py", "gzip_app", "from app.v2 import make_app2\n", "from app.compress import gzip_app\nfrom app.v2 import make_app2\n")
    b = _edit("app/serve2.py", "gzip_app(make_app2", "make_app2(**kw)", "gzip_app(make_app2(**kw))")
    return a or b


STEPS = {"index": index, "stats": stats, "cache": cache, "gzip": gzip}


def apply(*names):
    """Applies the named changes (all if none). Returns the names that changed a file now."""
    return [n for n in (names or STEPS) if STEPS[n]()]


if __name__ == "__main__":
    done = apply()
    print("changed now:", ", ".join(done) or "nothing (all 4 were already in)")
    print(f"optimize: {len(STEPS)} of {len(STEPS)} speed changes in")
