"""Build the Story Shelf website: the product page and the documentation.

    python build.py                       # docs from ../audio-library/docs, help pages from a demo server

The member help pages are taken from the app itself, so they stay the same as what members see. Run the demo
first (in the app's folder):

    DEV_MODE=1 DATA_DIR=./sitedata python tools/demo_data.py --help-states
    DEV_MODE=1 DATA_DIR=./sitedata YOTO_CLIENT_ID=demo YOTO_UPLOAD_ORIGIN=https://upload.example.com \
      TG_WEB_API_ID=1 TG_WEB_API_HASH=demo uvicorn app.main:app --port 8766

Only documentation for using and running a library is published; installing, development and translating
stay with the code. Links to code files become plain text.
"""
import html
import os
import re
import shutil
from pathlib import Path

import httpx
import markdown

HERE = Path(__file__).parent
APP = Path(os.environ.get("APP_DIR", HERE.parent / "audio-library"))
DEMO = os.environ.get("DEMO", "http://127.0.0.1:8766")
OUT_DOCS = HERE / "docs"

ADMIN_DOCS = [("admin-guide", "Admin guide", "Members, books, uploads, requests and maintenance."),
              ("telegram", "Telegram setup", "The channel, the bot and how books come in."),
              ("configuration", "Configuration", "Every setting, metadata sources and Yoto."),
              ("security", "Security", "How the library and its members are kept safe."),
              ("operations", "Operations", "Backups, updates and keeping an eye on things.")]
HELP = [("start", "Getting started", "Your children, the app on your phone, favourites and requests."),
        ("yoto", "Putting a book on your Yoto", "From the library to a Yoto card in a few taps."),
        ("cards", "Several books on one card", "A whole series, or a few short stories, on one card."),
        ("problems", "Something is not working", "The most common questions, with what to do.")]
DOC_SHOTS = {"admin.png": "doc-admin.webp", "admin-books.png": "doc-admin-books.webp",
             "admin-upload.png": "doc-admin-upload.webp", "admin-import.png": "doc-admin-import.webp"}

ICON = '<img src="{root}img/icon.svg" alt="" width="34" height="34">'


def page(title: str, body: str, root: str, current: str = "", desc: str = "", wide: bool = False) -> str:
    nav = [("Features", f"{root}index.html#features", "features", True), ("How it works", f"{root}index.html#how", "how", True),
           ("Documentation", f"{root}docs/index.html", "docs", False)]
    links = "".join(f'<a href="{h}"{" class=opt" if opt else ""}{" aria-current=page" if k == current else ""}>{t}</a>'
                    for t, h, k, opt in nav)
    full = "Story Shelf" if title == "Story Shelf" else f"{title} · Story Shelf"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full)}</title>
<meta name="description" content="{html.escape(desc or 'A private audiobook library for a small group of families, made for Yoto.')}">
<meta property="og:title" content="{html.escape(full)}">
<meta property="og:description" content="{html.escape(desc or 'A private audiobook library for a small group of families, made for Yoto.')}">
<meta property="og:image" content="https://storyshelf-app.github.io/img/library.webp">
<meta name="theme-color" content="#e8604c">
<link rel="icon" href="{root}img/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}img/icon-192.png">
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
  <a class="brand" href="{root}index.html">{ICON.format(root=root)} Story Shelf</a>
  <nav aria-label="Site">{links}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap">
  <span>Story Shelf · a private audiobook library for families</span>
  <span>Not affiliated with Yoto or Telegram. Yoto and Telegram are trademarks of their owners.</span>
