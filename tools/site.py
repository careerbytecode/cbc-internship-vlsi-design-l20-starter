"""Portfolio site generator (Level 9 Pro): builds your portfolio website in docs/ (GitHub Pages serves that folder) from
site/portfolio.json and your CHANGELOG.md. Plain Python, no framework, no JavaScript: fast, private and easy to read.
Pages: index, about, resume, 404 and one case study per release (projects/v1-0.html ...), plus style.css, sitemap.xml,
robots.txt and a share image. Every text is escaped. Usage: python tools/site.py"""
import html
import json
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs")
E = html.escape


def releases(root=ROOT):
    """[(version, level title, [lines])] from CHANGELOG.md, oldest first."""
    text = open(os.path.join(root, "CHANGELOG.md"), encoding="utf-8").read()
    out = []
    for m in re.finditer(r"^## v([0-9.]+)(?: \(([^)]*)\))?\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        lines = [l[2:].strip() for l in m.group(3).splitlines() if l.startswith("- ")]
        out.append((m.group(1), m.group(2) or "Level 3 Maker", lines))
    return list(reversed(out))


def profile(root=ROOT):
    return json.load(open(os.path.join(root, "site", "portfolio.json"), encoding="utf-8"))


def slug(ver):
    return "v" + ver.replace(".", "-")


def page(P, path, title, desc, body):
    depth = path.count("/")
    up = "../" * depth
    url = P["base_url"].rstrip("/") + "/" + ("" if path == "index.html" else path)
    nav = "".join(f'<a href="{up}{h}">{E(t)}</a>' for h, t in (("index.html", "Home"), ("about.html", "About"), ("resume.html", "Resume")))
    return (f'<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{E(title)}</title>\n<meta name="description" content="{E(desc)}">\n<link rel="canonical" href="{E(url)}">\n'
            f'<meta property="og:title" content="{E(title)}">\n<meta property="og:description" content="{E(desc)}">\n'
            f'<meta property="og:image" content="{E(P["base_url"].rstrip("/") + "/og.svg")}">\n<link rel="stylesheet" href="{up}style.css">\n</head>\n'
            f'<body>\n<header><nav>{nav}</nav></header>\n<main>\n{body}\n</main>\n'
            f'<footer><p>{E(P["name"])} · {E(P["headline"])} · <a href="mailto:{E(P["email"])}">Email me</a> · No tracking, no cookies.</p></footer>\n</body>\n</html>\n')


CSS = ("body{margin:0;font-family:system-ui,sans-serif;line-height:1.6;color:#1f2937;background:#fff}header,main,footer{max-width:760px;margin:auto;padding:16px}"
       "nav a{margin-right:16px;color:%s;font-weight:600}h1{color:%s}a{color:%s}.card{border:1px solid #e5e7eb;border-radius:12px;padding:16px;margin:12px 0}"
       "footer{color:#6b7280;font-size:14px}@media(max-width:480px){h1{font-size:26px}}\n")


def build(root=ROOT, out=None):
    """Writes the site. Returns the list of page paths (relative to docs/)."""
    out = out or os.path.join(root, "docs")
    P = profile(root); R = releases(root)
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(os.path.join(out, "projects"))
    pages = {}
    cards = "".join(f'<div class="card"><h2><a href="projects/{slug(v)}.html">v{E(v)}: {E(t)}</a></h2><p>{E(L[0] if L else "")}</p></div>' for v, t, L in R)
    pages["index.html"] = (f'{P["name"]}: {P["headline"]}', f'{P["headline"]}. {len(R)} releases of {P["project"]}, each with proof.',
                           f'<h1>{E(P["name"])}</h1>\n<p>{E(P["headline"])}</p>\n<p>{E(P["summary"])}</p>\n<h2>{E(P["project"])}: {len(R)} releases</h2>\n{cards}')
    pages["about.html"] = (f'About {P["name"]}', f'Who {P["name"]} is and how they work.',
                           f'<h1>About me</h1>\n<p>{E(P["about"])}</p>\n<p>Find me on <a href="{E(P["github"])}">GitHub</a> and <a href="{E(P["bytespace"])}">ByteSpace</a>.</p>')
    skills = "".join(f"<li>{E(s)}</li>" for s in P["skills"])
    proj = "".join(f"<li>v{E(v)} ({E(t)}): {E(L[0] if L else '')}</li>" for v, t, L in R)
    pages["resume.html"] = (f'{P["name"]}: resume', f'Skills and projects of {P["name"]}.',
                            f'<h1>Resume</h1>\n<h2>Skills</h2>\n<ul>{skills}</ul>\n<h2>Projects</h2>\n<ul>{proj}</ul>\n<p><a href="resume.txt">Plain-text resume</a></p>')
    pages["404.html"] = ("Page not found", "This page does not exist.", '<h1>Page not found</h1>\n<p><a href="index.html">Go to the home page</a></p>')
    for v, t, L in R:
        items = "".join(f"<li>{E(x)}</li>" for x in L)
        pages[f"projects/{slug(v)}.html"] = (f'v{v}: {t} - {P["project"]}', f'Case study: what v{v} of {P["project"]} added and how it was proven.',
                                             f'<h1>v{E(v)}: {E(t)}</h1>\n<h2>The problem</h2>\n<p>{E(P["problem"])}</p>\n<h2>What I built</h2>\n<ul>{items}</ul>\n'
                                             f'<h2>Proof</h2>\n<p>Every release passed its own checks before it shipped (see the repo: tests, CHANGELOG and the day scripts).</p>\n'
                                             f'<h2>What I learned</h2>\n<p>{E(t)}: one level, one new way of working.</p>\n<p><a href="../index.html">All releases</a></p>')
    for path, (title, desc, body) in pages.items():
        open(os.path.join(out, path), "w", encoding="utf-8").write(page(P, path, title, desc, body))
    open(os.path.join(out, "style.css"), "w").write(CSS % (P["color"], P["color"], P["color"]))
    base = P["base_url"].rstrip("/")
    urls = [base + "/" + ("" if p == "index.html" else p) for p in sorted(pages) if p != "404.html"]
    open(os.path.join(out, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                                      + "".join(f"  <url><loc>{E(u)}</loc></url>\n" for u in urls) + "</urlset>\n")
    open(os.path.join(out, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")
    open(os.path.join(out, "og.svg"), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630"><rect width="1200" height="630" fill="{E(P["color"])}"/>'
                                                 f'<text x="60" y="300" font-size="64" fill="#fff" font-family="sans-serif">{E(P["name"])}</text>'
                                                 f'<text x="60" y="380" font-size="36" fill="#fff" font-family="sans-serif">{E(P["headline"])}</text></svg>\n')
    open(os.path.join(out, "resume.txt"), "w").write(f'{P["name"]}\n{P["headline"]}\n{P["email"]}\n\nSKILLS\n' + "".join(f"- {s}\n" for s in P["skills"])
                                                     + "\nPROJECTS\n" + "".join(f"- v{v} ({t}): {L[0] if L else ''}\n" for v, t, L in R))
    open(os.path.join(out, ".nojekyll"), "w").write("")
    return sorted(pages)


if __name__ == "__main__":
    ps = build()
    print(f"site: {len(ps)} pages in docs/ ({', '.join(ps[:4])} ...)")
