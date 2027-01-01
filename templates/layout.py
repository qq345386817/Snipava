"""Shared HTML shell, floating pill chrome, dual-theme picture helper, and 404 page."""

from __future__ import annotations

from html import escape
import json
from typing import Any

from .icons import icon


def route(locale: str, page: str, default: str = "en-US") -> str:
    parts = ([locale] if locale != default else []) + ([page] if page != "home" else [])
    return "/" + "/".join(parts) + ("/" if parts else "")


def picture(
    light_base: str,
    alt: str,
    width: int,
    height: int,
    *,
    dark_base: str | None = None,
    eager: bool = False,
    img_class: str = "",
) -> str:
    """Render responsive dual-theme WebP/JPEG <picture> with explicit dimensions (CLS = 0)."""
    sources: list[str] = []
    if dark_base:
        sources.append(
            f'<source srcset="/assets/media/{dark_base}.webp" '
            f'media="(prefers-color-scheme: dark)" type="image/webp">'
        )
        sources.append(
            f'<source srcset="/assets/media/{light_base}.webp" '
            f'media="(prefers-color-scheme: light)" type="image/webp">'
        )
        sources.append(
            f'<source srcset="/assets/media/{dark_base}.jpg" '
            f'media="(prefers-color-scheme: dark)">'
        )
    else:
        sources.append(
            f'<source srcset="/assets/media/{light_base}.webp" type="image/webp">'
        )
    loading = "eager" if eager else "lazy"
    cls_attr = f' class="{img_class}"' if img_class else ""
    img = (
        f'<img{cls_attr} src="/assets/media/{light_base}.jpg" '
        f'width="{width}" height="{height}" '
        f'alt="{escape(alt)}" loading="{loading}" decoding="async">'
    )
    return f"<picture>{''.join(sources)}{img}</picture>"


