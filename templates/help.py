"""Upgraded Help page template with quick-jump anchors, FAQ accordion, and privacy/support card."""

from __future__ import annotations

from html import escape
from typing import Any

from .icons import icon
from .layout import route


def render_help(
    *,
    locale: str,
    default_locale: str,
    copy: dict[str, str],
    support_email: str,
    android_release: dict[str, Any] | None = None,
) -> str:
    t = lambda key: escape(copy[key])
    privacy_url = route(locale, "privacy", default_locale)

    jump_pills = "".join(
        f'<a class="jump-pill" href="#q-{key}" data-faq-jump="q-{key}">{icon(ic, size=15)}<span>{t(f"help_jump_{key}")}</span></a>'
        for key, ic in (
            ("mac", "mac"),
            ("mobile", "mobile"),
            ("android", "android"),
            ("redact", "shield"),
            ("stitch", "stitch"),
        )
    )

    questions = "".join(
        f"""<details class="faq-item" id="q-{key}">
          <summary>
            <span>{t(f"{key}_q")}</span>
            <span class="faq-chevron" aria-hidden="true">{icon("chevron", size=18)}</span>
          </summary>
          <div class="faq-body"><p>{t(f"{key}_a")}</p></div>
        </details>"""
        for key in ("mac", "mobile", "android", "redact", "stitch")
    )

    contact_html = (
        f'<p class="support-link"><a href="mailto:{escape(support_email)}">{escape(support_email)}</a></p>'
        if support_email
        else ""
    )

    return f"""
<section class="inner-hero">
  <div class="frame">
    <p class="eyebrow">{t("help_eyebrow")}</p>
    <h1>{t("help_title")}</h1>
    <p class="lead">{t("help_intro")}</p>
    <nav class="jump-pills" aria-label="{t("help_title")}">{jump_pills}</nav>
  </div>
</section>

<section class="inner-body">
  <div class="frame help-layout">
    <div class="faq">{questions}</div>
    <aside class="policy-card">
      <div class="policy-card-head">
        <span class="bento-icon">{icon("shield", size=20)}</span>
        <h2>{t("nav_privacy")}</h2>
      </div>
      <p>{t("privacy_intro")}</p>
      <a class="text-link" href="{privacy_url}">
        <span>{t("privacy_title")}</span>
        {icon("arrow_right", size=16, cls="icon-dir")}
      </a>
      {contact_html}
    </aside>
  </div>
</section>
"""
