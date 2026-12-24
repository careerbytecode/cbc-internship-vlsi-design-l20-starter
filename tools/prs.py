"""Level 12 Reviewer: the practice pull requests from 4 other interns, the edge tests, and the merge.
A pull request here is a new version of one file (+ its tests). review/ is the sandbox: nothing in app/ changes until you merge.
CareerByteCode Team."""
import difflib, os, re, subprocess, sys

HEAD_A = '''"""Saved searches: a person keeps up to LIMIT searches."""
import sqlite3

from app.my_set import SET


def _limit_for(set_no):
    return 3 + set_no % 5


LIMIT = _limit_for(SET)


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS saved_search (who TEXT, q TEXT, at INTEGER)")
    return db
'''
SAVE_BAD = '''

def save(db, who, q, at):
    """Save one search; False when the person already keeps LIMIT."""
    n = db.execute(f"SELECT COUNT(*) FROM saved_search WHERE who = '{who}'").fetchone()[0]
    if n > LIMIT:
        return False
    db.execute("INSERT INTO saved_search VALUES (?, ?, ?)", (who, q, at))
    db.commit()
    return True
'''
SAVE_OK = '''

def save(db, who, q, at):
    """Save one search; False when the person already keeps LIMIT."""
    n = db.execute("SELECT COUNT(*) FROM saved_search WHERE who = ?", (who,)).fetchone()[0]
    if n >= LIMIT:
        return False
    db.execute("INSERT INTO saved_search VALUES (?, ?, ?)", (who, q, at))
    db.commit()
    return True
'''
LIST_BAD = '''

def latest(db, who):
    """This person's searches, newest first."""
    rows = db.execute("SELECT who, q, at FROM saved_search").fetchall()
    rows.sort(key=lambda row: row[2], reverse=True)
    return [row[1] for row in rows if row[0] == who]


def page(items):
    return "<ul>" + "".join(f"<li>{q}</li>" for q in items) + "</ul>"
'''
LIST_OK = '''

def latest(db, who):
    """This person's searches, newest first."""
    rows = db.execute("SELECT q FROM saved_search WHERE who = ? ORDER BY at DESC", (who,)).fetchall()
    return [q for (q,) in rows]


def page(items):
    return "<ul>" + "".join(f"<li>{html.escape(q)}</li>" for q in items) + "</ul>"
'''
CLEAR_NIT = '''

def clear(db, who):
    """Forget every saved search of this person; returns how many."""
    x = db.execute("DELETE FROM saved_search WHERE who = ?", (who,))
    db.commit()
    return x.rowcount
'''
CLEAR_OK = CLEAR_NIT.replace("    x = db", "    cur = db").replace("return x.rowcount", "return cur.rowcount")
EXPORT_D = '''"""Export a person's saved searches to a CSV file."""


def export_csv(db, who, path):
    try:
        rows = db.execute("SELECT q, at FROM saved_search WHERE who = '%s'" % who).fetchall()
    except:
        rows = []
    print("exporting", len(rows))
    out = open(path, "w")
    for row in rows:
        out.write(row[0] + "," + str(row[1]) + "\\n")
    return len(rows)
'''
T_HEAD = '''import unittest

from app import saved


class SavedTest(unittest.TestCase):
    def setUp(self):
        self.db = saved.connect()
'''
T_A = '''
    def test_save_one(self):
        self.assertTrue(saved.save(self.db, "asha", "price of rice", 1))

    def test_save_counts(self):
        saved.save(self.db, "asha", "a", 1); saved.save(self.db, "asha", "b", 2)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM saved_search").fetchone()[0], 2)

    def test_connect_twice(self):
        saved.connect(); self.assertIsNotNone(saved.connect())
'''
T_B = '''
    def test_latest_newest_first(self):
        saved.save(self.db, "asha", "old", 1); saved.save(self.db, "asha", "new", 2)
        self.assertEqual(saved.latest(self.db, "asha")[0], "new")

    def test_page_lists(self):
        self.assertIn("<li>tea</li>", saved.page(["tea"]))
'''
T_C = '''
    def test_clear(self):
        saved.save(self.db, "asha", "a", 1)
        self.assertEqual(saved.clear(self.db, "asha"), 1)
'''
EDGE = '''
    def test_edge_limit(self):
        for k in range(saved.LIMIT):
            self.assertTrue(saved.save(self.db, "ravi", f"q{k}", k))
        self.assertFalse(saved.save(self.db, "ravi", "one too many", 99))

    def test_edge_quote_in_name(self):
        self.assertTrue(saved.save(self.db, "O'Brien", "tea", 1))

    def test_edge_people_apart(self):
        saved.save(self.db, "asha", "mine", 1); saved.save(self.db, "ravi", "his", 2)
        self.assertEqual(saved.latest(self.db, "asha"), ["mine"])

    def test_edge_escape(self):
        self.assertNotIn("<script>", saved.page(["<script>alert(1)</script>"]))

    def test_edge_clear_only_mine(self):
        saved.save(self.db, "asha", "a", 1); saved.save(self.db, "ravi", "b", 2)
        saved.clear(self.db, "asha")
        self.assertEqual(saved.latest(self.db, "ravi"), ["b"])
'''
RULE_TEST = '''
    def test_limit_rule(self):   # added after the mutation test: a changed limit rule must fail a test, for every set
        self.assertEqual([saved._limit_for(s) for s in range(1, 21)], [3 + s % 5 for s in range(1, 21)])
'''
GOOD = HEAD_A.replace("import sqlite3\n", "import html\nimport sqlite3\n", 1).replace('"""Saved searches: a person keeps up to LIMIT searches."""',
    '"""Saved searches (Level 12): merged from reviewed pull requests A, B and C. A person keeps up to LIMIT searches."""', 1) + SAVE_OK + LIST_OK + CLEAR_OK