def render_page(
    *,
    language: dict[str, Any],
    languages: list[dict[str, Any]],
    default_locale: str,
    copy: dict[str, str],
    page: str,
    origin: str,
    app_store_url: str,
    android_release: dict[str, Any] | None = None,
    cf_beacon_token: str = "",
    verification_token: str,
    body_html: str,
) -> str:
    locale = language["id"]
    direction = language["direction"]
    t = lambda key: escape(copy[key])

    title_keys = {"home": "title", "help": "help_title", "privacy": "privacy_title"}
    intro_keys = {"home": "intro", "help": "help_intro", "privacy": "privacy_intro"}
    page_title = t(title_keys[page])
    page_desc = t(intro_keys[page])

    home_url = route(locale, "home", default_locale)
    help_url = route(locale, "help", default_locale)
    privacy_url = route(locale, "privacy", default_locale)
    here = route(locale, page, default_locale)
    current = ' aria-current="page"'

    if page == "home":
        nav_items = [
            ("#try", t("nav_try"), "", "try"),
            ("#features", t("nav_features"), "", "features"),
            ("#platforms", t("nav_platforms"), "", "platforms"),
            (help_url, t("nav_help"), "", ""),
            (privacy_url, t("nav_privacy"), "", ""),
        ]
    else:
        nav_items = [
            (home_url, t("nav_home"), "", ""),
            (f"{home_url}#try", t("nav_try"), "", ""),
            (help_url, t("nav_help"), current if page == "help" else "", ""),
            (privacy_url, t("nav_privacy"), current if page == "privacy" else "", ""),
        ]

    nav_links = "".join(
        f'<a href="{href}"{curr}'
        f'{f" data-nav-section={chr(34)}{sec}{chr(34)}" if sec else ""}>{label}</a>'
        for href, label, curr, sec in nav_items
    )

    footer_nav = "".join(
        f'<a href="{route(locale, key, default_locale)}"{current if page == key else ""}>{t(lbl)}</a>'
        for key, lbl in (("home", "nav_home"), ("help", "nav_help"), ("privacy", "nav_privacy"))
    )

    lang_options = "".join(
        f'<li><a href="{route(item["id"], page, default_locale)}" '
        f'lang="{item["id"]}" dir="{item["direction"]}" hreflang="{item["id"]}"'
        f'{current if item["id"] == locale else ""}>{escape(item["name"])}</a></li>'
        for item in languages
    )

    footer_langs = "".join(
        f'<a href="{route(item["id"], page, default_locale)}" '
        f'lang="{item["id"]}" dir="{item["direction"]}" hreflang="{item["id"]}"'
        f'{current if item["id"] == locale else ""}>{escape(item["name"])}</a>'
        for item in languages
    )

    if app_store_url:
        header_cta = (
            f'<a class="button primary button-sm" href="{escape(app_store_url)}" '
            f'target="_blank" rel="noopener noreferrer">{t("cta_store")}</a>'
        )
    else:
        try_href = "#try" if page == "home" else f"{home_url}#try"
        header_cta = f'<a class="button primary button-sm" href="{try_href}">{t("cta_try")}</a>'

    head_meta: list[str] = []
    if origin:
        alternates = "".join(
            f'<link rel="alternate" hreflang="{item["id"]}" href="{origin}{route(item["id"], page, default_locale)}">'
            for item in languages
        )
        alternates += (
            f'<link rel="alternate" hreflang="x-default" '
            f'href="{origin}{route(default_locale, page, default_locale)}">'
        )
        head_meta.append(f'<link rel="canonical" href="{origin}{here}">')
        head_meta.append(alternates)
        head_meta.extend(
            [
                '<meta property="og:type" content="website">',
                '<meta property="og:site_name" content="Snipava">',
                f'<meta property="og:title" content="{page_title} | Snipava">',
                f'<meta property="og:description" content="{page_desc}">',
                f'<meta property="og:url" content="{origin}{here}">',
                f'<meta property="og:image" content="{origin}/assets/media/og-cover.jpg">',
                '<meta property="og:image:width" content="1200">',
                '<meta property="og:image:height" content="630">',
                '<meta name="twitter:card" content="summary_large_image">',
                f'<meta name="twitter:title" content="{page_title} | Snipava">',
                f'<meta name="twitter:description" content="{page_desc}">',
                f'<meta name="twitter:image" content="{origin}/assets/media/og-cover.jpg">',
            ]
        )
        head_meta.append(_structured_data(
            locale=locale,
            default_locale=default_locale,
            page=page,
            origin=origin,
            here=here,
            app_store_url=app_store_url,
            android_release=android_release,
            copy=copy,
            page_title_raw=copy[title_keys[page]],
            page_desc_raw=copy[intro_keys[page]],
        ))

    if verification_token:
        head_meta.append(
            f'<meta name="google-site-verification" content="{escape(verification_token)}">'
        )

    meta_block = "\n".join(head_meta)
    beacon_html = (
        f'\n<script defer src="https://static.cloudflareinsights.com/beacon.min.js" '
        f'data-cf-beacon=\'{{"token": "{escape(cf_beacon_token)}"}}\'></script>'
        if cf_beacon_token
        else ""
    )

    return f"""<!doctype html>
<html lang="{locale}" dir="{direction}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#F7F7FC" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#14131C" media="(prefers-color-scheme: dark)">
<meta name="description" content="{page_desc}">
<title>{page_title} | Snipava</title>
<link rel="icon" type="image/png" href="/assets/media/favicon-64.png">
<link rel="apple-touch-icon" href="/assets/media/apple-touch-icon.png">
{meta_block}
<script>document.documentElement.classList.add('js');</script>
<link rel="stylesheet" href="/assets/site.css">
<script src="/assets/site.js" defer></script>
</head>
<body class="body-{page}">
<svg class="liquid-glass-defs" width="0" height="0" aria-hidden="true" focusable="false">
  <defs>
    <filter id="snipava-liquid-glass" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
      <feImage result="lensMap" preserveAspectRatio="none" href="data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100' preserveAspectRatio='none'%3E%3Cdefs%3E%3ClinearGradient id='gx' x1='0' y1='0' x2='1' y2='0'%3E%3Cstop offset='0%25' stop-color='%23f08080'/%3E%3Cstop offset='14%25' stop-color='%23808080'/%3E%3Cstop offset='86%25' stop-color='%23808080'/%3E%3Cstop offset='100%25' stop-color='%23108080'/%3E%3C/linearGradient%3E%3ClinearGradient id='gy' x1='0' y1='0' x2='0' y2='1'%3E%3Cstop offset='0%25' stop-color='%2380f080'/%3E%3Cstop offset='20%25' stop-color='%23808080'/%3E%3Cstop offset='80%25' stop-color='%23808080'/%3E%3Cstop offset='100%25' stop-color='%23801080'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='100' height='100' fill='%23808080'/%3E%3Crect width='100' height='100' fill='url(%23gx)' style='mix-blend-mode:screen;opacity:.5'/%3E%3Crect width='100' height='100' fill='url(%23gy)' style='mix-blend-mode:overlay;opacity:.65'/%3E%3C/svg%3E"/>
      <feDisplacementMap in="SourceGraphic" in2="lensMap" scale="10" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
  </defs>
</svg>
<a class="skip" href="#main">{t("skip")}</a>
<header class="site-header" data-header>
  <div class="header-bar">
    <a class="brand" href="{home_url}">
      <img src="/assets/media/icon-128.png" width="28" height="28" alt="" aria-hidden="true">
      <span>Snipava</span>
    </a>
    <nav class="site-nav" aria-label="Snipava">{nav_links}</nav>
    <div class="header-actions">
      <details class="language">
        <summary aria-label="{t("language")}">
          {icon("globe", size=16)}
          <span class="lang-name">{escape(language["name"])}</span>
          {icon("chevron", size=14, cls="lang-chevron")}
        </summary>
        <ul>{lang_options}</ul>
      </details>
      <div class="header-cta">{header_cta}</div>
      <details class="mobile-menu">
        <summary aria-label="{t("menu_label")}">{icon("menu", size=18)}</summary>
        <div class="mobile-sheet">
          <nav class="mobile-nav" aria-label="Snipava">{nav_links}</nav>
          <div class="mobile-cta">{header_cta}</div>
        </div>
      </details>
    </div>
  </div>
</header>
<main class="page page-{page}" id="main">{body_html}</main>
<footer class="site-footer">
  <div class="frame footer-inner">
    <div class="footer-top">
      <a class="brand" href="{home_url}">
        <img src="/assets/media/icon-128.png" width="24" height="24" alt="" aria-hidden="true">
        <span>Snipava</span>
      </a>
      <nav class="footer-nav" aria-label="Snipava">{footer_nav}</nav>
    </div>
    <div class="footer-langs" aria-label="{t("language")}">{footer_langs}</div>
    <p class="footer-note">{t("footer_note")}</p>
  </div>
</footer>
<button type="button" class="to-top" data-to-top aria-label="{t("back_to_top")}" hidden>
  <svg class="to-top-ring" viewBox="0 0 44 44" aria-hidden="true">
    <circle class="ring-track" cx="22" cy="22" r="18"/>
    <circle class="ring-fill" cx="22" cy="22" r="18"/>
  </svg>
  {icon("arrow_up", size=16, cls="to-top-icon")}
</button>{beacon_html}
</body>
</html>
"""


