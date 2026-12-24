"""Seed a practice database (Level 10 Optimizer): fills data/perf.db with N answers made by your own app from valid inputs
of your set, so speed is measured on a realistic amount of data, never on your real one. Usage: python tools/seed.py [N]"""
import json
import os
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
DB = os.path.join(ROOT, "data", "perf.db")


def inputs(n=50):
    """The first n inputs of your set that pass the input check."""
    from app.check import validate
    from app.core import FIELDS, sample
    from app.my_set import SET
    out, k = [], 0
    while len(out) < n and k < 600:
        x = sample(SET, k); k += 1
        if not validate(x, FIELDS)[1]:
            out.append(x)
    return out


def seed(path=DB, n=3000):
    """Fresh database with n answers (the same 50 inputs, round and round). Returns (n, labels)."""
    from app.core import predict
    from app.store import Store
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        os.remove(path)
    st = Store(path)
    xs = inputs(); ys = [predict(x) for x in xs]
    rows = [(time.time(), json.dumps(xs[i % len(xs)], sort_keys=True), json.dumps(ys[i % len(xs)], sort_keys=True), str(ys[i % len(xs)].get("label", "")))
            for i in range(n)]
    st.db.executemany("INSERT INTO answers (at, input, output, label) VALUES (?, ?, ?, ?)", rows)
    st.db.commit()
    labels = sorted({r[3] for r in rows})
    st.db.close()
    return n, labels


if __name__ == "__main__":
    n, labels = seed(n=int(sys.argv[1]) if len(sys.argv) > 1 else 3000)
    print(f"seeded {n} answers in data/perf.db, labels: {', '.join(labels)}")
