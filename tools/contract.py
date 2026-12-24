"""Level 13 Architect: the API contract. openapi.json must list every route your app really has, with the app's version.
check() lists the drift; update() fixes it (new routes get a summary to edit). Usage: python tools/contract.py. CareerByteCode Team."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
SPEC = os.path.join(ROOT, "openapi.json")


def real():
    from tools.threats import rows
    return sorted({(m, p) for m, p, _k, _t, _r in rows()})


def spec():
    return json.load(open(SPEC, encoding="utf-8")) if os.path.exists(SPEC) else {"openapi": "3.0.3", "info": {"title": "my app", "version": "0"}, "paths": {}}


def check():
    import app
    s = spec(); listed = sorted((m.upper(), p) for p, ops in s["paths"].items() for m in ops)
    r = real()
    return {"missing": [x for x in r if x not in listed], "extra": [x for x in listed if x not in r],
            "version": (s["info"].get("version"), app.VERSION), "routes": len(r)}


def update():
    import app
    s = spec(); c = check()
    for m, p in c["missing"]:
        s["paths"].setdefault(p, {})[m.lower()] = {"summary": "TODO: say what this route does", "security": []}
    for m, p in c["extra"]:
        s["paths"][p].pop(m.lower(), None)
        if not s["paths"][p]:
            s["paths"].pop(p)
    s["info"]["version"] = app.VERSION
    json.dump(s, open(SPEC, "w", encoding="utf-8"), indent=1, sort_keys=True)
    return check()


if __name__ == "__main__":
    print(check())