def _structured_data(
    *,
    locale: str,
    default_locale: str,
    page: str,
    origin: str,
    here: str,
    app_store_url: str,
    android_release: dict[str, Any] | None,
    copy: dict[str, str],
    page_title_raw: str,
    page_desc_raw: str,
) -> str:
    canonical = f"{origin}{here}"
    home_canonical = f"{origin}{route(locale, 'home', default_locale)}"
    website = {
        "@type": "WebSite",
        "@id": f"{origin}/#website",
        "name": "Snipava",
        "url": f"{origin}/",
        "inLanguage": locale,
    }
    if page == "home":
        os_list = "macOS 14.0+, iOS 17.0+, iPadOS 17.0+"
        if isinstance(android_release, dict) and android_release.get("apk"):
            os_list += f", Android {android_release.get('minimumOS', '8.0')}+"
        app: dict[str, Any] = {
            "@type": "SoftwareApplication",
            "@id": f"{origin}/#software",
            "name": "Snipava",
            "applicationCategory": "UtilitiesApplication",
            "operatingSystem": os_list,
            "description": page_desc_raw,
            "url": canonical,
            "inLanguage": locale,
            "image": f"{origin}/assets/media/og-cover.jpg",
        }
        downloads: list[str] = []
        if app_store_url:
            downloads.append(app_store_url)
            app["sameAs"] = [app_store_url]
        if isinstance(android_release, dict) and android_release.get("apk"):
            downloads.append(f"{origin}{android_release['apk']}")
            if android_release.get("version"):
                app["softwareVersion"] = str(android_release["version"])
        if len(downloads) == 1:
            app["downloadUrl"] = downloads[0]
        elif len(downloads) > 1:
            app["downloadUrl"] = downloads
        graph: list[dict[str, Any]] = [website, app]
    elif page == "help":
        faq_keys = ("mac", "mobile", "android", "redact", "stitch")
        faq_items = [
            {
                "@type": "Question",
                "name": copy[f"{key}_q"],
                "acceptedAnswer": {"@type": "Answer", "text": copy[f"{key}_a"]},
            }
            for key in faq_keys
        ]
        graph = [
            website,
            {
                "@type": "FAQPage",
                "@id": f"{canonical}#faq",
                "name": f"{page_title_raw} | Snipava",
                "description": page_desc_raw,
                "url": canonical,
                "inLanguage": locale,
                "isPartOf": {"@id": f"{origin}/#website"},
                "mainEntity": faq_items,
            },
        ]
    else:
        graph = [
            website,
            {
                "@type": "WebPage",
                "@id": f"{canonical}#webpage",
                "name": f"{page_title_raw} | Snipava",
                "description": page_desc_raw,
                "url": canonical,
                "inLanguage": locale,
                "isPartOf": {"@id": f"{origin}/#website"},
                "about": {"@id": f"{origin}/#software"},
            },
        ]
    raw_json = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    safe_json = raw_json.replace("</", "<\\/")
    return f'<script type="application/ld+json">{safe_json}</script>'


def render_not_found() -> str:
    return """<!doctype html>
<html lang="en-US" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="robots" content="noindex">
<title>Page not found | Snipava</title>
<link rel="icon" type="image/png" href="/assets/media/favicon-64.png">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body class="body-404">
<main class="frame page-404">
  <a class="brand" href="/">
    <img src="/assets/media/icon-128.png" width="32" height="32" alt="" aria-hidden="true">
    <span>Snipava</span>
  </a>
  <h1>Page not found</h1>
  <p class="lead">The page you requested does not exist at this address.</p>
  <div class="actions">
    <a class="button primary" href="/">Return to Snipava</a>
    <a class="button secondary" href="/help/">Get help</a>
  </div>
  <p class="footer-note" style="margin-top:1.5rem">
    <a href="/zh-Hans/">简体中文</a> · <a href="/zh-Hant/">繁體中文</a> · <a href="/ja/">日本語</a> · <a href="/ko/">한국어</a> · <a href="/es/">Español</a> · <a href="/fr/">Français</a> · <a href="/de/">Deutsch</a> · <a href="/ar/">العربية</a> · <a href="/hi/">हिन्दी</a> · <a href="/ru/">Русский</a>
  </p>
</main>
</body>
</html>
"""
