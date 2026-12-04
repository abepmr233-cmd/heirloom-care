"""Turns content/*.md into a static website in dist/."""
import html
import re
import shutil
from urllib.parse import urlparse

import markdown

from common import CONTENT, ROOT, load, read_article

cfg = load("config.json")
BASE = cfg["base_url"].rstrip("/")
PREFIX = urlparse(BASE).path
DIST = ROOT / "dist"
e = html.escape


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def page(path, title, description, body):
    cats = sorted({t["category"] for t in load("topics.json") if t["category"] in used})
    nav = "".join(f'<a href="{PREFIX}/category/{slugify(c)}/">{e(c)}</a>' for c in cats)
    foot = "".join(f'<a href="{PREFIX}/{s}/">{n}</a>' for s, n in
                   [("about", "About"), ("contact", "Contact"), ("privacy", "Privacy"), ("disclaimer", "Disclaimer")])
    url = f"{BASE}/{path}/" if path else f"{BASE}/"
    out = DIST / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(description)}">
<link rel="canonical" href="{url}"><link rel="stylesheet" href="{PREFIX}/style.css"></head><body>
<header><a class="brand" href="{PREFIX}/">{e(cfg['site_name'])}</a><br><small>{e(cfg['tagline'])}</small><nav>{nav}</nav></header>
<main>{body}</main><footer>{foot}</footer></body></html>""", encoding="utf-8")
    urls.append(url)


def cards(items):
    return "".join(
        f'<a class="card" href="{PREFIX}/{a["slug"]}/"><small>{e(a["category"])}</small>'
        f'<h2>{e(a["title"])}</h2><p>{e(a["description"])}</p></a>' for a in items)


shutil.rmtree(DIST, ignore_errors=True)
shutil.copytree(ROOT / "static", DIST)
articles = sorted((read_article(p) for p in CONTENT.glob("*.md")), key=lambda a: a["date"], reverse=True)
used = {a["category"] for a in articles}
urls = []

page("", cfg["site_name"], cfg["tagline"], cards(articles))
for cat in used:
    page(f"category/{slugify(cat)}", f"{cat} | {cfg['site_name']}", f"{cat} guides",
         f"<h1>{e(cat)}</h1>" + cards([a for a in articles if a["category"] == cat]))
for a in articles:
    figure = ""
    if a.get("image"):
        figure = (f'<figure><img src="{PREFIX}/images/{e(a["image"])}" alt="{e(a["title"])}">'
                  '<figcaption>AI-generated illustration</figcaption></figure>')
    # Raw HTML from drafts is shown as text, never executed.
    text = markdown.markdown(a["body"].replace("<", "&lt;"))
    page(a["slug"], f"{a['title']} | {cfg['site_name']}", a["description"],
         f'<article><h1>{e(a["title"])}</h1><small>{e(a["date"])}</small>{figure}{text}</article>')

email = cfg["contact_email"]
contact = f'<a href="mailto:{e(email)}">{e(email)}</a>' if email else "Our contact address is coming soon."
static_pages = {
    "about": ("About", "<p>We share gentle, practical ways to clean and keep family keepsakes. Articles are drafted with AI assistance and reviewed before publishing. Images marked as illustrations are AI-generated.</p>"),
    "contact": ("Contact", f"<p>{contact}</p>"),
    "privacy": ("Privacy Policy", "<p>This site is hosted on GitHub Pages, which may log visitor IP addresses for security. We do not run our own tracking or collect personal details. If you email us, we use your message only to reply. We will update this page before adding analytics or advertising.</p>"),
    "disclaimer": ("Disclaimer", "<p>Our guides are general information. Test any method on a hidden spot first. For valuable, fragile or possibly hazardous items, consult a professional. You clean your items at your own risk.</p>"),
}
for slug, (title, body) in static_pages.items():
    page(slug, f"{title} | {cfg['site_name']}", title, f"<h1>{title}</h1>{body}")

(DIST / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>", encoding="utf-8")
(DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
print(f"Built {len(articles)} article(s)")
