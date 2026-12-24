"""Saved searches (Level 12): merged from reviewed pull requests A, B and C. A person keeps up to LIMIT searches."""
import html
import sqlite3

from app.my_set import SET


def _limit_for(set_no):
    return 3 + set_no % 5


LIMIT = _limit_for(SET)


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS saved_search (who TEXT, q TEXT, at INTEGER)")
    return db


def save(db, who, q, at):
    """Save one search; False when the person already keeps LIMIT."""
    n = db.execute("SELECT COUNT(*) FROM saved_search WHERE who = ?", (who,)).fetchone()[0]
    if n >= LIMIT:
        return False
    db.execute("INSERT INTO saved_search VALUES (?, ?, ?)", (who, q, at))
    db.commit()
    return True


def latest(db, who):
    """This person's searches, newest first."""
    rows = db.execute("SELECT q FROM saved_search WHERE who = ? ORDER BY at DESC", (who,)).fetchall()
    return [q for (q,) in rows]


def page(items):
    return "<ul>" + "".join(f"<li>{html.escape(q)}</li>" for q in items) + "</ul>"


def clear(db, who):
    """Forget every saved search of this person; returns how many."""
    cur = db.execute("DELETE FROM saved_search WHERE who = ?", (who,))
    db.commit()
    return cur.rowcount
