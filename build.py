"""Build the Story Shelf website, in every language the app has: the product page and the documentation.

    python build.py
    ONLY=en python build.py      # rebuild only these languages (comma-separated)

English is at the root (/, /docs/...), every other language under its code (/de/, /de/docs/...). The
languages and their writing direction come from the app's app/locales/*.json.

Translations kept here:
    i18n/ui.json                 short texts of the site (menu, footer, documentation index), per language
    i18n/home/<lang>.html        the product page (home.html is the English one)
    i18n/docs/<lang>/<doc>.md    the administrator documentation (the English source is the app's docs/)
A page without a translation is shown in English, with a note.

The member help pages are taken from the app itself, in each language, so they stay the same as what members
see. Run the demo first (in the app's folder):

    DEV_MODE=1 DATA_DIR=./sitedata python tools/demo_data.py --help-states
    DEV_MODE=1 DEMO_BOT=ShelfBot DATA_DIR=./sitedata YOTO_CLIENT_ID=demo YOTO_UPLOAD_ORIGIN=https://upload.example.com \
      TG_WEB_API_ID=1 TG_WEB_API_HASH=demo uvicorn app.main:app --port 8766

Only documentation for using and running a library is published; installing, development and translating
stay with the code. Links to code files become plain text.
"""
import html
import json
import os
import re
import shutil
from pathlib import Path

import httpx
import markdown

HERE = Path(__file__).parent
APP = Path(os.environ.get("APP_DIR", HERE.parent / "audio-library"))
DEMO = os.environ.get("DEMO", "http://127.0.0.1:8766")
SITE = "https://about.storyshelf.download"
I18N = HERE / "i18n"

ADMIN_DOCS = ["admin-guide", "telegram", "configuration", "security", "operations"]
HELP = ["start", "yoto", "cards", "labels", "podcasts", "offline", "problems"]   # not "roles": staff-only, per library
DOC_SHOTS = {"admin.png": "doc-admin.webp", "admin-books.png": "doc-admin-books.webp",
             "admin-upload.png": "doc-admin-upload.webp", "admin-import.png": "doc-admin-import.webp"}


def languages() -> list[dict]:
    out = [{"code": "en", "name": "English", "dir": "ltr"}]
    for p in sorted((APP / "app" / "locales").glob("*.json")):
        if re.fullmatch(r"[a-z]{2,3}", p.stem):
            d = json.loads(p.read_text(encoding="utf-8"))
            out.append({"code": p.stem, "name": d.get("_language", p.stem), "dir": d.get("_direction", "ltr")})
    return out


LANGS = languages()
UI = json.loads((I18N / "ui.json").read_text(encoding="utf-8"))
APP_TR = {lg["code"]: (json.loads((APP / "app" / "locales" / f"{lg['code']}.json").read_text(encoding="utf-8"))
                       if lg["code"] != "en" else {}) for lg in LANGS}


def t(lang: str, key: str) -> str:
    return UI.get(lang, {}).get(key) or UI["en"][key]


def app_t(lang: str, text: str) -> str:
    return APP_TR.get(lang, {}).get(text) or text


def help_title(lang: str, key: str) -> str:
    return app_t(lang, UI["en"][f"help_{key}"])


def prefix(lang: str) -> str:
    """The path of a language's pages from the site root."""
    return "" if lang == "en" else f"{lang}/"


def out_dir(lang: str) -> Path:
    return HERE / prefix(lang)


BUILDING: set[str] = set()      # languages this run builds: they get every page


def has_page(code: str, path: str) -> bool:
    return code in BUILDING or (HERE / prefix(code) / path).is_file()


