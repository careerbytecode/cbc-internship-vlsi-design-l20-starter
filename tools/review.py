"""Level 12 Reviewer: the code review rubric as a tool. It reads Python files and lists findings: rule, severity, line,
what is wrong, why it matters and a suggestion. Blockers stop a merge; "should" needs a fix or a reason; a nit is optional.
Usage: python tools/review.py app/saved.py   (or: review(source, tests_source) from your own script). CareerByteCode Team."""
import ast, sys

RULES = [  # (id, severity, what, why, suggestion)
    ("R1", "blocker", "SQL built from changing text", "a name like O'Brien breaks it, and an attacker can read or change other rows", "keep the SQL fixed and pass values with ? : execute(sql, (who,))"),
    ("R2", "blocker", "HTML not escaped", "text typed by a person could run as a script in someone else's browser", "wrap every value in html.escape() before it goes into HTML"),
    ("R3", "should", "reads every row, then filters in Python", "it gets slower with every new row and pulls other people's data into memory", "filter in SQL: WHERE who = ? (the index does the work)"),
    ("R4", "should", "public function without a test", "nobody will notice when it breaks", "add one test that calls it with a normal value and one edge value"),
    ("R5", "should", "bare except", "it hides real bugs, even a typo, and the caller never knows", "catch the one error you expect, for example sqlite3.Error, and say what happened"),
    ("R8", "should", "file opened without with", "the file may stay open or half written when something fails", "use: with open(path, 'w', encoding='utf-8') as f:"),
    ("R6", "nit", "print() left in library code", "it fills the logs and the tests with noise", "remove it, or use the logger from app/obs.py"),
    ("R7", "nit", "one-letter name", "the next reader has to guess what it holds", "use a name that says what it is, for example cur or row"),
]
BY = {r[0]: r for r in RULES}
SHORT_OK = {"i", "j", "k", "n", "_"}


def _escaped(v):
    return isinstance(v, ast.Call) and (getattr(v.func, "attr", "") == "escape" or getattr(v.func, "id", "") in ("escape", "esc"))


def review(src, tests_src=""):
    tree = ast.parse(src); out = []
    add = lambda rid, node: out.append((rid, BY[rid][1], getattr(node, "lineno", 0)))
    with_calls = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.With):
            for it in node.items:
                with_calls.add(id(it.context_expr))
    for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
        args = {a.arg for a in fn.args.args}
        if not fn.name.startswith("_") and fn.name not in tests_src:
            add("R4", fn)
        for node in ast.walk(fn):
            if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "execute" and node.args:
                q = node.args[0]
                if isinstance(q, ast.JoinedStr) or (isinstance(q, ast.BinOp) and isinstance(q.op, (ast.Mod, ast.Add))):
                    add("R1", node)
                elif isinstance(q, ast.Constant) and isinstance(q.value, str):
                    s = q.value.upper()
                    if s.startswith("SELECT") and " WHERE " not in s and "who" in args:
                        add("R3", node)
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            text = "".join(v.value for v in node.values if isinstance(v, ast.Constant) and isinstance(v.value, str))
            if "<" in text and any(isinstance(v, ast.FormattedValue) and not _escaped(v.value) for v in node.values):
                add("R2", node)
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            add("R5", node)
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "open" and id(node) not in with_calls:
            add("R8", node)
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "print":
            add("R6", node)
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and len(t.id) == 1 and t.id not in SHORT_OK:
                    add("R7", node)
    order = {r[0]: i for i, r in enumerate(RULES)}
    return sorted(set(out), key=lambda f: (order[f[0]], f[2]))


def comment(f):
    rid, sev, line = f; _, _, what, why, sug = BY[rid]
    return f"- **{sev}** (line {line}, {rid}) {what}. Why: {why}. Suggestion: {sug}."


def decision(findings, bugs=0):
    return "request changes" if bugs or any(f[1] in ("blocker", "should") for f in findings) else "approve"


if __name__ == "__main__":
    for path in sys.argv[1:] or ["app/saved.py"]:
        fs = review(open(path, encoding="utf-8").read())
        print(path, ":", len(fs), "findings")
        for f in fs:
            print(" ", comment(f))
    sys.exit(1 if any(f[1] == "blocker" for p in sys.argv[1:] for f in review(open(p, encoding="utf-8").read())) else 0)
