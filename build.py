#!/usr/bin/env python3
"""Build the site in every language.

Reads the page templates in src/ and the text for each language in
src/i18n/<lang>.json, then writes:

  index.html, privacy.html            English (the default, at /)
  <lang>/index.html, <lang>/privacy.html  every other language
  404.html                            one page; site.js switches its language
  sitemap.xml                         with hreflang links between languages

Run it after changing anything in src/ or assets/:  python3 build.py
Only the Python standard library is needed.
"""
import base64
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "src"
SITE = "https://aarifnepz.github.io"
COURSE = SITE + "/ad-hybrid-lab-tutorial/"
LANGS = ["en", "ne", "tr", "de", "hi", "bho"]  # menu order; the first one is served at /
PAGES = ["index.html", "privacy.html"]
LASTMOD = "2026-12-15"

# Applies the saved color theme before the page paints. The Content Security
# Policy allows this one inline script by its hash, computed below.
THEME_SCRIPT = ('try{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")'
                'document.documentElement.dataset.theme=t}catch(e){}')
THEME_HASH = base64.b64encode(hashlib.sha256(THEME_SCRIPT.encode()).digest()).decode()
CSP = ("default-src 'none'; script-src 'self' 'sha256-%s'; style-src 'self'; img-src 'self'; "
       "manifest-src 'self'; base-uri 'none'; form-action 'none'" % THEME_HASH)


def asset(path):
    """The file's address plus a hash of its content, so browsers never pair a new page with an old cached file."""
    return f"/{path}?v={hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:8]}"


def flatten(obj, prefix=""):
    out = {}
    for key, value in obj.items():
        name = prefix + key
        if isinstance(value, dict):
            out.update(flatten(value, name + "."))
        else:
            out[name] = value
    return out


def load(lang):
    path = SRC / "i18n" / (lang + ".json")
    strings = flatten(json.loads(path.read_text(encoding="utf-8")))
    for key, value in strings.items():
        if '"' in value:
            sys.exit(f"{path.name}: {key} contains a double quote; use ' inside HTML or typographic quotes")
        if "\u2014" in value:  # em-dash
            sys.exit(f"{path.name}: {key} contains an em-dash")
    return strings


def base(lang):
    return "/" if lang == LANGS[0] else f"/{lang}/"


def page_path(lang, page):
    return base(lang) + ("" if page == "index.html" else page)


def render(template, values, where):
    missing = []

    def sub(match):
        key = match.group(1)
        if key not in values:
            missing.append(key)
            return match.group(0)
        return values[key]

    out = re.sub(r"\{\{\s*([@\w.]+)\s*\}\}", sub, template)
    if missing:
        sys.exit(f"{where}: missing text for {sorted(set(missing))}")
    return out


def main():
    text = {lang: load(lang) for lang in LANGS}

    # every language must have exactly the keys English has
    ref = set(text["en"])
    for lang in LANGS[1:]:
        extra, lacking = set(text[lang]) - ref, ref - set(text[lang])
        if extra or lacking:
            sys.exit(f"{lang}.json: missing {sorted(lacking)} extra {sorted(extra)}")

    for page in PAGES:
        template = (SRC / page).read_text(encoding="utf-8")
        for lang in LANGS:
            t = text[lang]
            alternates = "\n".join(
                f'<link rel="alternate" hreflang="{l}" href="{SITE}{page_path(l, page)}">' for l in LANGS
            ) + f'\n<link rel="alternate" hreflang="x-default" href="{SITE}{page_path(LANGS[0], page)}">'
            og_alt = "\n".join(
                f'<meta property="og:locale:alternate" content="{text[l]["meta.og_locale"]}">'
                for l in LANGS if l != lang
            )
            menu = "\n".join(
                '        <li><a href="{href}" hreflang="{l}" lang="{l}"{cur}>{name}</a></li>'.format(
                    href=page_path(l, page), l=l, name=text[l]["meta.name"],
                    cur=' aria-current="page"' if l == lang else "")
                for l in LANGS
            )
            footer_langs = " <span class=\"dim\">·</span> ".join(
                (f'<a href="{page_path(l, page)}" hreflang="{l}" lang="{l}"'
                 + (' aria-current="page"' if l == lang else "") + f'>{text[l]["meta.name"]}</a>')
                for l in LANGS
            )
            values = dict(t)
            values.update({
                "@lang": lang,
                "@base": base(lang),
                "@url": SITE + page_path(lang, page),
                "@alternates": alternates,
                "@og_locale_alt": og_alt,
                "@og_image": f"{SITE}{base(lang)}og.png",
                "@csp": CSP,
                "@css": asset("assets/site.css"),
                "@js": asset("assets/site.js"),
                "@theme_script": THEME_SCRIPT,
                "@langmenu": menu,
                "@footer_langs": footer_langs,
                "@lang_code": lang.upper(),
                "@course_url": COURSE + t["meta.course_path"],
            })
            html = render(template, values, f"{page} ({lang})")
            out = ROOT / page_path(lang, page).lstrip("/")
            if out.name == "" or page_path(lang, page).endswith("/"):
                out = out / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(html, encoding="utf-8")
            print("wrote", out.relative_to(ROOT))

    # 404: one file for the whole site. English text in the page, every
    # language's text in a JSON block that site.js applies by URL prefix.
    nf = {}
    for lang in LANGS:
        t = text[lang]
        nf[lang] = {
            # text, applied to [data-nf] elements and the theme button
            "title": t["nf.title"], "h1": t["nf.h1"], "p": t["nf.p"],
            "home_label": t["nf.home_label"], "course_label": t["nf.course_label"],
            "privacy_label": t["foot.privacy"], "skip": t["ui.skip"],
            "theme_dark": t["ui.theme_dark"], "theme_light": t["ui.theme_light"],
            "theme_aria": t["ui.theme_aria"],
            # links, applied to [data-nf-href] elements
            "home": base(lang), "course": COURSE + t["meta.course_path"], "privacy": base(lang) + "privacy.html",
        }
    values = dict(text["en"])
    values.update({
        "@csp": CSP,
        "@css": asset("assets/site.css"),
        "@js": asset("assets/site.js"),
        "@theme_script": THEME_SCRIPT,
        "@course_url": COURSE,
        # raw JSON inside <script type="application/json">: only "</" needs care
        "@nf_json": json.dumps(nf, ensure_ascii=False).replace("</", "<\\/"),
    })
    (ROOT / "404.html").write_text(render((SRC / "404.html").read_text(encoding="utf-8"), values, "404.html"),
                                   encoding="utf-8")
    print("wrote 404.html")

    # sitemap with hreflang alternates
    rows = []
    for page in PAGES:
        links = "".join(
            f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{page_path(l, page)}"/>' for l in LANGS
        ) + f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{page_path(LANGS[0], page)}"/>'
        for lang in LANGS:
            rows.append(f"  <url>\n    <loc>{SITE}{page_path(lang, page)}</loc>\n    <lastmod>{LASTMOD}</lastmod>{links}\n  </url>")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(rows) + "\n</urlset>\n", encoding="utf-8")
    print("wrote sitemap.xml")


if __name__ == "__main__":
    main()
