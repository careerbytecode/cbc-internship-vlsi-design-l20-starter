"""SQL injection check (Level 11 Guardian). 1) Reads every app/*.py file: each SQL query must be fixed text with ? for the values,
never text glued together from what a user typed (f-strings, %, .format). 2) Sends injection payloads to search: they must find
nothing extra. Usage: python tools/sqli.py"""
import ast
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
PAYLOADS = ["' OR '1'='1", "x' UNION SELECT id, input, output FROM answers --", "1; DROP TABLE answers"]


def _safe(node, names):
    if isinstance(node, ast.Constant):
        return isinstance(node.value, str)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return _safe(node.left, names) and _safe(node.right, names)
    if isinstance(node, ast.IfExp):
        return _safe(node.body, names) and _safe(node.orelse, names)
    if isinstance(node, ast.Name):
        vals = names.get(node.id, [])
        return bool(vals) and all(_safe(v, {k: x for k, x in names.items() if k != node.id}) for v in vals)
    return False


def scan(top=ROOT):
    """[(file, line, why)] for every execute() whose SQL is not fixed text, and the number of execute() calls read."""
    bad, n = [], 0
    for f in sorted(glob.glob(os.path.join(top, "app", "*.py"))):
        tree = ast.parse(open(f, encoding="utf-8").read())
        for fn in [x for x in ast.walk(tree) if isinstance(x, (ast.FunctionDef, ast.Module))]:
            names = {}
            for a in ast.walk(fn):
                if isinstance(a, ast.Assign):
                    for t in a.targets:
                        if isinstance(t, ast.Name):
                            names.setdefault(t.id, []).append(a.value)
            for c in ast.walk(fn):
                if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr in ("execute", "executemany") and c.args:
                    if isinstance(fn, ast.Module) and any(c in list(ast.walk(d)) for d in tree.body if isinstance(d, (ast.FunctionDef, ast.ClassDef))):
                        continue
                    n += 1
                    if not _safe(c.args[0], names):
                        bad.append((os.path.relpath(f, top), c.lineno, "SQL built from changing text"))
    return bad, n


def payloads():
    """How many rows the payloads found in a practice database where no label matches them (must be 0)."""
    import shutil
    import tempfile
    from app.client import call, js
    from app.v2 import make_app2
    from tools.seed import seed
    from urllib.parse import quote
    tmp = tempfile.mkdtemp(); db = os.path.join(tmp, "sqli.db")
    try:
        seed(db, 40); app = make_app2(db_path=db, keys=["k"], per_minute=1000); rows = 0
        for p in PAYLOADS:
            st, _, body = call(app, "GET", "/api/search?label=" + quote(p) + "&limit=100")
            rows += js(body).get("count", 0) if st == 200 else 0
        left = app.store.count()
        return rows, left
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    bad, n = scan()
    for f, line, why in bad:
        print(f"{f}:{line}: {why}")
    rows, left = payloads()
    print(f"{len(PAYLOADS)} injection payloads found {rows} rows; the table still has {left} answers")
    print(f"sqli: {n} queries read, {len(bad)} built from changing text")
    sys.exit(1 if bad or rows else 0)
