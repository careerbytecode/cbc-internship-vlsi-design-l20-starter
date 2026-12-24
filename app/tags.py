"""Tags store (pull request 1 by Vikram): save tags for any item in data/tags.json."""
import json, os
PATH = "data/tags.json"
LIMIT = 10


def _load():
    if not os.path.exists(PATH):
        return {}
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def _save(d):
    os.makedirs(os.path.dirname(PATH) or ".", exist_ok=True)
    tmp = PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, sort_keys=True)
    os.replace(tmp, PATH)


def norm(tag):
    return str(tag).strip().lower().replace(" ", "-")[:30]


# API (pull request 2 by Arjun): add_tag, tags_of, remove_tag and find.
def add_tag(item, tag):
    t = norm(tag)
    if not t:
        raise ValueError("empty tag")
    d = _load()
    tags = d.setdefault(str(item), [])
    if t not in tags:
        if len(tags) >= LIMIT:
            raise ValueError("at most 10 tags")
        tags.append(t)
    _save(d)
    return sorted(tags)


def tags_of(item):
    return sorted(_load().get(str(item), []))


def remove_tag(item, tag):
    d = _load()
    try:
        d[str(item)].remove(norm(tag))
    except (KeyError, ValueError):
        pass
    _save(d)
    return sorted(d.get(str(item), []))


def find(tag):
    t = norm(tag)
    return sorted(k for k, v in _load().items() if t in v)
