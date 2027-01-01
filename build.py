#!/usr/bin/env python3
"""Build the same three pages at stable URLs for all supported locales."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit

from templates import (
    render_help,
    render_home,
    render_not_found,
    render_page,
    render_privacy,
    route,
)

ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / "content/locales.json").read_text(encoding="utf-8"))
DEFAULT = MANIFEST["default"]
PAGES = ("home", "help", "privacy")
PRODUCTION_ORIGIN = "https://snipava.luopeike.com"


def _concat_parts(directory: Path, suffix: str) -> str:
    files = sorted(p for p in directory.glob(f"*{suffix}") if p.is_file())
    if not files:
        raise FileNotFoundError(f"No *{suffix} files found in {directory}")
    chunks = [f"/* === {p.name} === */\n{p.read_text(encoding='utf-8').rstrip()}\n" for p in files]
    return "\n".join(chunks)


def _copy_assets(output: Path) -> None:
    assets_out = output / "assets"
    if assets_out.exists():
        shutil.rmtree(assets_out)
    assets_out.mkdir(parents=True, exist_ok=True)

    shutil.copytree(ROOT / "assets/media", assets_out / "media")
    for directory, suffix in (("styles", ".css"), ("scripts", ".js")):
        (assets_out / f"site{suffix}").write_text(
            _concat_parts(ROOT / "assets" / directory, suffix), encoding="utf-8"
        )


def _validate_https_url(value: str, label: str, parser: argparse.ArgumentParser) -> str:
    if not value:
        return ""
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname:
        parser.error(f"{label} must be an HTTPS URL")
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origin", default="", help="Production HTTPS origin for canonical URLs and sitemap")
    parser.add_argument("--support-email", default="", help="Public support address shown on Help pages")
    parser.add_argument("--app-store-url", default="https://apps.apple.com/app/snipava/id6834860559", help="App Store URL for download buttons (empty disables)")
    args = parser.parse_args()

    if args.support_email and not re.fullmatch(
        r"[A-Za-z0-9._+%-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", args.support_email
    ):
        parser.error("--support-email must be an email address")

    origin = args.origin.removesuffix("/")
    parsed = urlsplit(origin)
    if origin and (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.netloc != parsed.hostname
        or parsed.path
        or parsed.query
        or parsed.fragment
    ):
        parser.error("--origin must be an HTTPS origin")

    app_store_url = _validate_https_url(args.app_store_url.strip(), "--app-store-url", parser)

    translations = json.loads((ROOT / "content/copy.json").read_text(encoding="utf-8"))
    languages = MANIFEST["languages"]
    assert set(translations) == {item["id"] for item in languages}, "Locale mismatch"
    default_keys = set(translations[DEFAULT].keys())

    verification_token = ""
    verification_file = ROOT / "content/google-verification.txt"
    if verification_file.is_file():
        verification_token = verification_file.read_text(encoding="utf-8").strip()

    release_file = ROOT / "content/release.json"
    release_meta = json.loads(release_file.read_text(encoding="utf-8")) if release_file.is_file() else {}
    android_release = release_meta.get("android") if isinstance(release_meta, dict) else None
    cf_beacon_token = (
        str((release_meta.get("analytics") or {}).get("cloudflareBeaconToken") or "").strip()
        if isinstance(release_meta, dict) and origin == PRODUCTION_ORIGIN
        else ""
    )

    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    public = ROOT / "public"
    if public.is_dir():
        shutil.copytree(public, output, dirs_exist_ok=True)
    _copy_assets(output)

    # Stage Android APK directly if <= 25 MiB (Cloudflare Pages file cap),
    # otherwise emit dist/_redirects to the verified release artifact URL.
    if isinstance(android_release, dict) and android_release.get("apk") and android_release.get("artifactURL"):
        max_pages_file_bytes = 25 * 1024 * 1024
        apk_bytes = int(android_release.get("bytes", 0))
        apk_path = str(android_release["apk"])
        latest_alias = str(android_release.get("latestAlias") or "")
        artifact_url = str(android_release["artifactURL"])
        local_apk = ROOT.parent / ".local/release" / Path(apk_path).name

        if 0 < apk_bytes <= max_pages_file_bytes and local_apk.is_file():
            dl_dir = output / "downloads"
            dl_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(local_apk, dl_dir / Path(apk_path).name)
            headers_text = (
                "/downloads/*.apk\n"
                "  Content-Type: application/vnd.android.package-archive\n"
                f'  Content-Disposition: attachment; filename="{Path(apk_path).name}"\n'
                "  Cache-Control: public, max-age=3600\n"
            )
            (output / "_headers").write_text(headers_text, encoding="utf-8")
        else:
            redirects = [f"{apk_path} {artifact_url} 302"]
            if latest_alias:
                redirects.append(f"{latest_alias} {artifact_url} 302")
            (output / "_redirects").write_text("\n".join(redirects) + "\n", encoding="utf-8")

    urls: list[str] = []
    for language in languages:
        locale = language["id"]
        copy = translations[locale]
        assert set(copy.keys()) == default_keys and all(
            isinstance(v, str) and v.strip() for v in copy.values()
        ), f"Incomplete copy for {locale}"

        for page in PAGES:
            if page == "home":
                body_html = render_home(
                    locale=locale,
                    default_locale=DEFAULT,
                    copy=copy,
                    app_store_url=app_store_url,
                    android_release=android_release,
                )
            elif page == "help":
                body_html = render_help(
                    locale=locale,
                    default_locale=DEFAULT,
                    copy=copy,
                    support_email=args.support_email,
                    android_release=android_release,
                )
            else:
                body_html = render_privacy(copy=copy)

            page_token = (
                verification_token
                if page == "home" and locale == DEFAULT and origin == PRODUCTION_ORIGIN
                else ""
            )
            html = render_page(
                language=language,
                languages=languages,
                default_locale=DEFAULT,
                copy=copy,
                page=page,
                origin=origin,
                app_store_url=app_store_url,
                android_release=android_release,
                cf_beacon_token=cf_beacon_token,
                verification_token=page_token,
                body_html=body_html,
            )

            path = route(locale, page, DEFAULT)
            folder = output / path.lstrip("/")
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "index.html").write_text(html, encoding="utf-8")
            urls.append(origin + path)

    robot = "User-agent: *\nAllow: /\n"
    sitemap = output / "sitemap.xml"
    if origin:
        robot += f"Sitemap: {origin}/sitemap.xml\n"
        lastmod = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        entries = "".join(f"<url><loc>{escape(url)}</loc><lastmod>{lastmod}</lastmod></url>" for url in urls)
        sitemap.write_text(
            f'<?xml version="1.0" encoding="utf-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{entries}</urlset>\n',
            encoding="utf-8",
        )
    else:
        sitemap.unlink(missing_ok=True)

    (output / "robots.txt").write_text(robot, encoding="utf-8")
    (output / "404.html").write_text(render_not_found(), encoding="utf-8")
    print(f"Built {len(urls)} pages in {output}")


if __name__ == "__main__":
    main()