</div></footer>
</body>
</html>
"""


def sidebar(current: str) -> str:
    def items(lst, prefix):
        return "".join(f'<li><a href="{prefix}{k}.html"{" aria-current=page" if prefix + k == current else ""}>{t}</a></li>'
                       for k, t, _ in lst)
    return (f'<aside aria-label="Documentation"><ul><li><a href="index.html"{" aria-current=page" if current == "index" else ""}>'
            f'Overview</a></li></ul><h4>For members</h4><ul>{items(HELP, "help-")}</ul>'
            f'<h4>For administrators</h4><ul>{items(ADMIN_DOCS, "")}</ul></aside>')


def doc_page(key: str, title: str, inner: str, desc: str) -> str:
    body = f'<div class="wrap docs">{sidebar(key)}<article class="doc">{inner}</article></div>'
    return page(title, body, "../", "docs", desc)


def unwrap(m: re.Match) -> str:
    return m.group(2)


def fix_links(h: str) -> str:
    keep = {k for k, _, _ in ADMIN_DOCS}

    def one(m: re.Match) -> str:
        attrs, text = m.group(1), m.group(2)
        href = re.search(r'href="([^"]*)"', attrs).group(1)
        if href.startswith(("http://", "https://", "mailto:", "#")):
            return m.group(0)
        name, _, frag = href.partition("#")
        stem = name.removesuffix(".md")
        if name.endswith(".md") and "/" not in name and stem in keep:
            return f'<a href="{stem}.html{"#" + frag if frag else ""}">{text}</a>'
        return text                                   # code files and docs that stay with the code
    return re.sub(r'<a ([^>]*)>(.*?)</a>', one, h, flags=re.S)


def build_admin_docs():
    md = markdown.Markdown(extensions=["toc", "tables", "fenced_code", "sane_lists"],
                           extension_configs={"toc": {"permalink": "#", "permalink_class": "anchor", "toc_depth": "2-3"}})
    for key, title, desc in ADMIN_DOCS:
        text = (APP / "docs" / f"{key}.md").read_text(encoding="utf-8")
        for png, webp in DOC_SHOTS.items():
            text = text.replace(f"](screenshots/{png})", f"](../img/{webp})")
        md.reset()
        h = md.convert(text)
        toc = md.toc
        h = fix_links(h)
        h = re.sub(r'<a class="anchor" href="#[^"]*"[^>]*>#</a>(</h1>)', r"\1", h, count=1)    # no anchor on the title
        h = re.sub(r"(</h1>)", lambda m: m.group(1) + (toc.replace('<div class="toc">', '<nav class="toc" aria-label="On this page">', 1)
                   .rsplit("</div>", 1)[0] + "</nav>" if toc.count("<li>") > 2 else ""), h, count=1)
        h = h.replace("<img ", '<img loading="lazy" ')
        (OUT_DOCS / f"{key}.html").write_text(doc_page(key, title, h, desc), encoding="utf-8")


def build_help():
    c = httpx.Client(base_url=DEMO, timeout=20)
    r = c.get("/login")
    tok = re.search(r'name="csrf" value="([^"]+)"', r.text).group(1)
    c.post("/login", data={"csrf": tok, "email": "demo@example.com", "password": "demo-password-123"})
    shots = HERE / "img" / "help"
    shots.mkdir(parents=True, exist_ok=True)
    for key, title, desc in HELP:
        t = c.get(f"/help/{key}", cookies={"lang": "en"}).text
        m = re.search(r"<main[^>]*>(.*)</main>", t, re.S)
        if not m:
            raise SystemExit(f"help page {key}: no <main> (is the demo running and signed in?)")
        h = m.group(1)
        h = re.sub(r'<a class="back"[^>]*>.*?</a>', "", h, flags=re.S)
        for name in set(re.findall(r'src="/static/help/en/([a-z0-9-]+\.webp)"', h)):
            shutil.copyfile(APP / "app" / "static" / "help" / "en" / name, shots / name)
        h = re.sub(r'src="/static/help/en/', 'src="../img/help/', h)

        def link(m: re.Match) -> str:
            attrs, text = m.group(1), m.group(2)
            href = re.search(r'href="([^"]*)"', attrs).group(1)
            if href.startswith(("http://", "https://")):
                return m.group(0)
            hm = re.fullmatch(r"/help/([a-z]+)(#.*)?", href)
            if hm and hm.group(1) in {k for k, _, _ in HELP}:
                return f'<a {attrs.replace(href, f"help-{hm.group(1)}.html" + (hm.group(2) or ""))}>{text}</a>'
            return text                                # a page in the app itself
        h = re.sub(r"<a ([^>]*)>(.*?)</a>", link, h, flags=re.S)
        intro = '<p class="kicker">For members</p>'
        (OUT_DOCS / f"help-{key}.html").write_text(doc_page(f"help-{key}", title, intro + h, desc), encoding="utf-8")


def build_index():
    def cards(lst, prefix):
        return "".join(f'<a href="{prefix}{k}.html"><strong>{t}</strong><span>{d}</span></a>' for k, t, d in lst)
    inner = f"""<h1>Documentation</h1>
<p>Story Shelf is a private library: a small group of families shares audiobooks, and one or two people look after it.
These pages explain how it works for both.</p>
<h2>For members</h2>
<p>The same guides members find under <em>Help</em> in the library.</p>
<div class="doc-cards">{cards(HELP, "help-")}</div>
<h2>For administrators</h2>
<p>Running a library: the Telegram channel, members, books, settings and safety.</p>
<div class="doc-cards">{cards(ADMIN_DOCS, "")}</div>"""
    (OUT_DOCS / "index.html").write_text(doc_page("index", "Documentation", inner, "How Story Shelf works, for members and administrators."), encoding="utf-8")


def build_home():
    body = (HERE / "home.html").read_text(encoding="utf-8")
    (HERE / "index.html").write_text(page("Story Shelf", body, "", ""), encoding="utf-8")


if __name__ == "__main__":
    OUT_DOCS.mkdir(exist_ok=True)
    shutil.copyfile(APP / "app" / "static" / "icon.svg", HERE / "img" / "icon.svg")
    shutil.copyfile(APP / "app" / "static" / "icon-192.png", HERE / "img" / "icon-192.png")
    build_home()
    build_index()
    build_admin_docs()
    build_help()
    print("built:", ", ".join(sorted(p.name for p in OUT_DOCS.glob("*.html"))))
