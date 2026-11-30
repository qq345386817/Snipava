"""Upgraded Privacy page template with 4-card summary strip and numbered policy sections."""

from __future__ import annotations

from html import escape

from .icons import icon


def render_privacy(*, copy: dict[str, str]) -> str:
    t = lambda key: escape(copy[key])

    pillars = "".join(
        f"""<div class="privacy-pillar">
          <span class="bento-icon">{icon(ic, size=18)}</span>
          <span>{t(f"privacy_p{idx}")}</span>
        </div>"""
        for idx, ic in (
            (1, "ocr"),
            (2, "lock"),
            (3, "check"),
            (4, "shield"),
        )
    )

    sections = "".join(
        f"""<section class="policy-section">
          <span class="step-num">0{idx}</span>
          <div>
            <h2>{t(key)}</h2>
            <p>{t(f"{key}_copy")}</p>
          </div>
        </section>"""
        for idx, key in enumerate(("processing", "storage", "sharing", "website"), start=1)
    )

    return f"""
<section class="inner-hero">
  <div class="frame">
    <p class="eyebrow">{t("privacy_eyebrow")}</p>
    <h1>{t("privacy_title")}</h1>
    <p class="lead">{t("privacy_intro")}</p>
    <div class="privacy-pillars">{pillars}</div>
  </div>
</section>

<section class="inner-body">
  <div class="frame">
    <article class="policy">{sections}</article>
  </div>
</section>
"""
