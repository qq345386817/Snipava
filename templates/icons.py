"""Inline SVG icon set for Snipava site (zero external dependencies)."""

from __future__ import annotations

_PATHS: dict[str, str] = {
    "viewfinder": (
        '<path d="M4 9V6a2 2 0 0 1 2-2h3"/>'
        '<path d="M15 4h3a2 2 0 0 1 2 2v3"/>'
        '<path d="M20 15v3a2 2 0 0 1-2 2h-3"/>'
        '<path d="M9 20H6a2 2 0 0 1-2-2v-3"/>'
        '<circle cx="12" cy="12" r="2.2"/>'
    ),
    "ocr": (
        '<path d="M5 7V5a1 1 0 0 1 1-1h2"/>'
        '<path d="M16 4h2a1 1 0 0 1 1 1v2"/>'
        '<path d="M19 17v2a1 1 0 0 1-1 1h-2"/>'
        '<path d="M8 20H6a1 1 0 0 1-1-1v-2"/>'
        '<path d="M8 10h8"/><path d="M8 14h5"/>'
    ),
    "shield": (
        '<path d="M12 3 5 6v5.5c0 4.4 2.9 8.1 7 9.5 4.1-1.4 7-5.1 7-9.5V6l-7-3Z"/>'
        '<path d="m9.2 12.2 1.9 1.9 3.8-4"/>'
    ),
    "stitch": (
        '<rect x="5" y="3.5" width="14" height="6.5" rx="1.8"/>'
        '<rect x="5" y="14" width="14" height="6.5" rx="1.8"/>'
        '<path d="M8 12h2"/><path d="M14 12h2"/>'
    ),
    "screenshot": (
        '<rect x="3.5" y="5" width="17" height="14" rx="2.5"/>'
        '<path d="M8 10h8"/><path d="M8 14h4"/>'
    ),
    "pdf": (
        '<path d="M7 3.5h6.5L18.5 8.5V19a1.5 1.5 0 0 1-1.5 1.5H7A1.5 1.5 0 0 1 5.5 19V5A1.5 1.5 0 0 1 7 3.5Z"/>'
        '<path d="M13.5 3.5V8.5h5"/><path d="M9 13h6"/><path d="M9 16.5h4"/>'
    ),
    "photo": (
        '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/>'
        '<circle cx="9" cy="9.5" r="1.4"/>'
        '<path d="m20.5 15.5-4.4-4.4a1.2 1.2 0 0 0-1.7 0L7.5 18"/>'
    ),
    "slides": (
        '<rect x="3.5" y="4.5" width="17" height="12" rx="2"/>'
        '<path d="M9 20h6"/><path d="M12 16.5V20"/>'
    ),
    "chat": (
        '<path d="M5 6.5A2.5 2.5 0 0 1 7.5 4h9A2.5 2.5 0 0 1 19 6.5v6A2.5 2.5 0 0 1 16.5 15H10l-4 3.5V15a2.5 2.5 0 0 1-1-2V6.5Z"/>'
        '<path d="M8.5 8.5h7"/><path d="M8.5 11.5h4.5"/>'
    ),
    "task": (
        '<path d="m12 4 8 4.2-8 4.2-8-4.2L12 4Z"/>'
        '<path d="m4 12.2 8 4.2 8-4.2"/>'
        '<path d="m4 16.2 8 4.2 8-4.2"/>'
    ),
    "recovery": (
        '<path d="M4.5 12a7.5 7.5 0 1 0 2.1-5.2L4.5 9"/>'
        '<path d="M4.5 4.5V9H9"/>'
        '<path d="M12 8v4.2l2.8 1.8"/>'
    ),
    "translate": (
        '<path d="M4.5 6.5h9"/><path d="M9 4.5v2"/>'
        '<path d="M11.5 6.5c-.6 3.2-2.7 6-6 7.8"/>'
        '<path d="M6.8 9.2c1.2 1.8 2.8 3.3 4.8 4.4"/>'
        '<path d="m13 19.5 3.3-8.5 3.2 8.5"/>'
        '<path d="M14.1 16.8h4.3"/>'
    ),
    "video": (
        '<rect x="3.5" y="5" width="17" height="14" rx="2.5"/>'
        '<path d="m10.5 9.5 4.8 2.5-4.8 2.5V9.5Z"/>'
    ),
    "globe": (
        '<circle cx="12" cy="12" r="8.5"/>'
        '<path d="M3.8 12h16.4"/>'
        '<path d="M12 3.5c2.6 2.5 3.8 5.4 3.8 8.5s-1.2 6-3.8 8.5c-2.6-2.5-3.8-5.4-3.8-8.5s1.2-6 3.8-8.5Z"/>'
    ),
    "mac": (
        '<rect x="4" y="5" width="16" height="11" rx="2"/>'
        '<path d="M2.5 18.5h19"/>'
    ),
    "mobile": (
        '<rect x="6.5" y="3.5" width="11" height="17" rx="2.4"/>'
        '<path d="M10.5 17.5h3"/>'
    ),
    "android": (
        '<path d="M5.5 15.5v-1a6.5 6.5 0 0 1 13 0v1a1.5 1.5 0 0 1-1.5 1.5H7a1.5 1.5 0 0 1-1.5-1.5Z"/>'
        '<path d="M8.5 8.8 6.8 6.2"/>'
        '<path d="M15.5 8.8 17.2 6.2"/>'
        '<circle cx="9.6" cy="13.2" r="0.9" fill="currentColor" stroke="none"/>'
        '<circle cx="14.4" cy="13.2" r="0.9" fill="currentColor" stroke="none"/>'
    ),
    "download": (
        '<path d="M12 4.5v10.5"/>'
        '<path d="m7.8 11.2 4.2 4.2 4.2-4.2"/>'
        '<path d="M5 18.5h14"/>'
    ),
    "check": '<path d="m5.5 12.5 4.2 4.2L18.5 7.8"/>',
    "copy": (
        '<rect x="9" y="9" width="10.5" height="10.5" rx="2"/>'
        '<path d="M6.5 15H6a1.5 1.5 0 0 1-1.5-1.5V6A1.5 1.5 0 0 1 6 4.5h7.5A1.5 1.5 0 0 1 15 6v.5"/>'
    ),
    "swap": (
        '<path d="M8 5v14"/><path d="m5 8 3-3 3 3"/>'
        '<path d="M16 19V5"/><path d="m13 16 3 3 3-3"/>'
    ),
    "arrow_up": '<path d="M12 18V6"/><path d="m6.5 11.5 5.5-5.5 5.5 5.5"/>',
    "arrow_right": '<path d="M5 12h14"/><path d="m13.5 6.5 5.5 5.5-5.5 5.5"/>',
    "chevron": '<path d="m6.5 9.5 5.5 5.5 5.5-5.5"/>',
    "menu": '<path d="M4.5 7.5h15"/><path d="M4.5 12h15"/><path d="M4.5 16.5h15"/>',
    "user": (
        '<circle cx="12" cy="9" r="3.2"/>'
        '<path d="M6.2 19a5.8 5.8 0 0 1 11.6 0"/>'
    ),
    "lock": (
        '<rect x="5.5" y="10.5" width="13" height="9" rx="2"/>'
        '<path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>'
    ),
    "eye_off": (
        '<path d="M3.5 12s3.2-5.5 8.5-5.5 8.5 5.5 8.5 5.5-3.2 5.5-8.5 5.5S3.5 12 3.5 12Z"/>'
        '<circle cx="12" cy="12" r="2.2"/>'
    ),
    "grip": (
        '<circle cx="9" cy="6.5" r="1.2" fill="currentColor" stroke="none"/>'
        '<circle cx="15" cy="6.5" r="1.2" fill="currentColor" stroke="none"/>'
        '<circle cx="9" cy="12" r="1.2" fill="currentColor" stroke="none"/>'
        '<circle cx="15" cy="12" r="1.2" fill="currentColor" stroke="none"/>'
        '<circle cx="9" cy="17.5" r="1.2" fill="currentColor" stroke="none"/>'
        '<circle cx="15" cy="17.5" r="1.2" fill="currentColor" stroke="none"/>'
    ),
}


def icon(name: str, *, size: int = 18, cls: str = "") -> str:
    body = _PATHS[name]
    class_attr = f' class="icon {cls}"' if cls else ' class="icon"'
    return (
        f'<svg{class_attr} width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="currentColor" stroke-width="1.85" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        f"{body}</svg>"
    )