PRS = {  # name: (author, title, base file, new file, tests)
    "A": ("Ravi (intern)", "Saved searches: save up to LIMIT per person", "", HEAD_A + SAVE_BAD, T_HEAD + T_A),
    "B": ("Meera (intern)", "Saved searches: newest first + a small page", HEAD_A + SAVE_OK, HEAD_A + SAVE_OK + LIST_BAD, T_HEAD + T_A + T_B),
    "C": ("Kiran (intern)", "Saved searches: clear my list", GOOD.replace(CLEAR_OK, ""), GOOD.replace(CLEAR_OK, CLEAR_NIT), T_HEAD + T_A + T_B + T_C),
    "D": ("Sam (intern)", "Export saved searches to CSV", "", EXPORT_D, ""),
}
FIXED = {"A": HEAD_A + SAVE_OK, "B": HEAD_A.replace("import sqlite3\n", "import html\nimport sqlite3\n", 1) + SAVE_OK + LIST_OK, "C": GOOD}


def diff(name):
    a, t, base, new, _ = PRS[name]
    path = "app/export_saved.py" if name == "D" else "app/saved.py"
    d = list(difflib.unified_diff(base.splitlines(), new.splitlines(), "a/" + path, "b/" + path, lineterm="", n=1))
    return f"Pull request {name}: {t} (by {a})\n" + "\n".join(d)


def sandbox(name, src=None, tests=""):
    """review/<name>/: a throwaway copy with only this file + its tests, so a pull request never touches your app."""
    root = os.path.join("review", name)
    os.makedirs(os.path.join(root, "app"), exist_ok=True); os.makedirs(os.path.join(root, "tests"), exist_ok=True)
    w = lambda p, s: open(os.path.join(root, p), "w", encoding="utf-8").write(s)
    w("app/__init__.py", ""); w("app/my_set.py", open("app/my_set.py", encoding="utf-8").read())
    w("app/saved.py", PRS[name][3] if src is None else src)
    w("tests/test_saved.py", (PRS[name][4] or T_HEAD) + tests)
    return root


def run_tests(root, names=None):
    """Run the sandbox tests (or only the named ones). Returns (passed, ran, names of the failing tests)."""
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    what = [f"tests.test_saved.SavedTest.{n}" for n in names] if names else ["tests.test_saved"]
    r = subprocess.run([sys.executable, "-B", "-W", "ignore", "-m", "unittest"] + what, cwd=root, capture_output=True, text=True, env=env)
    o = r.stdout + r.stderr
    ran = int((re.search(r"Ran (\d+) test", o) or [0, 0])[1]); bad = sum(int(x) for x in re.findall(r"(?:failures|errors)=(\d+)", o))
    names = re.findall(r"^(?:FAIL|ERROR): (\w+)", o, re.M)
    return ran - bad, ran, names


