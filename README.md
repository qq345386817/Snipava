# Snipava website

This repository builds the Snipava homepage, help, and privacy policy for the 11 app locales. The default English (US) pages are at `/`, `/help/`, and `/privacy/`. Other languages use a prefix such as `/zh-Hant/help/`. The language picker preserves the current page. Arabic pages use right-to-left layout. The site follows system light, dark, and increased-contrast appearances and responds live while a page is open, including dual-theme `<picture>` product screenshots.

## Architecture

- `build.py` — zero-dependency Python 3.9+ static builder (concatenates `assets/styles/*.css` → `dist/assets/site.css` and `assets/scripts/*.js` → `dist/assets/site.js`, generates all 33 localized pages, `sitemap.xml`, `robots.txt`, and `404.html`).
- `templates/` — modular HTML renderers (`icons.py`, `layout.py`, `home.py`, `help.py`, `privacy.py`).
- `content/locales.json` & `content/copy.json` — 11-locale manifest and full localized copy (including embedded 3-mode interactive sandbox data).
- `assets/media/` — locally served icons, Open Graph cover, and WebP/JPEG product captures (with light/dark pairs for iPhone, iPad, and Mac edit views).
- `assets/styles/` & `assets/scripts/` — modular CSS design system (8-act homepage, sticky-stage Hero→Try-It flow, floating pill chrome, scroll choreography) and vanilla JS (ARIA platform tabs, 3-mode interactive OCR / privacy review / stitching sandbox). Zero external fonts, CDNs, or analytics scripts.

## Build and preview

Use Python 3.9 or later. The build uses only the Python standard library. The generated `dist/` directory is ignored.

```sh
python3 build.py
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

Optional flags:

- `--origin https://snipava.luopeike.com` — emits canonical links, bidirectional `hreflang`, Open Graph / Twitter Card metadata, and `sitemap.xml`.
- `--support-email cameoshell09@gmail.com` — renders the public support email link on all 11 Help pages.
- `--app-store-url https://apps.apple.com/...` — overrides the default international Snipava listing. To preview a site without download links, pass an empty string.

## Production

Cloudflare Pages builds the `main` branch of `qq345386817/Snipava` from the repository root and serves `dist/` at [snipava.luopeike.com](https://snipava.luopeike.com/).

```sh
python3 build.py --origin https://snipava.luopeike.com --support-email cameoshell09@gmail.com
```

The Cloudflare redirect for `snipava.pages.dev` preserves the requested path and query. The production sitemap is at `https://snipava.luopeike.com/sitemap.xml`.

Google Search Console uses a verification tag (`content/google-verification.txt`) on the production homepage (`/`). Bing Webmaster Tools uses `public/BingSiteAuth.xml`, and IndexNow uses `public/cc8806eb5e90662df492ec5f8d8f8b8f.txt` (both served at the site root). Keep all verification and IndexNow key files in future deployments. After deploying updates to Cloudflare Pages, run `python3 submit_indexnow.py` to notify Bing and IndexNow partner search engines of all 33 canonical URLs.

## Update translations and assets

Update `content/copy.json` with a complete entry for each language (`build.py` asserts exact key parity and non-empty values across all 11 locales). `content/locales.json` should match `Resources/Localization/locales.json` in the Snipava app repository. All assets are served locally; product captures use synthetic sample content. Store screenshot output and local QA scripts live in the app repository's ignored `.local/` directory.
