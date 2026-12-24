"""Level 19 Open-source Contributor: your first open-source contribution, step by step (CareerByteCode internships).
A practice open-source project, textkit (a tiny text helper library), lives in oss/textkit/ with its own CONTRIBUTING.md,
issues and a maintainer who reviews your pull request. Your set decides which issue is yours. Every function here makes
the project again when a fresh copy (Colab) does not have it. Plain Python, nothing to install."""
import json, os, re, subprocess, sys

PROJ = "oss/textkit"
LIB = '''"""textkit: tiny text helpers (MIT licence).

Contributions welcome: read CONTRIBUTING.md first.
"""
import re


def slugify(text):
    """Lower case, letters and digits joined by single dashes."""
    s = re.sub(r"[^a-z0-9]", "-", text.lower())
    return s.strip("-")


def word_count(text):
    """How many words are in the text."""
    return len(text.split(" "))


def truncate(text, limit):
    """Cut the text to at most limit characters, ending with ... when it was cut."""
    if len(text) <= limit:
        return text
    return text[:limit] + "..."


def title_case(text):
    """Every word starts with a capital letter."""
    return " ".join(w[:1].upper() + w[1:] for w in text.split(" "))
'''
TESTS = '''import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from textkit import slugify, word_count, truncate, title_case


class TextkitTests(unittest.TestCase):
    def test_slugify_simple(self):
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_slugify_strip(self):
        self.assertEqual(slugify("  Hi! "), "hi")

    def test_word_count_simple(self):
        self.assertEqual(word_count("one two three"), 3)

    def test_word_count_one(self):
        self.assertEqual(word_count("hello"), 1)

    def test_truncate_short(self):
        self.assertEqual(truncate("short", 10), "short")

    def test_truncate_cut_marked(self):
        self.assertTrue(truncate("a long sentence here", 6).endswith("..."))

    def test_title_case(self):
        self.assertEqual(title_case("good first issue"), "Good First Issue")

    def test_title_case_one(self):
        self.assertEqual(title_case("x"), "X")


if __name__ == "__main__":
    unittest.main()
'''
CONTRIBUTING = """# Contributing to textkit

Thank you for helping! Please follow these 6 rules:

1. Ask on the issue before you start, so two people do not fix the same thing.
2. One pull request fixes one issue. Branch name: fix/<issue number>-<one word>.
3. First add a test that fails because of the bug, then fix the code.
4. Style: lines of at most 88 characters, no spaces at the end of a line, every function has a docstring.
5. Commit message: `fix(<function>): <what changed>` in at most 72 characters, then `Closes #<issue>`.
6. Add one line under `## Unreleased` in CHANGELOG.md.

Be kind: see CODE_OF_CONDUCT.md.
"""
CONDUCT = "# Code of conduct\n\nBe kind, assume good intent, no insults, no harassment. Maintainers may remove comments that break this.\n"
CHANGELOG = "# Changelog\n\n## Unreleased\n\n## 1.0.0\n- slugify, word_count, truncate, title_case\n"
LICENSE = "MIT License\n\nCopyright (c) 2025 textkit contributors\n\nPermission is hereby granted, free of charge, to any person obtaining a copy of this software, to deal in it without restriction. THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND.\n"
ISSUES = [
    {"no": 11, "title": "slugify('a  b') gives 'a--b' (double dash)", "labels": ["bug", "good first issue"], "func": "slugify", "taken": False},
    {"no": 12, "title": "word_count counts empty words when there are 2 spaces", "labels": ["bug", "good first issue"], "func": "word_count", "taken": False},
    {"no": 13, "title": "truncate gives a text longer than the limit", "labels": ["bug", "good first issue"], "func": "truncate", "taken": False},
    {"no": 9, "title": "Add a function to count sentences", "labels": ["feature"], "func": "", "taken": False},
    {"no": 7, "title": "Translate the README to Spanish", "labels": ["docs"], "func": "", "taken": True},
    {"no": 4, "title": "Rewrite textkit in Rust", "labels": ["discussion"], "func": "", "taken": False},
]
# [issue no] -> (failing test, buggy line, fixed line, docstring example line, changelog line)
FIX = {
    11: ('    def test_slugify_double_space(self):\n        self.assertEqual(slugify("a  b"), "a-b")   # issue #11\n',
         '    s = re.sub(r"[^a-z0-9]", "-", text.lower())', '    s = re.sub(r"[^a-z0-9]+", "-", text.lower())',
         '    """Lower case, letters and digits joined by single dashes.\n\n    >>> slugify("Good  First Issue!")\n    \'good-first-issue\'\n    """',
         "- slugify: several spaces or signs in a row give one dash (#11)"),
    12: ('    def test_word_count_double_space(self):\n        self.assertEqual(word_count("one  two"), 2)   # issue #12\n',
         '    return len(text.split(" "))', '    return len(text.split())',
         '    """How many words are in the text.\n\n    >>> word_count("one  two   three")\n    3\n    """',
         "- word_count: extra spaces no longer count as words (#12)"),
    13: ('    def test_truncate_within_limit(self):\n        self.assertLessEqual(len(truncate("a long sentence here", 6)), 6)   # issue #13\n',
         '    return text[:limit] + "..."', '    return text[:max(0, limit - 3)] + "..."',
         '    """Cut the text to at most limit characters, ending with ... when it was cut.\n\n    >>> truncate("a long sentence here", 9)\n    \'a long...\'\n    """',
         "- truncate: the result is never longer than the limit (#13)"),
}
DOC_BEFORE = {11: '    """Lower case, letters and digits joined by single dashes."""', 12: '    """How many words are in the text."""',
              13: '    """Cut the text to at most limit characters, ending with ... when it was cut."""'}


