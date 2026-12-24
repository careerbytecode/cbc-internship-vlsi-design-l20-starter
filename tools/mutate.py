"""Level 12 Reviewer: mutation testing. Makes small wrong copies of a file (a flipped comparison, a changed number, ASC for DESC,
a missing escape, True for False, return 0) and runs the tests on each. A good test suite fails on every one ("caught").
A mutant that survives = a gap in the tests. Usage: python tools/mutate.py app/saved.py. CareerByteCode Team."""
import ast, os, subprocess, sys

FLIP = {ast.GtE: ast.Gt, ast.Gt: ast.GtE, ast.LtE: ast.Lt, ast.Lt: ast.LtE, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}


def _sites(tree):
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare) and type(node.ops[0]) in FLIP:
            out.append(("compare", node))
        elif isinstance(node, ast.Constant) and type(node.value) is int:
            out.append(("number", node))
        elif isinstance(node, ast.Constant) and isinstance(node.value, bool):
            out.append(("bool", node))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and " DESC" in node.value:
            out.append(("order", node))
        elif isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "escape":
            out.append(("escape", node))
        elif isinstance(node, ast.Return) and isinstance(node.value, ast.Attribute):
            out.append(("return", node))
    return out


def mutants(src):
    """Yield (what, line, mutated source) for every site, one change at a time."""
    n = len(_sites(ast.parse(src)))
    for i in range(n):
        tree = ast.parse(src); kind, node = _sites(tree)[i]
        if kind == "compare":
            node.ops[0] = FLIP[type(node.ops[0])]()
        elif kind == "number":
            node.value = node.value + 1
        elif kind == "bool":
            node.value = not node.value
        elif kind == "order":
            node.value = node.value.replace(" DESC", " ASC")
        elif kind == "escape":
            node.func = ast.Name("str", ast.Load())
        elif kind == "return":
            node.value = ast.Constant(0)
        yield kind, node.lineno, ast.unparse(ast.fix_missing_locations(tree)) + "\n"


def _nocache(path):
    import importlib.util
    pyc = importlib.util.cache_from_source(os.path.abspath(path))
    if os.path.exists(pyc):
        os.remove(pyc)


def run(path="app/saved.py", tests="tests.test_saved"):
    orig = open(path, encoding="utf-8").read(); res = []
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        for kind, line, src in mutants(orig):
            open(path, "w", encoding="utf-8").write(src)
            _nocache(path)   # a mutant can have the same size as the original: never let Python reuse the old compiled copy
            r = subprocess.run([sys.executable, "-B", "-W", "ignore", "-m", "unittest", tests], capture_output=True, text=True, env=env)
            res.append((kind, line, r.returncode != 0))
    finally:
        open(path, "w", encoding="utf-8").write(orig); _nocache(path)
    return res


if __name__ == "__main__":
    r = run(*(sys.argv[1:2] or ["app/saved.py"]))
    for kind, line, caught in r:
        print(("caught   " if caught else "SURVIVED ") + f"line {line}: {kind}")
    print(f"{sum(c for _, _, c in r)} of {len(r)} mutants caught")
