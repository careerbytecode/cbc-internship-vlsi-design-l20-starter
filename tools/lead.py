"""Level 17 Leader: lead a small team project to v3.1 (CareerByteCode internships).
You lead 3 practice teammates (their names and skills come from your set). Together you add tags to your app:
app/tags.py (tag any saved item, find items by tag). Your teammates' pull requests live in lead/ and every
function here makes them again when a fresh copy (Colab) does not have them. Plain Python, nothing to install."""
import json, os, subprocess, sys

FIRST = ["Asha", "Ravi", "Meena", "Karthik", "Divya", "Arjun", "Priya", "Vikram", "Nila", "Sanjay", "Kavya", "Rahul"]
SKILLS = ["store", "api", "tests", "docs"]
TASKS = [  # id, title, skill, points, waits for
    ("T1", "store: save tags for an item", "store", 3, []),
    ("T2", "api: add_tag, tags_of and find", "api", 3, ["T1"]),
    ("T3", "tests: 6 tag tests", "tests", 2, ["T2"]),
    ("T4", "docs: a Tags section in README.md", "docs", 1, ["T2"]),
    ("T5", "api: remove_tag", "api", 2, ["T1"]),
    ("T6", "store: the same tag in any case", "store", 2, ["T1"]),
]
RULES = ["Small pull requests (under 150 lines)", "Every pull request has a test or says why not", "Review within one working day",
         "Kind comments: say why and suggest a fix", "Blocked for 2 hours? Say it in the standup chat", "main stays green: never merge on red"]


def team(s):
    """Your 3 teammates for set s: name, strong skill, second skill."""
    out = []
    three = ["store", "api", "tests"]
    for k in range(3):
        out.append({"name": FIRST[(s * 5 + k * 7) % 12], "skill": three[(s + k) % 3], "also": "docs" if k == s % 3 else three[(s + k + 1) % 3]})
    return out


def assign(s):
    """Each task goes to the person whose strong skill matches, with the lowest load; nobody matches = you (the lead)."""
    people = team(s) + [{"name": "You", "skill": "lead", "also": ""}]
    load = {p["name"]: 0 for p in people}
    out = []
    for tid, title, skill, pts, deps in TASKS:
        fit = [p for p in people if p["skill"] == skill] or [p for p in people if p["also"] == skill] or people
        who = min(fit, key=lambda p: (load[p["name"]], p["name"]))
        load[who["name"]] += pts
        out.append({"id": tid, "title": title, "skill": skill, "points": pts, "waits": deps, "owner": who["name"], "match": who["skill"] == skill})
    return out, load


def blocker(s):
    """The teammate who owns T2 (the API) waits for T1 (the store) and is blocked by a failing check."""
    a, _ = assign(s)
    by = {t["id"]: t["owner"] for t in a}
    return by["T2"], by["T1"]


PR1 = '''"""Tags store (pull request 1 by {who}): save tags for any item in data/tags.json."""
import json, os
PATH = "data/tags.json"
LIMIT = 10


def _load():
    if not os.path.exists(PATH):
        return {{}}
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def _save(d):
    os.makedirs(os.path.dirname(PATH) or ".", exist_ok=True)
    tmp = PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, sort_keys=True)
    os.replace(tmp, PATH)


def norm(tag):
    return str(tag).strip().replace(" ", "-")[:30]
'''
PR1_FIX = ('    return str(tag).strip().replace(" ", "-")[:30]', '    return str(tag).strip().lower().replace(" ", "-")[:30]')
PR2 = '''

# API (pull request 2 by {who}): add_tag, tags_of, remove_tag and find.
def add_tag(item, tag):
    t = norm(tag)
    if not t:
        raise ValueError("empty tag")
    d = _load()
    tags = d.setdefault(str(item), [])
    if t not in tags:
        tags.append(t)
    _save(d)
    return sorted(tags)


def tags_of(item):
    return sorted(_load().get(str(item), []))


def remove_tag(item, tag):
    d = _load()
    try:
        d[str(item)].remove(norm(tag))
    except:
        pass
    _save(d)
    return sorted(d.get(str(item), []))


def find(tag):
    t = norm(tag)
    return sorted(k for k, v in _load().items() if t in v)
'''
PR2_FIX = [('    if t not in tags:\n        tags.append(t)', '    if t not in tags:\n        if len(tags) >= LIMIT:\n            raise ValueError("at most 10 tags")\n        tags.append(t)'),
           ('    except:\n        pass', '    except (KeyError, ValueError):\n        pass')]