def page(lang: str, title: str, body: str, depth: int, path: str, current: str = "", desc: str = "") -> str:
    """path: the page's path inside a language ("index.html", "docs/telegram.html")."""
    root = "../" * (depth + (0 if lang == "en" else 1))           # to the site root (shared files)
    home = "../" * depth                                           # to this language's home
    lg = next(x for x in LANGS if x["code"] == lang)
    nav = [(t(lang, "nav_features"), f"{home}index.html#features", "features", True),
           (t(lang, "nav_how"), f"{home}index.html#how", "how", True),
           (t(lang, "nav_docs"), f"{home}docs/index.html", "docs", False)]
    links = "".join(f'<a href="{h}"{" class=opt" if opt else ""}{" aria-current=page" if k == current else ""}>{x}</a>'
                    for x, h, k, opt in nav)
    def there(code):   # this page in that language, or its documentation index when it has no such page yet
        return path if has_page(code, path) else ("docs/index.html" if path.startswith("docs/") else "index.html")
    switch = "".join(f'<li><a href="{root}{prefix(o["code"])}{there(o["code"])}" hreflang="{o["code"]}" lang="{o["code"]}"'
                     f'{" aria-current=true" if o["code"] == lang else ""}>{html.escape(o["name"])}</a></li>' for o in LANGS)
    alternates = "".join(f'<link rel="alternate" hreflang="{o["code"]}" href="{SITE}/{prefix(o["code"])}{path}">\n'
                         for o in LANGS if has_page(o["code"], path)) + f'<link rel="alternate" hreflang="x-default" href="{SITE}/{path}">\n'
    full = "Story Shelf" if title == "Story Shelf" else f"{title} · Story Shelf"
    desc = html.escape(desc or t(lang, "desc"))
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{lg['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full)}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{html.escape(full)}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}/img/library.webp">
<meta name="theme-color" content="#e8604c">
<link rel="canonical" href="{SITE}/{prefix(lang)}{path}">
{alternates}<link rel="icon" href="{root}img/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}img/icon-192.png">
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
<a class="skip" href="#main">{t(lang, "skip")}</a>
<header class="top"><div class="wrap">
  <a class="brand" href="{home}index.html"><img src="{root}img/icon.svg" alt="" width="34" height="34"> Story Shelf</a>
  <nav aria-label="{t(lang, 'nav_label')}">{links}</nav>
  <details class="lang"><summary aria-label="{t(lang, 'language')}"><span aria-hidden="true">🌐</span> <span class="lang-name">{html.escape(lg['name'])}</span><span class="lang-code" aria-hidden="true">{lang.upper()}</span></summary>
    <ul>{switch}</ul></details>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap">
  <span>{t(lang, "footer_1")}</span>
  <span>{t(lang, "footer_2")}</span>
</div></footer>
</body>
</html>
"""


def sidebar(lang: str, current: str) -> str:
    def li(href, text, key):
        return f'<li><a href="{href}"{" aria-current=page" if key == current else ""}>{text}</a></li>'
    members = "".join(li(f"help-{k}.html", help_title(lang, k), f"help-{k}") for k in HELP)
    admins = "".join(li(f"{k}.html", t(lang, f"doc_{k}"), k) for k in ADMIN_DOCS)
    return (f'<aside aria-label="{t(lang, "nav_docs")}"><ul>{li("index.html", t(lang, "overview"), "index")}</ul>'
            f'<h4>{t(lang, "for_members")}</h4><ul>{members}</ul><h4>{t(lang, "for_admins")}</h4><ul>{admins}</ul></aside>')


def doc_page(lang: str, key: str, title: str, inner: str, desc: str) -> str:
    body = f'<div class="wrap docs">{sidebar(lang, key)}<article class="doc">{inner}</article></div>'
    return page(lang, title, body, 1, f"docs/{key}.html", "docs", desc)


def fix_links(h: str) -> str:
    def one(m: re.Match) -> str:
        attrs, text = m.group(1), m.group(2)
        hm = re.search(r'href="([^"]*)"', attrs)
        href = hm.group(1) if hm else ""
        if not hm or href.startswith(("http://", "https://", "mailto:", "#")):
            return m.group(0)
        name, _, frag = href.partition("#")
        stem = name.removesuffix(".md")
        if name.endswith(".md") and "/" not in name and stem in ADMIN_DOCS:
            return f'<a href="{stem}.html{"#" + frag if frag else ""}">{text}</a>'
        return text                                   # code files and docs that stay with the code
    return re.sub(r"<a ([^>]*)>(.*?)</a>", one, h, flags=re.S)


def headings(text: str) -> list[tuple[int, int, str]]:
    """(line number, level, title) of every markdown heading outside code blocks."""
    out, fence = [], False
    for i, line in enumerate(text.split("\n")):
        if line.lstrip().startswith("```"):
            fence = not fence
        elif not fence and (m := re.match(r"(#{1,6})\s+(.*?)\s*$", line)):
            out.append((i, len(m.group(1)), m.group(2)))
    return out


def english_ids(text: str, english: str, name: str) -> str:
    """Give a translation's headings the anchors of the English ones, in order, so links like
    admin-guide.md#duplicates work in every language."""
    mine, theirs = headings(text), headings(english)
    if [lv for _, lv, _ in mine] != [lv for _, lv, _ in theirs]:
        raise SystemExit(f"{name}: headings differ from English ({len(mine)} vs {len(theirs)})")
    lines = text.split("\n")
    for (i, lv, title), (_, _, en) in zip(mine, theirs):
        if "{#" not in title:
            lines[i] = f"{'#' * lv} {title} {{#{slug(re.sub(r'[`*]', '', en), '-')}}}"
    return "\n".join(lines)


def build_admin_docs(lang: str):
    md = markdown.Markdown(extensions=["toc", "tables", "fenced_code", "sane_lists", "attr_list"],
                           extension_configs={"toc": {"permalink": "#", "permalink_class": "anchor", "toc_depth": "2-3",
                                                      "slugify": slug}})
    for key in ADMIN_DOCS:
        own = I18N / "docs" / lang / f"{key}.md"
        translated = lang == "en" or own.is_file()
        text = (own if lang != "en" and own.is_file() else APP / "docs" / f"{key}.md").read_text(encoding="utf-8")
        if lang != "en" and own.is_file():
            text = english_ids(text, (APP / "docs" / f"{key}.md").read_text(encoding="utf-8"), f"{lang}/{key}")
        for png, webp in DOC_SHOTS.items():
            text = text.replace(f"](screenshots/{png})", f"](../{'../' if lang != 'en' else ''}img/{webp})")
        md.reset()
        h = md.convert(text)
        toc = md.toc
        h = fix_links(h)
        h = re.sub(r'<a class="anchor" href="#[^"]*"[^>]*>#</a>(</h1>)', r"\1", h, count=1)     # no anchor on the title
        nav = (toc.replace('<div class="toc">', f'<nav class="toc" aria-label="{t(lang, "on_this_page")}">', 1)
               .rsplit("</div>", 1)[0] + "</nav>") if toc.count("<li>") > 2 else ""
        note = "" if translated else f'<p class="note" lang="{lang}">{t(lang, "english_only")}</p>'
        h = re.sub(r"(</h1>)", lambda m: m.group(1) + note + nav, h, count=1)
        if not translated:
            h = f'<div lang="en" dir="ltr">{h}</div>'
        h = h.replace("<img ", '<img loading="lazy" ')
        (out_dir(lang) / "docs" / f"{key}.html").write_text(
            doc_page(lang, key, t(lang, f"doc_{key}"), h, t(lang, f"doc_{key}_desc")), encoding="utf-8")


def slug(value: str, separator: str) -> str:
    """Heading anchors that work in every script (python-markdown's default drops non-Latin letters)."""
    s = re.sub(r"[^\w\s-]", "", value.lower(), flags=re.U).strip()
    return re.sub(r"[\s_-]+", separator, s) or "section"


_client = None


def demo() -> httpx.Client:
    global _client
    if _client is None:
        _client = httpx.Client(base_url=DEMO, timeout=20)
        r = _client.get("/login")
        tok = re.search(r'name="csrf" value="([^"]+)"', r.text).group(1)
        _client.post("/login", data={"csrf": tok, "username": "demo", "password": "demo-password-123"})
    return _client


def build_help(lang: str):
    c = demo()
    for key in HELP:
        page_html = c.get(f"/help/{key}", cookies={"lang": lang}).text
        m = re.search(r"<main[^>]*>(.*)</main>", page_html, re.S)
        if not m:
            raise SystemExit(f"help page {key}: no <main> (is the demo running and signed in?)")
        h = re.sub(r'<a class="back"[^>]*>.*?</a>', "", m.group(1), flags=re.S)
        for code, name in set(re.findall(r'src="/static/help/([a-z]+)/([a-z0-9-]+\.webp)"', h)):
            dest = HERE / "img" / "help" / code
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(APP / "app" / "static" / "help" / code / name, dest / name)
        h = h.replace('src="/static/help/', f'src="../{"../" if lang != "en" else ""}img/help/')

        def link(m: re.Match) -> str:
            attrs, text = m.group(1), m.group(2)
            hm = re.search(r'href="([^"]*)"', attrs)
            href = hm.group(1) if hm else ""
            if href.startswith(("http://", "https://")):
                return m.group(0)
            hl = re.fullmatch(r"/help/([a-z]+)(#.*)?", href)
            if hl and hl.group(1) in HELP:
                return f'<a {attrs.replace(href, f"help-{hl.group(1)}.html" + (hl.group(2) or ""))}>{text}</a>'
            return text                                # a page in the app itself
        h = re.sub(r"<a ([^>]*)>(.*?)</a>", link, h, flags=re.S)
        intro = f'<p class="kicker">{t(lang, "for_members")}</p>'
        (out_dir(lang) / "docs" / f"help-{key}.html").write_text(
            doc_page(lang, f"help-{key}", help_title(lang, key), intro + h, app_t(lang, UI["en"][f"help_{key}_desc"])), encoding="utf-8")


def build_index(lang: str):
    def cards(items):
        return "".join(f'<a href="{href}"><strong>{title}</strong><span>{desc}</span></a>' for href, title, desc in items)
    members = [(f"help-{k}.html", help_title(lang, k), app_t(lang, UI["en"][f"help_{k}_desc"])) for k in HELP]
    admins = [(f"{k}.html", t(lang, f"doc_{k}"), t(lang, f"doc_{k}_desc")) for k in ADMIN_DOCS]
    inner = f"""<h1>{t(lang, "nav_docs")}</h1>
<p>{t(lang, "docs_intro")}</p>
<h2>{t(lang, "for_members")}</h2>
<p>{t(lang, "members_intro")}</p>
<div class="doc-cards">{cards(members)}</div>
<h2>{t(lang, "for_admins")}</h2>
<p>{t(lang, "admins_intro")}</p>
<div class="doc-cards">{cards(admins)}</div>"""
    (out_dir(lang) / "docs" / "index.html").write_text(
        doc_page(lang, "index", t(lang, "nav_docs"), inner, t(lang, "docs_desc")), encoding="utf-8")


def build_home(lang: str):
    src = HERE / "home.html" if lang == "en" else I18N / "home" / f"{lang}.html"
    body = src.read_text(encoding="utf-8") if src.is_file() else (HERE / "home.html").read_text(encoding="utf-8")
    if lang != "en":
        body = body.replace('src="img/', 'src="../img/')
    (out_dir(lang) / "index.html").write_text(page(lang, "Story Shelf", body, 0, "index.html"), encoding="utf-8")


if __name__ == "__main__":
    shutil.copyfile(APP / "app" / "static" / "icon.svg", HERE / "img" / "icon.svg")
    shutil.copyfile(APP / "app" / "static" / "icon-192.png", HERE / "img" / "icon-192.png")
    only = [c for c in os.environ.get("ONLY", "").split(",") if c]    # e.g. ONLY=en: rebuild just these languages
    BUILDING.update(lg["code"] for lg in LANGS if not only or lg["code"] in only)
    for lg in [lg for lg in LANGS if lg["code"] in BUILDING]:
        (out_dir(lg["code"]) / "docs").mkdir(parents=True, exist_ok=True)
        build_home(lg["code"])
        build_index(lg["code"])
        build_admin_docs(lg["code"])
        build_help(lg["code"])
    done = {lg["code"]: [k for k in ADMIN_DOCS if lg["code"] == "en" or (I18N / "docs" / lg["code"] / f"{k}.md").is_file()]
            for lg in LANGS}
    print("built", len(BUILDING), "languages;", "admin docs translated:",
          ", ".join(f"{c} {len(v)}/{len(ADMIN_DOCS)}" for c, v in done.items()))
