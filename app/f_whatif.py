"""F7 Try other values (Level 15 Innovator, your own idea): POST /api/whatif with the API key and
{"input": {...}, "field": "name"} answers what your app would say if that ONE field had other values real people used.
Without "field" it ranks every field by how often it changes the answer. "limit" = 3 to 10 values (default 5)."""
import json

from app.check import validate
from app.core import FIELDS
try:
    from app.my_set import SET   # your set (the day scripts write it)
except ImportError:
    SET = 1

METHOD, PATH, NEED_KEY = "POST", "/api/whatif", True


def handle(ctx, query, body):
    from tools.idea import explain, whatif
    try:
        req = json.loads(body or b"null")
    except ValueError:
        return 400, {"error": "the body is not JSON"}, "application/json"
    if not isinstance(req, dict):
        return 400, {"error": "send a JSON object with input and field"}, "application/json"
    clean, errs = validate(req.get("input"), FIELDS)
    if errs:
        return 400, {"error": "bad input", "errors": errs}, "application/json"
    limit = req.get("limit", 5)
    if not isinstance(limit, int) or isinstance(limit, bool) or not 3 <= limit <= 10:
        return 400, {"error": "limit must be a whole number from 3 to 10"}, "application/json"
    field = req.get("field")
    if field is None:
        return 200, {"rank": [{"field": f, "changes": c, "tries": n} for f, c, n in explain(clean, SET, limit)]}, "application/json"
    if not isinstance(field, str) or field not in FIELDS:
        return 400, {"error": f"field must be one of {', '.join(FIELDS)}"}, "application/json"
    base, tries = whatif(clean, field, SET, limit)
    tries = sorted(tries, key=lambda t: not t[2])   # answers that change come first
    return 200, {"field": field, "answer": base, "tries": [{"value": v, "answer": o, "changed": c} for v, o, c in tries]}, "application/json"
