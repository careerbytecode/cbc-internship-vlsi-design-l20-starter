"""Level 12 Reviewer: interview 3 is about YOUR app. This reads your own code and drafts 8 answers with real facts in them
(routes, modules, tests, versions, what each level added). Usage: python tools/walk.py  (writes project/INTERVIEW3.md).
Then say every answer out loud in your own words. CareerByteCode Team."""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def facts():
    from tools.threats import rows
    import app
    rs = rows()
    mods = sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(ROOT, "app", "*.py")) if not p.endswith(("__init__.py", "my_set.py")))
    tests = sum(len(re.findall(r"^\s+def test_", open(p, encoding="utf-8").read(), re.M)) for p in glob.glob(os.path.join(ROOT, "tests", "test_*.py")))
    ch = open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read() if os.path.exists(os.path.join(ROOT, "CHANGELOG.md")) else ""
    vers = re.findall(r"^## (v[0-9.]+)", ch, re.M)
    return {"routes": len(rs), "keyed": sum(1 for r in rs if r[2]), "modules": mods, "tests": tests, "version": app.VERSION, "versions": vers}


def write(path="project/INTERVIEW3.md"):
    f = facts()
    QA = [
        ("Walk me through your app in 2 minutes.", f"It is a small web app in plain Python: {f['routes']} routes ({f['keyed']} need a key), {len(f['modules'])} modules in app/, a SQLite store, and {f['tests']} tests. It is at v{f['version']}."),
        ("How is the code organised?", f"app/ holds one module per job ({', '.join(f['modules'][:6])} and more); tools/ holds the scripts I run (bench, deploy, security checks, review); tests/ holds the tests."),
        ("How did the app grow?", f"Release by release: {', '.join(f['versions'][:6]) or 'see CHANGELOG.md'}. Each release has a changelog entry and a case study on my portfolio."),
        ("Tell me about a bug you found in review.", "In a teammate's pull request a limit check used > instead of >=, so a person could save one search too many. An edge test that saves exactly LIMIT + 1 caught it."),
        ("How do you review a pull request?", "I read the description, run its tests in a sandbox, add edge tests, run my 8-rule review tool, then write kind comments: blocker, should or nit, each with why and a suggestion."),
        ("How do you know your tests are good?", "Mutation testing: I change the code on purpose (a flipped comparison, a changed number) and check that a test fails. A survivor showed me a missing test."),
        ("How is the app kept safe?", "Fixed SQL with ? values, escaped HTML, security headers, a wrong-key lockout and 8 security checks in GitHub Actions on every push."),
        ("What would you improve next?", "Move from SQLite to a managed database when there are many writers, and add a review bot that comments the rubric findings on every pull request."),
    ]
    lines = ["# Interview 3 (Level 12 Reviewer): my own app", "", "Drafted from my code by tools/walk.py. I say each answer out loud in my own words.", ""]
    for i, (q, a) in enumerate(QA, 1):
        lines += [f"## {i}. {q}", a, ""]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write("\n".join(lines))
    return f, QA


if __name__ == "__main__":
    f, QA = write()
    print(open("project/INTERVIEW3.md", encoding="utf-8").read())
