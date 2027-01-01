"""8-Act homepage template with Sticky-Stage interactive sandbox and dual-theme media."""

from __future__ import annotations

from html import escape
import json
from typing import Any

from .icons import icon
from .layout import picture, route


def _json_script(payload: dict[str, object]) -> str:
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return raw.replace("</", "<\\/")


def _render_sandbox(copy: dict[str, str]) -> str:
    t = lambda key: escape(copy[key])

    demo_payload = {
        "ocrLines": [
            copy["demo_ocr_tag"],
            copy["demo_ocr_h"],
            copy["demo_ocr_sub"],
            copy["demo_ocr_l1"],
            copy["demo_ocr_l2"],
            copy["demo_ocr_l3"],
        ],
        "ocrReady": copy["demo_ocr_ready"],
        "ocrCopied": copy["demo_ocr_copied"],
        "ocrEmpty": copy["demo_ocr_empty"],
        "ocrCopyBlocked": copy["demo_ocr_copy_blocked"],
        "ocrCopy": copy["demo_ocr_copy"],
        "redactUnreviewed": copy["demo_redact_unreviewed"],
        "redactCovered": copy["demo_redact_covered"],
        "redactIgnored": copy["demo_redact_ignored"],
        "redactApplied": copy["demo_redact_applied"],
        "stitchHeightLabel": copy["demo_stitch_height"],
    }

    return f"""
<div class="sandbox" data-sandbox data-demo-state="autoplay" data-demo-mode="ocr">
  <div class="sandbox-bar">
    <div class="sandbox-dots" aria-hidden="true"><span></span><span></span><span></span></div>
    <div class="sandbox-tabs" role="tablist" aria-label="{t("try_eyebrow")}">
      <button type="button" role="tab" id="demo-tab-ocr" aria-selected="true" aria-controls="demo-panel-ocr" data-demo-tab="ocr">
        {icon("ocr", size=14)}<span>{t("demo_tab_ocr")}</span>
      </button>
      <button type="button" role="tab" id="demo-tab-redact" aria-selected="false" aria-controls="demo-panel-redact" data-demo-tab="redact" tabindex="-1">
        {icon("shield", size=14)}<span>{t("demo_tab_redact")}</span>
      </button>
      <button type="button" role="tab" id="demo-tab-stitch" aria-selected="false" aria-controls="demo-panel-stitch" data-demo-tab="stitch" tabindex="-1">
        {icon("stitch", size=14)}<span>{t("demo_tab_stitch")}</span>
      </button>
    </div>
    <span class="sandbox-pill" data-demo-pill>{t("demo_hint")}</span>
  </div>

  <div class="sandbox-body">
    <!-- Mode 1: Interactive OCR drag selection -->
    <section class="demo-panel" id="demo-panel-ocr" role="tabpanel" aria-labelledby="demo-tab-ocr" data-demo-panel="ocr">
      <div class="ocr-canvas" data-ocr-canvas tabindex="0" aria-label="{t("demo_ocr_hint")}">
        <div class="note-card" aria-hidden="true">
          <div class="note-card-head">
            <span class="note-tag" data-ocr-line="0">{t("demo_ocr_tag")}</span>
            <span class="note-dot"></span>
          </div>
          <p class="note-title" data-ocr-line="1">{t("demo_ocr_h")}</p>
          <p class="note-sub" data-ocr-line="2">{t("demo_ocr_sub")}</p>
          <ul class="note-lines">
            <li data-ocr-line="3">{t("demo_ocr_l1")}</li>
            <li data-ocr-line="4">{t("demo_ocr_l2")}</li>
            <li data-ocr-line="5">{t("demo_ocr_l3")}</li>
          </ul>
        </div>
        <div class="ocr-selection" data-ocr-sel hidden>
          <span class="vf vf-tl"></span><span class="vf vf-tr"></span>
          <span class="vf vf-bl"></span><span class="vf vf-br"></span>
          <span class="ocr-dim" data-ocr-dim></span>
        </div>
        <div class="ocr-beam" data-ocr-beam hidden></div>
      </div>

      <div class="sandbox-toolbar">
        <button type="button" class="chip-btn primary-chip" data-ocr-sample>
          {icon("viewfinder", size=14)}<span>{t("demo_ocr_sample_btn")}</span>
        </button>
        <div class="seg-mini" role="group" aria-label="{t("demo_tab_ocr")}">
          <button type="button" class="seg-btn is-active" data-ocr-format="keep" aria-pressed="true">{t("demo_ocr_mode_keep")}</button>
          <button type="button" class="seg-btn" data-ocr-format="merge" aria-pressed="false">{t("demo_ocr_mode_merge")}</button>
        </div>
      </div>

      <div class="ocr-result">
        <textarea class="ocr-output" data-ocr-output rows="4" aria-label="{t("demo_tab_ocr")}" placeholder="{t("demo_ocr_ready")}"></textarea>
        <div class="ocr-result-bar">
          <span class="sandbox-status" data-ocr-status role="status" aria-live="polite">{t("demo_ocr_ready")}</span>
          <button type="button" class="chip-btn copy-morph-btn" data-ocr-copy data-state="idle">
            <span class="morph-icon" aria-hidden="true">{icon("copy", size=14, cls="ic-idle")}{icon("check", size=14, cls="ic-done")}</span><span data-ocr-copy-label>{t("demo_ocr_copy")}</span>
          </button>
        </div>
      </div>
    </section>

    <!-- Mode 2: Interactive Privacy Review & Solid Redaction -->
    <section class="demo-panel" id="demo-panel-redact" role="tabpanel" aria-labelledby="demo-tab-redact" data-demo-panel="redact" hidden>
      <div class="redact-canvas" data-redact-canvas>
        <div class="booking-card">
          <div class="booking-top">
            <div class="booking-avatar" data-cand="face" data-state="idle">
              {icon("user", size=22)}
              <span class="cand-cover" aria-hidden="true"></span>
            </div>
            <div class="booking-meta">
              <p class="booking-h">{t("demo_redact_card_h")}</p>
              <p class="booking-sub">{t("demo_redact_card_sub")}</p>
            </div>
          </div>
          <div class="booking-rows">
            <div class="booking-row">
              <span class="cand-field" data-cand="email" data-state="idle" dir="ltr">
                <span>ava.lin@example.test</span>
                <span class="cand-cover" aria-hidden="true"></span>
              </span>
            </div>
            <div class="booking-row">
              <span class="cand-field" data-cand="phone" data-state="idle" dir="ltr">
                <span>+1 (415) 555-0194</span>
                <span class="cand-cover" aria-hidden="true"></span>
              </span>
            </div>
            <div class="booking-row booking-row-safe">
              <span>{t("demo_redact_card_ref")}</span>
            </div>
          </div>
        </div>
      </div>

      <div class="sandbox-toolbar">
        <button type="button" class="chip-btn primary-chip" data-redact-scan>
          {icon("shield", size=14)}<span>{t("demo_redact_scan")}</span>
        </button>
        <button type="button" class="chip-btn" data-redact-all hidden>
          <span>{t("demo_redact_cover_all")}</span>
        </button>
        <button type="button" class="chip-btn" data-redact-apply disabled>
          {icon("check", size=14)}<span>{t("demo_redact_apply")}</span>
        </button>
        <button type="button" class="chip-btn ghost-chip" data-redact-reset>{t("demo_redact_reset")}</button>
      </div>

      <div class="redact-list" data-redact-list hidden>
        <div class="redact-progress-row" aria-hidden="true">
          <div class="redact-progress-meta">
            <svg class="redact-ring" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
              <circle class="redact-ring-track" cx="12" cy="12" r="9"/>
              <circle class="redact-ring-fill" data-redact-ring cx="12" cy="12" r="9"/>
            </svg>
            <span class="redact-meter-num" data-redact-meter>0/3 · 0%</span>
          </div>
          <div class="redact-bar-track">
            <span class="redact-bar-fill" data-redact-bar></span>
          </div>
        </div>
        <div class="redact-item" data-cand-row="face">
          <div class="redact-item-info">
            <span class="redact-token">{icon("user", size=14)}<span>#1</span></span>
            <span class="redact-state" data-cand-label="face">{t("demo_redact_unreviewed")}</span>
          </div>
          <div class="redact-item-actions">
            <button type="button" class="mini-btn" data-cand-action="cover" data-cand-target="face">{t("demo_redact_btn_cover")}</button>
            <button type="button" class="mini-btn ghost" data-cand-action="ignore" data-cand-target="face">{t("demo_redact_btn_ignore")}</button>
          </div>
        </div>
        <div class="redact-item" data-cand-row="email">
          <div class="redact-item-info">
            <span class="redact-token" dir="ltr">ava.lin@example.test</span>
            <span class="redact-state" data-cand-label="email">{t("demo_redact_unreviewed")}</span>
          </div>
          <div class="redact-item-actions">
            <button type="button" class="mini-btn" data-cand-action="cover" data-cand-target="email">{t("demo_redact_btn_cover")}</button>
            <button type="button" class="mini-btn ghost" data-cand-action="ignore" data-cand-target="email">{t("demo_redact_btn_ignore")}</button>
          </div>
        </div>
        <div class="redact-item" data-cand-row="phone">
          <div class="redact-item-info">
            <span class="redact-token" dir="ltr">+1 (415) 555-0194</span>
            <span class="redact-state" data-cand-label="phone">{t("demo_redact_unreviewed")}</span>
          </div>
          <div class="redact-item-actions">
            <button type="button" class="mini-btn" data-cand-action="cover" data-cand-target="phone">{t("demo_redact_btn_cover")}</button>
            <button type="button" class="mini-btn ghost" data-cand-action="ignore" data-cand-target="phone">{t("demo_redact_btn_ignore")}</button>
          </div>
        </div>
      </div>

      <p class="sandbox-status redact-status" data-redact-status role="status" aria-live="polite" hidden></p>
      <p class="redact-note">{t("demo_redact_note")}</p>
    </section>

    <!-- Mode 3: Interactive Multi-Image Stitch & Seam Control -->
    <section class="demo-panel" id="demo-panel-stitch" role="tabpanel" aria-labelledby="demo-tab-stitch" data-demo-panel="stitch" hidden>
      <div class="stitch-controls">
        <button type="button" class="chip-btn" data-stitch-swap>
          {icon("swap", size=14)}<span>{t("demo_stitch_swap")}</span>
        </button>
        <label class="stitch-slider">
          <span class="stitch-slider-head">
            <span>{t("demo_stitch_overlap")}</span>
            <strong data-stitch-pct>14%</strong>
          </span>
          <input type="range" min="0" max="35" value="14" data-stitch-range>
        </label>
      </div>

      <div class="stitch-canvas" data-stitch-canvas style="--seam: 14">
        <div class="stitch-stack" data-stitch-stack>
          <div class="stitch-slice stitch-slice-1" data-slice="1" tabindex="0">
            <div class="stitch-slice-head">
              <p class="stitch-slice-h">{t("demo_stitch_s1_h")}</p>
              <span class="stitch-grip" aria-hidden="true">{icon("grip", size=14)}</span>
            </div>
            <p class="stitch-slice-b">{t("demo_stitch_s1_b")}</p>
            <div class="stitch-bar-group" aria-hidden="true"><span></span><span></span></div>
          </div>
          <div class="stitch-seam-line" aria-hidden="true"><span></span></div>
          <div class="stitch-slice stitch-slice-2" data-slice="2" tabindex="0">
            <div class="stitch-slice-head">
              <p class="stitch-slice-h">{t("demo_stitch_s2_h")}</p>
              <span class="stitch-grip" aria-hidden="true">{icon("grip", size=14)}</span>
            </div>
            <p class="stitch-slice-b">{t("demo_stitch_s2_b")}</p>
            <div class="stitch-bar-group" aria-hidden="true"><span></span><span></span></div>
          </div>
        </div>
      </div>

      <div class="stitch-footer">
        <span class="sandbox-status" data-stitch-readout role="status" aria-live="polite">{t("demo_stitch_height")}: 1548 px</span>
      </div>
    </section>
  </div>
  <script type="application/json" id="snipava-demo-data">{_json_script(demo_payload)}</script>
</div>
"""


