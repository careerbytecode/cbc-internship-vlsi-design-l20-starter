"""Threat model (Level 11 Guardian): lists every route of your app, who can call it, what it takes in and what could go wrong
(STRIDE: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege).
Usage: python tools/threats.py  (writes project/THREATS.md)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def rows():
    """[(method, path, needs key, takes input, risks)] for every route."""
    from app.f_docs import V1
    from app.v2 import make_app2
    app = make_app2(db_path=":memory:", keys=["k"])
    rs = [(m, p, k) for m, p, k, _ in V1] + [(m, p, bool(mod.NEED_KEY)) for (m, p), mod in sorted(app.routes.items())]
    out = []
    for m, p, k in rs:
        takes = m == "POST" or p in ("/api/search", "/api/range", "/api/answer", "/api/export.csv")
        risk = []
        if not k:
            risk.append("I: a stranger can read it")
        if takes:
            risk.append("T: bad or hostile input")
        if m == "POST":
            risk.append("D: floods of calls")
        if k:
            risk.append("S: guessed or stolen keys")
        if p.startswith("/hooks"):
            risk.append("S: fake partner events (signed with HMAC)")
        out.append((m, p, k, takes, risk))
    return out


def write(path="project/THREATS.md"):
    rs = rows()
    lines = ["# Threat model (Level 11 Guardian)", "", "Assets: the answers people saved, the API keys, the partner token and the webhook secret.", "",
             "| Route | Key | Takes input | What could go wrong |", "|---|---|---|---|"]
    lines += [f"| {m} {p} | {'yes' if k else 'no'} | {'yes' if t else 'no'} | {'; '.join(r)} |" for m, p, k, t, r in rs]
    lines += ["", "## What I will check", "- Fuzz every route: bad input gets 4xx, never a crash", "- SQL injection and HTML injection",
              "- Security headers, wrong-key lockout, what strangers can read", "- Secrets and config, logs, a security check in CI"]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return rs


if __name__ == "__main__":
    rs = write()
    print(open("project/THREATS.md", encoding="utf-8").read())
    print(f"threats: {len(rs)} routes, {sum(1 for r in rs if r[3])} take input, {sum(1 for r in rs if r[2])} need a key")
