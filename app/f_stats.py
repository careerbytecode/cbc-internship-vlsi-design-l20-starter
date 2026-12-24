"""F3 Stats, fast (Level 10 Optimizer): the database counts and averages in one SQL query, so Python no longer reads and
parses every stored answer. Same answer as before. Day 5 copies this over app/f_stats.py."""
METHOD, PATH, NEED_KEY = "GET", "/api/stats", False


def handle(ctx, query, body):
    db = ctx["store"].db
    labels = {lab: n for lab, n in db.execute("SELECT label, COUNT(*) FROM answers GROUP BY label ORDER BY label")}
    avg = db.execute("SELECT AVG(json_extract(output, '$.score')) FROM answers WHERE json_type(output, '$.score') IN ('integer', 'real')").fetchone()[0]
    return 200, {"total": sum(labels.values()), "labels": labels, "avg_score": round(avg, 1) if avg is not None else None}, "application/json"
