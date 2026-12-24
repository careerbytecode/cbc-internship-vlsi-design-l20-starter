"""Level 16 Expert: tools for the Expert badge. bugs() lists 6 real bugs that slip into apps like yours; hunt() copies your
repo into a sandbox (review/expert/), plants the bugs of your set and runs YOUR tests there, one bug at a time, to see which
bugs your tests catch; health() runs every check you built in Levels 8 to 15 at once. Plain Python. CareerByteCode Team."""
import json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
SANDBOX = os.path.join(ROOT, "review", "expert")
# (id, file, the good code, the buggy code, what goes wrong, which test catches it in tests/test_expert.py)
BUGS = [("B1", "app/check.py", 'not (f["min"] <= v <= f["max"])', 'not (f["min"] < v <= f["max"])', "the smallest allowed number is refused", "test_min_is_allowed"),
        ("B2", "app/check.py", 'not (1 <= len(v) <= f.get("max_len", 200))', 'not (1 <= len(v) < f.get("max_len", 200))', "the longest allowed text is refused", "test_max_len_is_allowed"),
        ("B3", "app/auth.py", "if len(h) >= self.n:", "if len(h) > self.n:", "the rate limit lets one extra call through", "test_limit_is_exact"),
        ("B4", "app/auth.py", "if now - t < 60]", "if now - t < 6]", "the rate limit forgets calls after 6 seconds, not 60", "test_limit_window_is_a_minute"),
        ("B5", "app/store.py", "ORDER BY id DESC LIMIT ?", "ORDER BY id ASC LIMIT ?", "'recent' shows the oldest answers", "test_recent_is_newest_first"),
        ("B6", "app/check.py", 'raw[name] in ("", None)', "raw[name] is None", "an empty text is accepted instead of 'missing'", "test_empty_is_missing")]


def applicable():
    """The bugs that can happen in YOUR app (B1 needs a number field, B2 a text field)."""
    from app.core import FIELDS
    kinds = {f["type"] for f in FIELDS.values()}
    return [b for b in BUGS if (b[0] != "B1" or kinds & {"int", "float"}) and (b[0] != "B2" or "str" in kinds)]


def planted(set_no):
    """The 3 bugs planted for your set."""
    a = applicable()
    return [a[(set_no + k * 2) % len(a)] for k in range(3)] if len(a) > 3 else a[:3]


def _copy():
    if os.path.isdir(SANDBOX):
        shutil.rmtree(SANDBOX)
    skip = shutil.ignore_patterns("review", "data", "out", "dist", "deploy_area", ".git", "__pycache__", "*.pyc", "*.db", "mentee", "day-*")
    shutil.copytree(ROOT, SANDBOX, ignore=skip)


def _plant(bug, fix=False):
    _id, f, good, bad, *_ = bug
    p = os.path.join(SANDBOX, f); s = open(p, encoding="utf-8").read()
    a, b = (bad, good) if fix else (good, bad)
    assert a in s, (bug[0], "code not found: your file differs from the Level 3 version")
    open(p, "w", encoding="utf-8").write(s.replace(a, b, 1))


def run_tests(folder):
    """(passed, ran, [failing test names]) of every test in a folder copy of your repo."""
    r = subprocess.run([sys.executable, "-W", "ignore", "-B", "-m", "unittest", "discover", "-s", "tests"], cwd=folder, capture_output=True, text=True)
    o = r.stdout + r.stderr
    ran = int((re.search(r"Ran (\d+) test", o) or [0, 0])[1]); bad = sum(int(x) for x in re.findall(r"(?:failures|errors)=(\d+)", o))
    return ran - bad, ran, sorted(set(re.findall(r"^(?:FAIL|ERROR): (\w+)", o, re.M)))


def hunt(set_no):
    """[(bug, caught?, failing tests)] with each planted bug alone in a fresh sandbox."""
    out = []
    for bug in planted(set_no):
        _copy(); _plant(bug)
        ok, ran, fails = run_tests(SANDBOX)
        out.append((bug, ok < ran, fails))
    return out


def fixed(set_no):
    """Plant all 3, then fix them (what you do after the hunt). Returns the sandbox test result."""
    _copy()
    for bug in planted(set_no):
        _plant(bug)
    broken = run_tests(SANDBOX)
    for bug in planted(set_no):
        _plant(bug, fix=True)
    return broken, run_tests(SANDBOX)


def health():
    """[(check, ok, detail)] for every check you built in Levels 8 to 15."""
    from tools.lint import lint
    from tools.secret_scan import scan
    from tools.sec_check import headers, xss
    from tools.contract import check
    from tools.threats import rows
    out = []
    files, problems = lint(); out.append(("lint (Level 8)", not problems, f"{len(files) if isinstance(files, (list, tuple)) else files} files, {len(problems)} problems"))
    found = scan(); out.append(("secret scan (Level 8)", not found, f"{len(found)} secrets"))
    h, nostore = headers(); out.append(("security headers (Level 11)", all(h.values()) and nostore, f"{sum(h.values())} of {len(h)} headers"))
    n, live, esc = xss(); out.append(("escaped output (Level 11)", live == 0, f"{n} payloads, {live} live"))
    c = check(); out.append(("API contract (Level 13)", not c["missing"] and not c["extra"], f"{c['routes']} routes, drift {len(c['missing']) + len(c['extra'])}"))
    rs = rows(); out.append(("threat model covers every route (Level 11)", all(r[4] for r in rs), f"{len(rs)} routes"))
    ok, ran, fails = run_tests(ROOT); out.append(("every test (Levels 5 to 16)", ok == ran and ran > 0, f"{ok} of {ran}"))
    return out


def releases():
    """[(version, title)] from CHANGELOG.md, oldest first."""
    s = open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read() if os.path.exists(os.path.join(ROOT, "CHANGELOG.md")) else ""
    return list(reversed(re.findall(r"^## v([0-9.]+) \(([^)]*)\)", s, re.M)))
