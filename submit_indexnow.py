#!/usr/bin/env python3
"""Submit all canonical sitemap URLs for snipava.luopeike.com to IndexNow (Bing + partner engines)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
DEFAULT_ORIGIN = "https://snipava.luopeike.com"
INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
KEY_PATTERN = re.compile(r"^[0-9a-f]{32}\.txt$")


def find_key_file() -> tuple[str, Path]:
    public_dir = ROOT / "public"
    matches = sorted(p for p in public_dir.iterdir() if p.is_file() and KEY_PATTERN.match(p.name))
    if len(matches) != 1:
        raise SystemExit(f"Expected exactly 1 32-hex-char IndexNow key file in {public_dir}, found {len(matches)}")
    path = matches[0]
    key = path.read_text(encoding="utf-8").strip()
    if key != path.stem:
        raise SystemExit(f"IndexNow key file content does not match filename: {path.name}")
    return key, path


def fetch_text(url: str, timeout: int = 20) -> tuple[int, str]:
    req = Request(url, headers={"User-Agent": "Snipava-IndexNow/1.0"})
    with urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.read().decode("utf-8")


def parse_sitemap_urls(xml_text: str) -> list[str]:
    root = ET.fromstring(xml_text)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [el.text.strip() for el in root.findall("sm:url/sm:loc", ns) if el.text and el.text.strip()]
    if not urls:
        raise SystemExit("No URLs found in sitemap.xml")
    return urls


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origin", default=DEFAULT_ORIGIN, help="Production HTTPS origin")
    parser.add_argument("--dry-run", action="store_true", help="Verify key and URLs without calling IndexNow")
    args = parser.parse_args()

    origin = args.origin.rstrip("/")
    host = urlsplit(origin).hostname
    if not host:
        raise SystemExit(f"Invalid origin: {origin}")

    key, _ = find_key_file()
    key_url = f"{origin}/{key}.txt"
    sitemap_url = f"{origin}/sitemap.xml"

    status, live_key = fetch_text(key_url)
    if status != 200 or live_key.strip() != key:
        raise SystemExit(f"Live key verification failed at {key_url}: HTTP {status}, body={live_key!r}")
    print(f"[ok] Verified live IndexNow key at {key_url}")

    sm_status, sm_xml = fetch_text(sitemap_url)
    if sm_status != 200:
        raise SystemExit(f"Failed to fetch {sitemap_url}: HTTP {sm_status}")
    urls = parse_sitemap_urls(sm_xml)
    print(f"[ok] Loaded {len(urls)} canonical URLs from {sitemap_url}")

    payload = {
        "host": host,
        "key": key,
        "keyLocation": key_url,
        "urlList": urls,
    }
    if args.dry_run:
        print(json.dumps(payload, indent=2))
        return

    req = Request(
        INDEXNOW_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "Snipava-IndexNow/1.0",
        },
        method="POST",
    )
    try:
        with urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8", errors="replace").strip()
            print(f"[ok] IndexNow accepted {len(urls)} URLs: HTTP {resp.status} {body}")
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        sys.exit(f"IndexNow submission failed: HTTP {exc.code}: {body}")
    except URLError as exc:
        sys.exit(f"IndexNow network error: {exc}")


if __name__ == "__main__":
    main()
