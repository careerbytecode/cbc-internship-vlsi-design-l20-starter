"""Portfolio audit (Level 9 Pro): checks every page in docs/ like a reviewer, a search engine and a screen reader would.
8 rules: lang on <html>, one <title>, a meta description, a viewport, exactly one <h1>, alt text on every image, every
internal link works, and the page stays under the 30 KB budget with no scripts. Usage: python tools/audit.py [folder]"""
import os
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUDGET = 30 * 1024
RULES = ("lang", "title", "description", "viewport", "one h1", "img alt", "links work", "budget, no scripts")


class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.lang = False; self.titles = 0; self.desc = False; self.vp = False; self.h1 = 0; self.noalt = 0; self.links = []; self.scripts = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html" and a.get("lang"):
            self.lang = True
        elif tag == "title":
            self.titles += 1
        elif tag == "meta" and a.get("name") == "description" and a.get("content"):
            self.desc = True
        elif tag == "meta" and a.get("name") == "viewport":
            self.vp = True
        elif tag == "h1":
            self.h1 += 1
        elif tag == "img" and not a.get("alt"):
            self.noalt += 1
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "script":
            self.scripts += 1


def internal(href):
    return not href.startswith(("http://", "https://", "mailto:", "#"))


def check(path, folder):
    """[(rule, ok)] for one page (path relative to folder)."""
    full = os.path.join(folder, path); src = open(full, encoding="utf-8").read()
    p = Page(); p.feed(src)
    here = os.path.dirname(full)
    broken = [h for h in p.links if internal(h) and not os.path.exists(os.path.normpath(os.path.join(here, h.split("#")[0])))]
    return [("lang", p.lang), ("title", p.titles == 1), ("description", p.desc), ("viewport", p.vp), ("one h1", p.h1 == 1),
            ("img alt", p.noalt == 0), ("links work", not broken), ("budget, no scripts", len(src.encode()) <= BUDGET and p.scripts == 0)]


def audit(folder=os.path.join(ROOT, "docs")):
    """{page: [(rule, ok)]} for every .html page."""
    out = {}
    for d, dirs, names in os.walk(folder):
        dirs.sort()
        for n in sorted(names):
            if n.endswith(".html"):
                rel = os.path.relpath(os.path.join(d, n), folder).replace(os.sep, "/")
                out[rel] = check(rel, folder)
    return out


if __name__ == "__main__":
    res = audit(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs"))
    good = 0
    for page, rows in res.items():
        bad = [r for r, ok in rows if not ok]
        good += not bad
        print(("OK   " if not bad else "FIX  ") + page + ("" if not bad else ": " + ", ".join(bad)))
    print(f"audit: {good} of {len(res)} pages pass all {len(RULES)} rules")
    sys.exit(0 if good == len(res) else 1)
