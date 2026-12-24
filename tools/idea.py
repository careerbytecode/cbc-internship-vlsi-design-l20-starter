"""Level 15 Innovator: your own idea, built into your app. People get an answer from your app but cannot see what would
change it. The idea: "Try other values" (what-if): keep the input, change ONE field to values real people used, and show
which answers change; explain() ranks the fields by how often they change the answer. Plain Python. CareerByteCode Team."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
NAMES = ["Asha", "Ravi", "Meena", "Arjun", "Divya", "Karthik", "Priya", "Sanjay", "Lakshmi", "Vikram"]
PAINS = [("what", "I got an answer, but I do not know what to change to get a better one"),
         ("why", "I want to know which part of my input matters most"),
         ("compare", "I want to compare two inputs side by side"),
         ("save", "I want to save answers I like"),
         ("share", "I want to send my answer to a friend")]
# (idea, pain it solves, reach = people a month out of 1000, impact 1-3, confidence 0.5-1, effort in days)
IDEAS = [("Try other values (what-if)", "what", 600, 3, 0.8, 3), ("Which field matters most (explain)", "why", 500, 2, 0.8, 2),
         ("Compare two inputs", "compare", 300, 2, 0.7, 3), ("Saved answers", "save", 250, 1, 0.9, 2),
         ("Share link", "share", 200, 1, 0.9, 1), ("Answer in Tamil and Hindi", "lang", 400, 2, 0.5, 8)]


def personas(set_no):
    """5 people who use your app (their pains differ per set, the 'what' pain shows up 3 or 4 times)."""
    out = []
    for k in range(5):
        name = NAMES[(set_no + k * 3) % len(NAMES)]
        pains = ["what"] if (k + set_no) % 5 != 0 or k == 0 else []
        pains.append(PAINS[1 + (set_no + k) % 4][0])
        out.append((name, pains))
    return out


def rice(reach, impact, conf, effort):
    return round(reach * impact * conf / effort)


def scored():
    return sorted(((rice(r, i, c, e), n, p) for n, p, r, i, c, e in IDEAS), reverse=True)


def values_for(field, set_no, n=5, base=None):
    """n values of one field that real people used (from your own set's samples), spread out, not the one you have."""
    from app.core import sample
    seen = []
    for k in range(60):
        v = sample(set_no, k).get(field)
        if v is not None and v != base and v not in seen:
            seen.append(v)
    if seen and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in seen):
        seen.sort()
        if len(seen) > n:
            seen = [seen[round(i * (len(seen) - 1) / (n - 1))] for i in range(n)]
    return seen[:n]


def _same(a, b):
    return json.dumps(a.get("label", a), sort_keys=True) == json.dumps(b.get("label", b), sort_keys=True)


def whatif(x, field, set_no, n=5):
    """[(value, output, changed)] for n other values of one field. changed = the label (or the whole answer) is different."""
    from app.core import predict
    base = predict(x); out = []
    for v in values_for(field, set_no, n, base=x.get(field)):
        y = dict(x); y[field] = v; o = predict(y)
        out.append((v, o, not _same(o, base)))
    return base, out


def explain(x, set_no, n=5):
    """[(field, changes out of n tries)], the field that changes the answer most first."""
    from app.core import FIELDS
    rank = []
    for f in FIELDS:
        _b, tries = whatif(x, f, set_no, n)
        rank.append((f, sum(1 for t in tries if t[2]), len(tries)))
    return sorted(rank, key=lambda r: (-r[1], list(FIELDS).index(r[0])))


def pick_field(set_no):
    """The field your set explores first."""
    from app.core import FIELDS
    fs = list(FIELDS)
    return fs[set_no % len(fs)]


def bad_bodies(x, f):
    """50 bad requests for POST /api/whatif: broken JSON, wrong types, missing parts, bad limits."""
    BAD = ["", "null", "[]", "{", "1", '"x"', json.dumps({"field": f}), json.dumps({"input": {}, "field": f}), json.dumps({"input": x, "field": 5}),
           json.dumps({"input": x, "field": f, "limit": 0}), json.dumps({"input": x, "field": f, "limit": 11}), json.dumps({"input": x, "field": f, "limit": "5"}),
           json.dumps({"input": x, "field": f, "limit": True}), json.dumps({"input": [x], "field": f}), json.dumps({"input": x, "field": [f]})]
    return [BAD[k % len(BAD)] if k < len(BAD) * 2 else json.dumps({"input": {kk: [v] for kk, v in x.items()}, "field": f}) for k in range(50)]


def bad_run(set_no):
    """(4xx answers, server errors) for the 50 bad bodies."""
    from app.client import call
    from app.core import sample
    from app.v2 import make_app2
    app = make_app2(db_path=":memory:", keys=["k1"], per_minute=10_000)
    codes = [call(app, "POST", "/api/whatif", b, {"X-API-Key": "k1"})[0] for b in bad_bodies(sample(set_no, 0), pick_field(set_no))]
    return sum(1 for c in codes if 400 <= c < 500), sum(1 for c in codes if c >= 500)