PR3 = '''## Tags (pull request 3 by {who})
Tag any saved item and find items by tag (app/tags.py):

    from app.tags import add_tag, tags_of, find
    tag_add(7, "Urgent")      # -> ["urgent"]
    tags_of(7)                 # -> ["urgent"]
    find("urgent")             # -> ["7"]

Tags are the same in any case ("Urgent" = "urgent"), at most 10 per item.
'''
PR3_FIX = ('    tag_add(7, "Urgent")      # -> ["urgent"]', '    add_tag(7, "Urgent")      # -> ["urgent"]')
TESTS = '''"""6 tag tests (written by {who}, Level 17 team project). Run: python -m unittest tests.test_tags"""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app.tags as T


class TagTests(unittest.TestCase):
    def setUp(self):
        self.old = T.PATH
        T.PATH = os.path.join(tempfile.mkdtemp(), "tags.json")

    def tearDown(self):
        T.PATH = self.old

    def test_add_and_read(self):
        self.assertEqual(T.add_tag(1, "Urgent"), ["urgent"])
        self.assertEqual(T.tags_of(1), ["urgent"])

    def test_same_tag_any_case(self):
        T.add_tag(1, "Python"); T.add_tag(1, "python ")
        self.assertEqual(T.tags_of(1), ["python"])

    def test_find(self):
        T.add_tag(1, "red"); T.add_tag(2, "red"); T.add_tag(3, "blue")
        self.assertEqual(T.find("RED"), ["1", "2"])

    def test_remove(self):
        T.add_tag(1, "a"); T.add_tag(1, "b")
        self.assertEqual(T.remove_tag(1, "A"), ["b"])
        self.assertEqual(T.remove_tag(9, "x"), [])

    def test_limit(self):
        for i in range(10):
            T.add_tag(1, f"t{{i}}")
        with self.assertRaises(ValueError):
            T.add_tag(1, "one-more")

    def test_empty_tag(self):
        with self.assertRaises(ValueError):
            T.add_tag(1, "   ")


if __name__ == "__main__":
    unittest.main()
'''


def prs(s):
    """The 3 pull requests of your teammates for set s (as they first sent them) + their tests."""
    a, _ = assign(s)
    by = {t["id"]: t["owner"] for t in a}
    return {"lead/pr1_store.py": PR1.format(who=by["T1"]), "lead/pr2_api.py": PR2.format(who=by["T2"]),
            "lead/pr3_docs.md": PR3.format(who=by["T4"]), "lead/test_tags.py": TESTS.format(who=by["T3"])}


def ensure(s):
    """Makes lead/ again in a fresh copy (Colab): the pull requests, the standup chat and the team log."""
    os.makedirs("lead", exist_ok=True)
    for p, body in prs(s).items():
        if not os.path.exists(p):
            open(p, "w", encoding="utf-8").write(body)
    if not os.path.exists("lead/standup.txt"):
        open("lead/standup.txt", "w", encoding="utf-8").write(standup_text(s))
    if not os.path.exists("lead/log.json"):
        open("lead/log.json", "w", encoding="utf-8").write(json.dumps(log(s), indent=1))


def standup_text(s):
    t = team(s); b, store = blocker(s)
    lines = []
    for p in t + [{"name": "You"}]:
        if p["name"] == "You":
            continue
        if p["name"] == b:
            lines.append(f"{p['name']}: yesterday: started the API. today: add_tag. blocked: the store check fails, \"Python\" and \"python\" become 2 tags (waiting for {store}).")
        else:
            lines.append(f"{p['name']}: yesterday: read the task. today: my part of the tags feature. blocked: no.")
    return "\n".join(lines) + "\n"


def store_checks(src):
    """3 quick checks of the store part (pull request 1)."""
    ns = {}
    exec(compile(src, "pr1_store.py", "exec"), ns)
    return [("same tag in any case", ns["norm"]("Python ") == ns["norm"]("python")), ("spaces become -", ns["norm"]("big sale") == "big-sale"),
            ("at most 30 letters", len(ns["norm"]("x" * 50)) == 30)]


def review_texts(p1, p2, p3):
    """Your review of the 3 pull requests from their text: (file, comments, decision)."""
    out = []
    c1 = [] if all(ok for _, ok in store_checks(p1)) else ["norm(): 'Python' and 'python' become 2 tags; add .lower() so a tag is the same in any case."]
    out.append(("lead/pr1_store.py", c1, "approve" if not c1 else "request changes"))
    c2 = []
    if "LIMIT" not in p2:
        c2.append("add_tag(): no limit, one item could get 1000 tags; stop at LIMIT (10) with a ValueError.")
    if "except:" in p2:
        c2.append("remove_tag(): a bare except hides every error; catch only KeyError and ValueError.")
    out.append(("lead/pr2_api.py", c2, "approve" if not c2 else "request changes"))
    c3 = ["The example calls tag_add(), the function is add_tag(); a reader who copies it gets an error."] if "tag_add(" in p3 else []
    out.append(("lead/pr3_docs.md", c3, "approve" if not c3 else "request changes"))
    return out


