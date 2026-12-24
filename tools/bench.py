"""Benchmark (Level 10 Optimizer): calls every main route of your app 40 times on the practice database and compares the
95th percentile time (p95) with its budget. Exit code 1 = a route is over budget (CI fails). Usage: python tools/bench.py"""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
BUDGETS = {"/": 250, "/api/stats": 100, "/api/search?limit=100": 150, "/api/search?label={LABEL}&limit=20": 50, "/api/export.csv": 400}   # milliseconds, p95
RUNS = 40


def p95(xs):
    xs = sorted(xs)
    return xs[max(0, int(round(0.95 * len(xs))) - 1)]


def bench(db=None, runs=RUNS):
    """{route: (p95 ms, budget ms, ok)} on the practice database (seeded first if it is missing)."""
    from app.auth import make_key
    from app.client import call
    from app.v2 import make_app2
    from tools.seed import DB, seed
    db = db or DB
    if not os.path.exists(db):
        seed(db)
    key = make_key(); app = make_app2(db, keys=[key], per_minute=100000)
    label = app.store.db.execute("SELECT label FROM answers ORDER BY id LIMIT 1").fetchone()[0]
    out = {}
    for route, budget in BUDGETS.items():
        path = route.replace("{LABEL}", label.replace(" ", "+"))
        times = []
        for _ in range(runs):
            t0 = time.perf_counter(); st, _, _ = call(app, "GET", path, None, {"X-API-Key": key}); times.append((time.perf_counter() - t0) * 1000)
            assert st == 200, (path, st)
        v = p95(times); out[route] = (round(v, 1), budget, v <= budget)
    app.store.db.close()
    return out


if __name__ == "__main__":
    res = bench()
    for r, (v, b, ok) in res.items():
        print(f"{'OK  ' if ok else 'SLOW'} {r:40s} p95 {v:7.1f} ms  (budget {b} ms)")
    os.makedirs(os.path.join(ROOT, "project"), exist_ok=True)
    json.dump({r: {"p95_ms": v, "budget_ms": b} for r, (v, b, ok) in res.items()}, open(os.path.join(ROOT, "project", "BENCH.json"), "w"), indent=1)
    good = sum(ok for _, _, ok in res.values())
    print(f"bench: {good} of {len(res)} routes within budget")
    sys.exit(0 if good == len(res) else 1)
