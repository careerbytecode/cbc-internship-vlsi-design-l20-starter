"""Level 13 Architect: facts about your own app for the design note, read from the code (routes, budgets, modules, imports,
tables). Usage: from tools.arch import ... (the day scripts call it). CareerByteCode Team."""
import ast, glob, json, os, sqlite3, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
CALLS_PER_USER = 20      # calls a person makes on a busy day (your guess: write why in DESIGN.md)
PEAK = 3                 # the busiest hour is 3 times the average hour
UPTIME = 99.5            # percent of the month the app must answer


def routes():
    from tools.threats import rows
    return rows()


def budgets():
    from tools.bench import BUDGETS
    return dict(BUDGETS)


def modules():
    return sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(ROOT, "app", "*.py")) if not p.endswith(("__init__.py", "my_set.py")))


def imports():
    """[(from module, to module)] for every 'from app.x import' between app modules."""
    out = set()
    for m in modules():
        tree = ast.parse(open(os.path.join(ROOT, "app", m + ".py"), encoding="utf-8").read())
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("app.") and node.module[4:] in modules():
                out.add((m, node.module[4:]))
            elif isinstance(node, ast.Import):
                for a in node.names:
                    if a.name.startswith("app.") and a.name[4:] in modules():
                        out.add((m, a.name[4:]))
    return sorted(out)


def schema(path=":memory:"):
    """[(table, [columns], [indexes])] of the database your app makes."""
    from app.v2 import make_app2
    try:
        from app.jobs import Queue
    except ImportError:
        Queue = None
    app = make_app2(db_path=path, keys=["k"])
    db = app.store.db if hasattr(app, "store") else sqlite3.connect(path)
    if Queue:
        Queue(db)
    out = []
    for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"):
        cols = [r[1] for r in db.execute(f"PRAGMA table_info({t})")]
        idx = [r[1] for r in db.execute(f"PRAGMA index_list({t})") if not r[1].startswith("sqlite_")]
        out.append((t, cols, sorted(idx)))
    return out


def row_bytes(n=200):
    """Average size of one saved answer (input + output JSON), from n answers of your own set."""
    from app.core import predict, sample
    from app.my_set import SET
    sizes = []
    for k in range(n):
        x = sample(SET, k)
        sizes.append(len(json.dumps(x, sort_keys=True)) + len(json.dumps(predict(x), sort_keys=True)) + 40)   # 40 = id, time, label
    return round(sum(sizes) / len(sizes))


def capacity(users):
    b = budgets(); avg_ms = sum(b.values()) / len(b)
    per_day = users * CALLS_PER_USER
    peak_per_s = per_day / 86400 * PEAK
    one_server = 2 * 1000 / avg_ms                  # 2 workers, each answers one call at a time within the average budget
    max_users = int(one_server / PEAK * 86400 / CALLS_PER_USER)
    mb_year = per_day * 365 * row_bytes() / 1_000_000
    return {"per_day": per_day, "peak_per_s": peak_per_s, "one_server_per_s": one_server, "max_users": max_users, "mb_year": mb_year}


ORDER = ["Requirements", "Capacity", "Architecture", "Data model", "Decisions", "Slow work: the job queue", "Failure modes", "SLO and error budget", "API contract", "Review"]


def section(path, title, body):
    """Write (or replace) one '## title' section of a markdown file; sections stay in ORDER. Use ### inside a body."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    secs = {}
    for part in old.split("\n## ")[1:]:
        t, _, b = part.partition("\n")
        secs[t] = b.strip()
    secs[title] = body.strip()
    keys = sorted(secs, key=lambda t: ORDER.index(t) if t in ORDER else 99)
    open(path, "w", encoding="utf-8").write("# Design note (Level 13 Architect)\n\n" + "".join(f"## {t}\n{secs[t]}\n\n" for t in keys))