def unblock(s):
    """Day 6: the store fix you made with its author (a fresh copy makes it again)."""
    ensure(s)
    t = open("lead/pr1_store.py", encoding="utf-8").read()
    if PR1_FIX[0] in t:
        open("lead/pr1_store.py", "w", encoding="utf-8").write(t.replace(*PR1_FIX))


def review(s):
    """Your review of the 3 pull requests as they are now in lead/."""
    ensure(s)
    r = lambda f: open(f, encoding="utf-8").read()
    return review_texts(r("lead/pr1_store.py"), r("lead/pr2_api.py"), r("lead/pr3_docs.md"))


def first_review(s):
    """The review you wrote on day 7 (after the day 6 unblock), the same on every copy."""
    p = prs(s)
    return review_texts(p["lead/pr1_store.py"].replace(*PR1_FIX), p["lead/pr2_api.py"], p["lead/pr3_docs.md"])


def fix_prs(s):
    """The authors push their fixes after your review (the same fixes every real team would make)."""
    ensure(s)
    for p, pairs in (("lead/pr1_store.py", [PR1_FIX]), ("lead/pr2_api.py", PR2_FIX), ("lead/pr3_docs.md", [PR3_FIX])):
        t = open(p, encoding="utf-8").read()
        for a, b in pairs:
            t = t.replace(a, b)
        open(p, "w", encoding="utf-8").write(t)


def merge(s):
    """Merges in the order the tasks wait for each other: store, api, docs, then the tests. Returns the order."""
    fix_prs(s)
    code = open("lead/pr1_store.py", encoding="utf-8").read() + open("lead/pr2_api.py", encoding="utf-8").read()
    open("app/tags.py", "w", encoding="utf-8").write(code)
    os.makedirs("tests", exist_ok=True)
    open("tests/test_tags.py", "w", encoding="utf-8").write(open("lead/test_tags.py", encoding="utf-8").read())
    readme = open("README.md", encoding="utf-8").read() if os.path.exists("README.md") else ""
    if "## Tags" not in readme:
        open("README.md", "w", encoding="utf-8").write(readme.rstrip() + "\n\n" + open("lead/pr3_docs.md", encoding="utf-8").read())
    return ["store", "api", "docs"]


def run_tags_tests():
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "tests.test_tags"], capture_output=True, text=True)
    out = r.stdout + r.stderr
    ran = int(out.split("Ran ")[1].split(" ")[0]) if "Ran " in out else 0
    bad = 0
    for w in ("failures=", "errors="):
        if w in out:
            bad += int(out.split(w)[1].split(")")[0].split(",")[0])
    return ran - bad, ran, out


def risks(s):
    a, load = assign(s)
    top = max(load, key=lambda k: (load[k], k)); b, store = blocker(s)
    return [(f"{store} owns the store (T1) and 4 tasks wait for it", store, "T1 first; pair on it on day 1 if it slips"),
            (f"{top} has the most points ({load[top]})", top, "move one small task if they fall behind"),
            ("Only one person knows the store code", "You", "the code tour in docs/ONBOARDING.md + a second reviewer"),
            ("A merge on a red build breaks main for everyone", "You", "rule 6: never merge on red; CI must pass first")]


def burndown(s):
    """Day by day: each person does up to 3 points a day, a task starts only when the task it waits for is done."""
    a, _ = assign(s)
    left = {t["id"]: t["points"] for t in a}; done = set(); days = []
    total = sum(left.values()); rest = total
    for day in range(1, 11):
        cap = {}
        finished = []
        for t in a:
            if t["id"] in done or any(w not in done for w in t["waits"]):
                continue
            c = cap.get(t["owner"], 3)
            use = min(c, left[t["id"]])
            left[t["id"]] -= use; cap[t["owner"]] = c - use; rest -= use
            if left[t["id"]] == 0:
                finished.append(t["id"])
        done.update(finished)
        days.append(rest)
        if rest == 0:
            break
    return total, days


def log(s):
    """The team log of the 3 pull requests: hours from the start of the week (opened, first review, merged)."""
    out = []
    for k, name in enumerate(["store", "api", "docs"]):
        o = 2 + k * 9 + (s % 3); r = o + 2 + ((s + k) % 5); m = r + 3 + ((s * 2 + k) % 4)
        out.append({"pr": name, "opened": o, "first_review": r, "merged": m})
    return out


def median(xs):
    xs = sorted(xs); n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def onboarding_steps():
    return [("Read the README", "README.md"), ("See what changed in each level", "CHANGELOG.md"), ("Start the app", "app/serve.py"),
            ("The routes", "openapi.json"), ("Where data is kept", "app/store.py"), ("The tags feature", "app/tags.py"),
            ("Run the tag tests", "tests/test_tags.py"), ("The security rules", "SECURITY.md")]
