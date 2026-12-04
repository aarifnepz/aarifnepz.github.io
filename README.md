# aarifnepz.github.io

Personal site of Mahammad Aarif Ansari, system and network administrator. Live at **https://aarifnepz.github.io/**.

Plain HTML, CSS and a little JavaScript. No build step, no framework, no cookies, no analytics, and nothing loaded from other servers (it uses the visitor's own monospace font). GitHub Pages serves the files as they are.

## Preview locally

```bash
python3 -m http.server 8417
```

Then open http://localhost:8417/. Use a server rather than opening the file directly, because the pages link their assets with absolute paths (`/assets/site.css`), which the 404 page needs.

## Files

| File | What it is |
|---|---|
| `index.html` | The home page: status, experience, skills, guides, infrastructure work, side projects, education, contact |
| `privacy.html` | Privacy note (no cookies, no tracking, GitHub Pages hosting) |
| `404.html` | Page GitHub Pages shows for any missing address |
| `assets/site.css` | All styles. Colors are tokens at the top; dark is the default, light and system are the other themes |
| `assets/site.js` | Theme toggle, mobile menu, header state, back-to-top, the path on the 404 page |
| `icon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-*.png`, `site.webmanifest` | Icons |
| `og.png` | 1200 x 630 share image for LinkedIn and other link previews |
| `robots.txt`, `sitemap.xml` | For search engines |
| `.nojekyll` | Tells GitHub Pages to skip Jekyll and serve the files as they are |

## Changing things

- **Content**: edit `index.html`. Each section starts with a decorative command line (`~ $ ...`) that screen readers skip, followed by a real heading.
- **The inline theme script**: every page's `<head>` has a one-line script that applies the saved theme before the page paints. The Content Security Policy allows it by its SHA-256 hash. If you change that script, update the hash in all three pages:

  ```bash
  sed -n 's/^<script>\(try{var t=localStorage.*\)<\/script>$/\1/p' index.html | tr -d '\n' | openssl dgst -sha256 -binary | base64
  ```

- **Dates**: update `lastmod` in `sitemap.xml` and the "Last updated" date in `privacy.html` when those pages change.

The AD Hybrid Lab course stays at https://aarifnepz.github.io/ad-hybrid-lab-tutorial/ (its own repository). Don't add a folder named `ad-hybrid-lab-tutorial` here, or it will hide the course.