def merge(rule_test=None):
    """Put the reviewed, fixed feature into your app: app/saved.py + tests/test_saved.py (11 tests; 12 after the mutation test day)."""
    if rule_test is None:
        rule_test = os.path.exists("tests/test_saved.py") and "test_limit_rule" in open("tests/test_saved.py", encoding="utf-8").read()
    want = {"app/saved.py": GOOD, "tests/test_saved.py": T_HEAD + T_A + T_B + T_C + EDGE.replace("test_edge_", "test_") + (RULE_TEST if rule_test else "")}
    for p, s in want.items():
        if not os.path.exists(p) or open(p, encoding="utf-8").read() != s:
            open(p, "w", encoding="utf-8").write(s)
            import importlib.util
            pyc = importlib.util.cache_from_source(os.path.abspath(p))
            if os.path.exists(pyc):
                os.remove(pyc)
    return list(want)


EDGE_FOR = {"A": ["test_edge_limit", "test_edge_quote_in_name"], "B": ["test_edge_people_apart", "test_edge_escape"], "C": ["test_edge_clear_only_mine"]}
EDGE_SAYS = {  # what a failing edge test means, written as a kind review comment
    "test_edge_limit": "a person can save LIMIT + 1 searches (the check uses > where it needs >=)",
    "test_edge_quote_in_name": "a name with a quote, like O'Brien, makes the query fail",
    "test_edge_people_apart": "one person sees another person's searches",
    "test_edge_escape": "a search typed as <script> comes back as live HTML",
    "test_edge_clear_only_mine": "clear removes other people's searches too",
}


def review_pr(name, write=True):
    """Review one pull request: the rubric findings, the edge tests in a sandbox, kind comments and a decision.
    Writes (or rewrites) its section in project/REVIEWS.md. Returns (findings, failing edge tests, decision)."""
    from tools.review import review, comment, decision
    author, title, base, new, tests = PRS[name]
    fs = review(new, tests)
    fails = []
    if name in EDGE_FOR:
        root = sandbox(name, tests=EDGE)
        _, _, fails = run_tests(root, EDGE_FOR[name])
        fails = sorted(set(fails))
    dec = decision(fs, len(fails))
    lines = [f"## Pull request {name}: {title} (by {author})", ""]
    lines += [comment(f) for f in fs]
    lines += [f"- **bug** (edge test {t}) {EDGE_SAYS[t]}. Why: the tests in the pull request do not try this case. Suggestion: add this test to the pull request and make it pass." for t in fails]
    if not fs and not fails:
        lines += ["- **praise** Clear, small and tested. Why: easy to review and easy to undo. Suggestion: keep pull requests this size."]
    lines += ["", f"Decision: {dec}", ""]
    if write:
        os.makedirs("project", exist_ok=True)
        path = "project/REVIEWS.md"
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else "# My code reviews (Level 12 Reviewer)\n\n"
        parts = re.split(r"(?m)^(?=## Pull request )", old)
        keep = [p for p in parts[1:] if not p.startswith(f"## Pull request {name}:")]
        sec = sorted(keep + ["\n".join(lines) + "\n"], key=lambda p: p[16])
        open(path, "w", encoding="utf-8").write(parts[0] + "".join(sec))
    return fs, fails, dec


def say(name, fs, fails, dec):
    """One plain line about a review, for example: PR A review: 1 rule finding (1 blocker), 2 edge tests fail -> request changes."""
    groups = []
    for sev in ("blocker", "should", "nit"):
        n = sum(1 for f in fs if f[1] == sev)
        if n:
            groups.append(f"{n} {sev}")
    found = f"{len(fs)} rule finding" + ("" if len(fs) == 1 else "s") + (f" ({', '.join(groups)})" if groups else "")
    edge = f"{len(fails)} edge test" + ("" if len(fails) == 1 else "s") + " fail" + ("" if len(fails) != 1 else "s")
    if fails:
        edge += " (" + ", ".join(t.replace("test_edge_", "").replace("_", " ") for t in fails) + ")"
    return f"PR {name} review: {found}, {edge} -> {dec}"
