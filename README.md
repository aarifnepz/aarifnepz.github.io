# aarifnepz.github.io

Personal site of Mahammad Aarif Ansari, system and network administrator. Live at **https://aarifnepz.github.io/**.

Plain HTML, CSS and a little JavaScript, in six languages: English, Türkçe, Deutsch, नेपाली, हिन्दी and भोजपुरी. No framework, no cookies, no analytics, and nothing loaded from other servers (it uses the visitor's own monospace font, plus their system's Devanagari font for Nepali, Hindi and Bhojpuri). GitHub Pages serves the files as they are.

## How the languages work

The pages are written once, as templates, and `build.py` fills them in for each language:

```
src/index.html, src/privacy.html, src/404.html   templates with {{key}} placeholders
src/i18n/en.json, tr.json, de.json, ne.json, hi.json, bho.json   the text for each language
```

After changing anything in `src/` or `assets/`, rebuild and commit the generated pages too (the pages link `site.css` and `site.js` with a `?v=` hash of their content, so browsers pick up changes right away):

```bash
python3 build.py
```

It writes `index.html` and `privacy.html` (English, at `/`), the same two pages under `tr/`, `de/`, `ne/`, `hi/` and `bho/`, one `404.html` for the whole site, and `sitemap.xml` with the links between languages. It stops with a message if a language is missing a key that English has, if a text contains a double quote (use `'` inside HTML), or if it contains an em-dash.

Don't edit the generated `.html` files by hand: the next build overwrites them.

- **Adding a language**: copy `src/i18n/en.json`, translate it, and add its code to `LANGS` in `build.py`. Then make its share image (below).
- **The 404 page** is a single file because GitHub Pages serves `/404.html` for every missing address. Its text for every language sits in a JSON block in the page, and `assets/site.js` picks the language from the start of the address (`/tr/...` shows Turkish).
- **Technical terms stay in English** in Nepali, Hindi and Bhojpuri: Windows, server, network and AD/DC words (servers, firewalls, backup, domain controller, Group Policy and so on), job titles, the skills list and the course's stage list are written in English, inside the Devanagari text.
- **Bhojpuri is Theth Bhojpuri** (बा, के, आ, खाली, खातिर, कइनी), not Hindi-style Bhojpuri.
- **Gender-neutral wording**: Hindi first-person verbs and German job titles change with gender. The Hindi text uses noun phrases instead of first-person verbs, and the German page keeps the official English job titles.
- **Share images** (`og.png` and `<lang>/og.png`) were rendered from each language's `og` text with the `sharp` image library. They are not rebuilt by `build.py`.

## Preview locally

```bash
python3 -m http.server 8417
```

Then open http://localhost:8417/. Use a server rather than opening the files directly, because the pages link their assets with absolute paths (`/assets/site.css`). This simple server shows its own error page for missing addresses; GitHub Pages shows `404.html`.

## Files

| File | What it is |
|---|---|
| `src/` | Page templates and the text for each language (the source) |
| `build.py` | Builds every language from `src/` |
| `index.html`, `privacy.html`, `<lang>/` | Generated pages |
| `404.html` | Generated, one page for all languages |
| `assets/site.css` | All styles. Colors are tokens at the top, used the way a shell uses them (green prompt and ok, blue paths, cyan links, yellow dates and numbers, red errors); dark is the default, light is the other theme |
| `assets/site.js` | 404 language, theme toggle, mobile menu, language menu, header state, back-to-top |
| `icon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-*.png`, `site.webmanifest` | Icons |
| `og.png`, `<lang>/og.png` | 1200 x 630 share images for LinkedIn and other link previews |
| `robots.txt`, `sitemap.xml` | For search engines (`sitemap.xml` is generated) |
| `.nojekyll` | Tells GitHub Pages to skip Jekyll and serve the files as they are |

## Other things to know

- **The inline theme script**: every page's `<head>` has a one-line script that applies the saved theme before the page paints. The Content Security Policy allows it by its SHA-256 hash, which `build.py` computes from `THEME_SCRIPT`. Change the script there, never in a page.
- **Dates**: update `LASTMOD` in `build.py` and the privacy page's date (`priv.date` in each language file) when the content changes.
- The AD Hybrid Lab course stays at https://aarifnepz.github.io/ad-hybrid-lab-tutorial/ (its own repository). The Turkish and German pages link to its `tr/` and `de/` versions. Don't add a folder named `ad-hybrid-lab-tutorial` here, or it will hide the course.
