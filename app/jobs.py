"""Slow work goes to a queue (Level 13 Architect). A job waits in SQLite; a worker runs it later, so the person never waits.
Failed jobs are tried again after 2, 4 and 8 seconds; after 3 failed tries a job is 'dead' and a person looks at it.
The same idempotency key twice = one job (a double click never makes two exports). Plain Python, nothing to install."""
import json
import time

MAX_TRIES = 3


class Queue:
    def __init__(self, db, clock=None):
        self.db = db; self.clock = clock or time.time
        self.db.execute("CREATE TABLE IF NOT EXISTS jobs (id INTEGER PRIMARY KEY, kind TEXT, payload TEXT, ikey TEXT UNIQUE,"
                        " state TEXT, tries INTEGER, run_at REAL, error TEXT)")
        self.db.execute("CREATE INDEX IF NOT EXISTS idx_jobs_due ON jobs (state, run_at)")
        self.db.commit()

    def add(self, kind, payload, key=None):
        """Queue one job; returns its id. The same key again returns the first job's id."""
        if key:
            row = self.db.execute("SELECT id FROM jobs WHERE ikey = ?", (key,)).fetchone()
            if row:
                return row[0]
        cur = self.db.execute("INSERT INTO jobs (kind, payload, ikey, state, tries, run_at, error) VALUES (?, ?, ?, 'waiting', 0, ?, '')",
                              (kind, json.dumps(payload, sort_keys=True), key, self.clock()))
        self.db.commit()
        return cur.lastrowid

    def run_once(self, handlers):
        """Run the oldest job that is due. Returns (id, new state) or None when nothing is due."""
        row = self.db.execute("SELECT id, kind, payload, tries FROM jobs WHERE state = 'waiting' AND run_at <= ? ORDER BY run_at, id LIMIT 1",
                              (self.clock(),)).fetchone()
        if not row:
            return None
        jid, kind, payload, tries = row
        try:
            handlers[kind](json.loads(payload))
            self.db.execute("UPDATE jobs SET state = 'done', tries = ? WHERE id = ?", (tries + 1, jid))
            state = "done"
        except Exception as e:          # the job failed: try again later, or give up after MAX_TRIES
            tries += 1
            state = "dead" if tries >= MAX_TRIES else "waiting"
            self.db.execute("UPDATE jobs SET state = ?, tries = ?, run_at = ?, error = ? WHERE id = ?",
                            (state, tries, self.clock() + 2 ** tries, type(e).__name__ + ": " + str(e)[:200], jid))
        self.db.commit()
        return jid, state

    def counts(self):
        return dict(self.db.execute("SELECT state, COUNT(*) FROM jobs GROUP BY state").fetchall())

    def get(self, jid):
        r = self.db.execute("SELECT id, kind, state, tries, error FROM jobs WHERE id = ?", (jid,)).fetchone()
        return dict(zip(("id", "kind", "state", "tries", "error"), r)) if r else None


def export_csv(store, path):
    """The export job: every saved answer to a CSV file (the slow part of F1 Export, done by the worker)."""
    import csv
    import os
    rows = store.db.execute("SELECT id, label, input FROM answers ORDER BY id").fetchall()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["id", "label", "input"]); w.writerows(rows)
    return len(rows)