def render_home(
    *,
    locale: str,
    default_locale: str,
    copy: dict[str, str],
    app_store_url: str,
    android_release: dict[str, Any] | None = None,
) -> str:
    t = lambda key: escape(copy[key])
    help_url = route(locale, "help", default_locale)
    privacy_url = route(locale, "privacy", default_locale)

    android_btn = ""
    android_meta_html = ""
    android_panel_cta = ""
    if isinstance(android_release, dict) and android_release.get("apk"):
        apk_href = escape(str(android_release["apk"]))
        apk_ver = escape(str(android_release.get("version", "1.1.2")))
        apk_size = escape(str(android_release.get("sizeMB", "")))
        apk_sha = str(android_release.get("sha256", ""))
        apk_sha_short = escape(apk_sha[:12])
        android_btn = (
            f'<a class="button secondary button-android" href="{apk_href}" download>'
            f'{icon("android", size=17)}<span>{t("cta_android")}</span></a>'
        )
        android_panel_cta = (
            f'<div class="platform-cta">'
            f'<a class="button primary" href="{apk_href}" download>'
            f'{icon("download", size=16)}<span>{t("cta_android")}</span></a>'
            f'<span class="apk-meta" dir="ltr" title="SHA-256: {escape(apk_sha)}">'
            f'v{apk_ver} · {apk_size} · SHA-256 {apk_sha_short}…</span>'
            f'</div>'
        )
        android_meta_html = (
            f'<p class="apk-meta-row" dir="ltr" title="SHA-256: {escape(apk_sha)}">'
            f'Android {escape(str(android_release.get("minimumOS", "8.0")))}+ · v{apk_ver} · {apk_size} · SHA-256 {apk_sha_short}…</p>'
        )

    if app_store_url:
        hero_actions = (
            f'<a class="button primary" href="{escape(app_store_url)}" '
            f'target="_blank" rel="noopener noreferrer">{t("cta_store")}</a>'
            f'{android_btn}'
            f'<a class="button secondary" href="#try">{t("cta_try")}</a>'
        )
        closing_actions = (
            f'<a class="button primary" href="{escape(app_store_url)}" '
            f'target="_blank" rel="noopener noreferrer">{t("cta_store")}</a>'
            f'{android_btn}'
            f'<a class="button secondary" href="{help_url}">{t("secondary")}</a>'
        )
    else:
        hero_actions = (
            f'<a class="button primary" href="#try">{t("cta_try")}</a>'
            f'{android_btn}'
            f'<a class="button secondary" href="#features">{t("primary")}</a>'
        )
        closing_actions = (
            f'<a class="button primary" href="#try">{t("cta_back_try")}</a>'
            f'{android_btn}'
            f'<a class="button secondary" href="{help_url}">{t("secondary")}</a>'
        )

    try_steps = "".join(
        f'<li><button type="button" class="try-step{" is-active" if mode == "ocr" else ""}" '
        f'data-try-step="{mode}" aria-controls="demo-panel-{mode}" aria-pressed="{"true" if mode == "ocr" else "false"}">'
        f'<span class="step-num">{index:02}</span><span>'
        f'<strong>{t("demo_tab_" + mode)}</strong><span class="step-copy">{t(detail)}</span>'
        f'</span></button></li>'
        for index, (mode, detail) in enumerate((
            ("ocr", "demo_ocr_hint"), ("redact", "demo_redact_note"), ("stitch", "demo_stitch_hint"),
        ), 1)
    )

    wf_chips = "".join(
        f'<li class="wf-chip">{icon(ic, size=15)}<span>{t(key)}</span></li>'
        for ic, key in (
            ("screenshot", "wf_chip_1"),
            ("pdf", "wf_chip_2"),
            ("photo", "wf_chip_3"),
            ("slides", "wf_chip_4"),
            ("chat", "wf_chip_5"),
        )
    )

    wf_steps = "".join(
        f"""<article class="wf-card reveal" style="--delay:{idx * 70}ms">
          <div class="wf-card-top">
            <span class="step-num">0{idx + 1}</span>
            <span class="wf-icon">{icon(ic, size=20)}</span>
          </div>
          <h3>{t(f"wf_s{idx + 1}_title")}</h3>
          <p>{t(f"wf_s{idx + 1}_copy")}</p>
        </article>"""
        for idx, ic in enumerate(("viewfinder", "shield", "copy"))
    )

    deep_rows_spec = [
        (
            1,
            False,
            "media-frame media-mac",
            picture(
                "mac-ocr-light",
                copy["deep_1_alt"],
                1080,
                800,
                dark_base="mac-ocr-dark",
            ),
            "ocr",
        ),
        (
            2,
            True,
            "media-frame media-mac",
            picture(
                "mac-edit-light",
                copy["deep_2_alt"],
                1080,
                800,
                dark_base="mac-edit-dark",
            ),
            "shield",
        ),
        (
            3,
            False,
            "media-frame media-phone",
            picture(
                "iphone-stitch-light",
                copy["deep_3_alt"],
                660,
                1434,
                dark_base="iphone-stitch-dark",
            ),
            "stitch",
        ),
    ]

    deep_rows = []
    for num, reverse, media_cls, media_html, badge_icon in deep_rows_spec:
        rev_cls = " deep-row--reverse" if reverse else ""
        bullets = "".join(
            f'<li>{icon("check", size=16)}<span>{t(f"deep_{num}_p{i}")}</span></li>'
            for i in (1, 2, 3)
        )
        deep_rows.append(
            f"""<article class="deep-row{rev_cls} reveal">
              <div class="deep-media">
                <figure class="{media_cls}">{media_html}</figure>
                <span class="media-badge">{icon(badge_icon, size=14)}<span>{t(f"deep_{num}_badge")}</span></span>
              </div>
              <div class="deep-copy">
                <p class="eyebrow">{t(f"deep_{num}_eyebrow")}</p>
                <h3>{t(f"deep_{num}_title")}</h3>
                <p class="deep-lead">{t(f"deep_{num}_copy")}</p>
                <ul class="check-list">{bullets}</ul>
              </div>
            </article>"""
        )

    mac_bullets = "".join(
        f'<li>{icon("check", size=16)}<span>{t(f"plat_mac_p{i}")}</span></li>'
        for i in (1, 2, 3, 4)
    )
    mob_bullets = "".join(
        f'<li>{icon("check", size=16)}<span>{t(f"plat_mob_p{i}")}</span></li>'
        for i in (1, 2, 3, 4)
    )
    and_bullets = "".join(
        f'<li>{icon("check", size=16)}<span>{t(f"plat_and_p{i}")}</span></li>'
        for i in (1, 2, 3, 4)
    )

    bento_items = [
        (1, "pdf"),
        (2, "task"),
        (3, "recovery"),
        (4, "translate"),
        (5, "video"),
        (6, "globe"),
    ]
    bento_cards = "".join(
        f"""<article class="bento-card reveal" style="--delay:{(idx % 3) * 60}ms">
          <span class="bento-icon">{icon(ic, size=20)}</span>
          <h3>{t(f"bento_{num}_t")}</h3>
          <p>{t(f"bento_{num}_c")}</p>
        </article>"""
        for idx, (num, ic) in enumerate(bento_items)
    )

    return f"""
<!-- Act 1 + Act 2: Sticky-Stage Hero & Interactive Try-It -->
<section class="duo-stage" data-duo style="--duo-p: 0">
  <div class="duo-backdrop" aria-hidden="true">
    <div class="duo-glow duo-glow-a"></div>
    <div class="duo-glow duo-glow-b"></div>
  </div>
  <div class="frame duo-grid">
    <span class="try-anchor" id="try" data-section="try" aria-hidden="true"></span>
    <div class="hero-copy" id="hero">
      <p class="eyebrow-pill">{icon("viewfinder", size=15)}<span>{t("hero_eyebrow")}</span></p>
      <h1 class="hero-title">
        <span>{t("hero_title_lead")}</span>
        <span class="accent">{t("hero_title_accent")}</span>
      </h1>
      <p class="lead">{t("intro")}</p>
      <div class="actions">{hero_actions}</div>
      <p class="hero-compat">{t("hero_compat")}</p>
      {android_meta_html}
      <ul class="hero-facts" aria-label="{t("hero_highlights_label")}">
        <li>{icon("check", size=15)}<span>{t("hero_fact_1")}</span></li>
        <li>{icon("check", size=15)}<span>{t("hero_fact_2")}</span></li>
        <li>{icon("check", size=15)}<span>{t("hero_fact_3")}</span></li>
      </ul>
    </div>

    <div class="stage-column">
      <div class="stage-pin">
        {_render_sandbox(copy)}
      </div>
    </div>

    <div class="try-copy">
      <p class="eyebrow">{t("try_eyebrow")}</p>
      <h2>{t("try_title")}</h2>
      <p class="lead">{t("try_lead")}</p>
      <ol class="try-steps">
        {try_steps}
      </ol>
      <p class="try-done" data-try-done role="status" aria-live="polite" hidden>
        {icon("check", size=16)}<span>{t("try_done")}</span>
      </p>
    </div>
  </div>
</section>

<!-- Act 3: Works Everywhere + 3-Step Strip -->
<section class="band band-tint workflow-section" id="workflow" aria-labelledby="wf-title">
  <div class="frame">
    <div class="section-head centered reveal">
      <p class="eyebrow">{t("wf_eyebrow")}</p>
      <h2 id="wf-title">{t("wf_title")}</h2>
      <p class="lead">{t("wf_lead")}</p>
    </div>
    <ul class="wf-chips reveal">{wf_chips}</ul>
    <div class="wf-grid">{wf_steps}</div>
  </div>
</section>

<!-- Act 4: Editorial Pull-Statement -->
<section class="editorial-pull" aria-labelledby="pull-title">
  <div class="frame pull-inner reveal">
    <p class="eyebrow pull-eyebrow">{icon("shield", size=16)}<span>{t("pull_eyebrow")}</span></p>
    <h2 class="pull-statement" id="pull-title">
      <span>{t("pull_lead")}</span>
      <span class="accent">{t("pull_accent")}</span>
    </h2>
    <p class="pull-copy">{t("pull_copy")}</p>
    <a class="text-link" href="{privacy_url}">
      <span>{t("pull_link")}</span>
      {icon("arrow_right", size=16, cls="icon-dir")}
    </a>
  </div>
</section>

<!-- Act 5: Deep-Dive Alternating Feature Rows -->
<section class="deep-section" id="features" data-section="features" aria-labelledby="deep-title">
  <div class="frame">
    <div class="section-head reveal">
      <p class="eyebrow">{t("deep_eyebrow")}</p>
      <h2 id="deep-title">{t("deep_title")}</h2>
    </div>
    <div class="deep-rows">{"".join(deep_rows)}</div>
  </div>
</section>

<!-- Act 6: Native Platforms Comparison -->
<section class="band band-tint platforms-section" id="platforms" data-section="platforms" aria-labelledby="plat-title">
  <div class="frame">
    <div class="section-head centered reveal">
      <p class="eyebrow">{t("plat_eyebrow")}</p>
      <h2 id="plat-title">{t("plat_title")}</h2>
      <p class="lead">{t("plat_lead")}</p>
    </div>

    <div class="platform-tabs-wrap" data-tabs>
      <div class="platform-tablist" role="tablist" aria-label="{t("plat_eyebrow")}">
        <button type="button" role="tab" id="tab-mac" aria-selected="true" aria-controls="panel-mac" data-tab="mac">
          {icon("mac", size=17)}<span>{t("plat_tab_mac")}</span>
        </button>
        <button type="button" role="tab" id="tab-mobile" aria-selected="false" aria-controls="panel-mobile" data-tab="mobile" tabindex="-1">
          {icon("mobile", size=17)}<span>{t("plat_tab_mobile")}</span>
        </button>
        <button type="button" role="tab" id="tab-android" aria-selected="false" aria-controls="panel-android" data-tab="android" tabindex="-1">
          {icon("android", size=17)}<span>{t("plat_tab_android")}</span>
        </button>
      </div>

      <div class="platform-panel" id="panel-mac" role="tabpanel" aria-labelledby="tab-mac" data-panel="mac">
        <div class="platform-copy">
          <h3>{t("plat_mac_title")}</h3>
          <ul class="check-list">{mac_bullets}</ul>
        </div>
        <div class="platform-visuals platform-visuals-mac">
          <figure class="media-frame plat-mac-main">
            {picture("mac-start-light", copy["plat_mac_alt_1"], 1080, 800, dark_base="mac-start-dark")}
          </figure>
          <figure class="media-frame plat-mac-float">
            {picture("mac-reference-light", copy["plat_mac_alt_2"], 620, 684, dark_base="mac-reference-dark")}
          </figure>
        </div>
      </div>

      <div class="platform-panel" id="panel-mobile" role="tabpanel" aria-labelledby="tab-mobile" data-panel="mobile" hidden>
        <div class="platform-copy">
          <h3>{t("plat_mob_title")}</h3>
          <ul class="check-list">{mob_bullets}</ul>
        </div>
        <div class="platform-visuals platform-visuals-mobile">
          <figure class="media-frame plat-ipad">
            {picture("ipad-start-light", copy["plat_mob_alt_2"], 960, 1280, dark_base="ipad-start-dark")}
          </figure>
          <figure class="media-frame plat-iphone">
            {picture("iphone-start-light", copy["plat_mob_alt_1"], 660, 1434, dark_base="iphone-start-dark")}
          </figure>
        </div>
      </div>

      <div class="platform-panel" id="panel-android" role="tabpanel" aria-labelledby="tab-android" data-panel="android" hidden>
        <div class="platform-copy">
          <h3>{t("plat_and_title")}</h3>
          <ul class="check-list">{and_bullets}</ul>
          {android_panel_cta}
        </div>
        <div class="platform-visuals platform-visuals-android">
          <figure class="media-frame plat-android">
            {picture("android-start-light", copy["plat_and_alt_1"], 660, 1467, dark_base="android-start-dark")}
          </figure>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- Act 7: Practical Details Bento Grid -->
<section class="bento-section" id="more" aria-labelledby="bento-title">
  <div class="frame">
    <div class="bento-head reveal">
      <div>
        <p class="eyebrow">{t("bento_eyebrow")}</p>
        <h2 id="bento-title">{t("bento_title")}</h2>
      </div>
      <p class="lead">{t("bento_lead")}</p>
    </div>
    <div class="bento-grid">{bento_cards}</div>
  </div>
</section>

<!-- Act 8: Closing Glow CTA -->
<section class="closing-cta" aria-labelledby="cta-title">
  <div class="closing-glow" aria-hidden="true"></div>
  <div class="frame closing-inner reveal">
    <h2 id="cta-title">{t("cta_title")}</h2>
    <p class="lead">{t("cta_lead")}</p>
    <div class="actions centered">{closing_actions}</div>
    {android_meta_html}
  </div>
</section>
"""