def my_issue(s):
    return [11, 12, 13][s % 3]


def ensure(s):
    """Makes oss/textkit again in a fresh copy (Colab): the library, its tests, CONTRIBUTING.md, issues and licence."""
    files = {"textkit/__init__.py": LIB, "tests/test_textkit.py": TESTS, "CONTRIBUTING.md": CONTRIBUTING, "CODE_OF_CONDUCT.md": CONDUCT,
             "CHANGELOG.md": CHANGELOG, "LICENSE": LICENSE, "ISSUES.json": json.dumps(ISSUES, indent=1)}
    for f, body in files.items():
        p = os.path.join(PROJ, f)
        if not os.path.exists(p):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w", encoding="utf-8").write(body)


def run_tests():
    """[passed, ran] of the textkit tests."""
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"], cwd=PROJ, capture_output=True, text=True)
    out = r.stdout + r.stderr
    ran = int(out.split("Ran ")[1].split(" ")[0]) if "Ran " in out else 0
    bad = sum(int(out.split(w)[1].split(")")[0].split(",")[0]) for w in ("failures=", "errors=") if w in out)
    return ran - bad, ran


def edit(path, old, new):
    p = os.path.join(PROJ, path)
    t = open(p, encoding="utf-8").read()
    if old in t:
        open(p, "w", encoding="utf-8").write(t.replace(old, new, 1))
        return True
    return False


def add_test(s):
    """Step 3 of CONTRIBUTING: the test that fails because of the bug (added once)."""
    ensure(s)
    t = FIX[my_issue(s)][0]
    p = os.path.join(PROJ, "tests/test_textkit.py")
    body = open(p, encoding="utf-8").read()
    if t not in body:
        open(p, "w", encoding="utf-8").write(body.replace("\n\nif __name__", "\n" + t + "\n\nif __name__", 1))


def apply_fix(s):
    add_test(s)
    _, bad, good, _, _ = FIX[my_issue(s)]
    edit("textkit/__init__.py", bad, good)


def lint():
    """CONTRIBUTING rule 4: [(file, line, problem)]."""
    out = []
    for f in ("textkit/__init__.py", "tests/test_textkit.py"):
        lines = open(os.path.join(PROJ, f), encoding="utf-8").read().split("\n")
        for i, l in enumerate(lines, 1):
            if len(l) > 88:
                out.append((f, i, "longer than 88 characters"))
            if l != l.rstrip():
                out.append((f, i, "spaces at the end"))
        if f.startswith("textkit"):
            for i, l in enumerate(lines):
                if l.startswith("def ") and not (i + 1 < len(lines) and lines[i + 1].strip().startswith('"""')):
                    out.append((f, i + 1, "no docstring"))
    return out


def commit_message(s):
    no = my_issue(s); func = [i["func"] for i in ISSUES if i["no"] == no][0]
    what = {11: "join signs and spaces with one dash", 12: "ignore extra spaces between words", 13: "keep the result within the limit"}[no]
    return f"fix({func}): {what}", f"Closes #{no}"


def check_commit(subject, footer):
    return [("type(scope): text", bool(re.match(r"^fix\([a-z_]+\): \S", subject))), ("at most 72 characters", len(subject) <= 72),
            ("closes the issue", re.fullmatch(r"Closes #\d+", footer) is not None), ("no full stop at the end", not subject.endswith("."))]


def maintainer_review(s):
    """What the maintainer asks for after reading your pull request (from the files as they are now)."""
    no = my_issue(s); asks = []
    lib = open(os.path.join(PROJ, "textkit/__init__.py"), encoding="utf-8").read()
    if ">>> " not in lib:
        asks.append("Please add a short example to the docstring (>>> ...), so the fix is documented.")
    ch = open(os.path.join(PROJ, "CHANGELOG.md"), encoding="utf-8").read()
    if f"(#{no})" not in ch:
        asks.append("Please add a line under ## Unreleased in CHANGELOG.md (rule 6).")
    return asks


def answer_review(s):
    no = my_issue(s)
    edit("textkit/__init__.py", DOC_BEFORE[no], FIX[no][3])
    edit("CHANGELOG.md", "## Unreleased\n", "## Unreleased\n" + FIX[no][4] + "\n")


def doctest_run():
    r = subprocess.run([sys.executable, "-B", "-m", "doctest", "-v", "textkit/__init__.py"], cwd=PROJ, capture_output=True, text=True)
    m = re.search(r"(\d+) passed", r.stdout); f = re.search(r"(\d+) failed", r.stdout)
    return (int(m.group(1)) if m else 0), (int(f.group(1)) if f else 0)


GOOD_FIRST = [("Has a CONTRIBUTING file", "the project tells you how to help"), ("Issues labelled good first issue", "maintainers want newcomers"),
              ("A commit in the last 30 days", "someone will see your pull request"), ("Maintainers answer issues within a week", "you will not wait for months"),
              ("Tests run in CI", "you can prove your fix works"), ("A licence file (MIT, Apache 2.0, BSD)", "you may use and share the code")]
