# -*- coding: utf-8 -*-
"""
Instant Vibe Site Scaffolder for Landing-page-Master.

Generates a clean, WCAG 2.2 AA-ready, SEO-complete, zero-slop starter workspace
inside PROJECT_ROOT/sites/<slug>/ from any archetype (or Vibe Mix of 2 archetypes):
- DESIGN.md       (Grounded design tokens, contrast table, typography, Avoid List)
- index.html      (SEO metadata, semantic landmarks, single <h1>, accessible CTA)
- src/tokens.css  (CSS custom properties + prefers-reduced-motion guard)
- src/styles.css  (Fluid clamp() typography, responsive grid, focus-visible rings)
- package.json    (Clean metadata, zero phantom dependencies)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from harness.landing_auditor import LandingPageAuditor
from harness.prompt_router import LandingPagePromptRouter
from harness.sandbox import ensure_site_workspace


class LandingPageScaffolder:
    """Scaffolds an instant Vibe Coding landing page starter inside sites/<slug>/."""

    def __init__(self, router: Optional[LandingPagePromptRouter] = None):
        self.router = router or LandingPagePromptRouter()

    def scaffold_site(
        self,
        site_slug: str,
        brand_name: str,
        brief: str = "",
        archetype_id: Optional[str] = None,
        palette_from: Optional[str] = None,
        base_dir: Optional[Path] = None,
        force: bool = False,
    ) -> Dict[str, Any]:
        # Resolve primary (layout/sections) archetype
        if archetype_id:
            primary = self.router.get_archetype(archetype_id)
            if not primary:
                raise ValueError(f"Unknown archetype: {archetype_id}")
        elif brief:
            routed = self.router.route_archetype(brief)
            if routed["blocked"]:
                return {
                    "blocked": True,
                    "red_flag": routed["red_flag"],
                    "site_dir": None,
                    "created_files": [],
                    "audit": None,
                }
            primary = routed["primary_archetype"]
        else:
            primary = self.router.get_archetype("02-forma")
            assert primary is not None

        # Resolve optional Vibe Mix palette archetype
        palette_arch = primary
        if palette_from:
            found_pal = self.router.get_archetype(palette_from)
            if not found_pal:
                raise ValueError(f"Unknown palette archetype: {palette_from}")
            palette_arch = found_pal

        palette = palette_arch["palette"]
        contrast_pairs = palette_arch.get("contrast_pairs", [])
        typography = palette_arch["typography"]
        primary_pair = contrast_pairs[0] if contrast_pairs else {"fg": palette[-1], "bg": palette[0]}
        bg_hex = primary_pair["bg"]
        fg_hex = primary_pair["fg"]
        accent_hex = next((c for c in palette if c not in (bg_hex, fg_hex)), fg_hex)

        # Ensure readable accent text color on CTA button
        accent_vs_bg = LandingPageAuditor.contrast_ratio(bg_hex, accent_hex)
        cta_fg = bg_hex if accent_vs_bg["aa_normal"] else fg_hex
        cta_bg = accent_hex if accent_vs_bg["aa_normal"] else bg_hex
        cta_border = fg_hex if cta_bg == bg_hex else accent_hex

        site_dir = ensure_site_workspace(site_slug, base_dir=base_dir)
        resolved_brand = brand_name.strip() or primary["name"]
        headline = f"{resolved_brand} — {primary['style']}"
        summary_line = (
            brief.strip()
            if brief.strip()
            else f"{primary['highlight']} designed for {resolved_brand}."
        )

        # Compute WCAG 2.2 AA table for DESIGN.md
        pa = LandingPageAuditor.audit_palette(contrast_pairs)
        contrast_rows = "\n".join(
            f"| {p['role']} | `{p['fg']}` | `{p['bg']}` | {p['ratio']}:1 | "
            f"{'PASS' if p['aa_normal'] else 'LARGE_ONLY' if p['aa_large'] else 'FAIL'} |"
            for p in pa["pairs"]
        )
        palette_note = (
            f"`{primary['id']}` (layout) + `{palette_arch['id']}` (palette/type)"
            if palette_arch["id"] != primary["id"]
            else f"`{primary['id']}` ({primary['name']} — {primary['style']})"
        )

        files_to_write: Dict[str, str] = {
            "DESIGN.md": self._build_design_md(
                brand=resolved_brand,
                site_slug=site_slug,
                palette_note=palette_note,
                primary=primary,
                palette_arch=palette_arch,
                contrast_rows=contrast_rows,
                typography=typography,
                bg_hex=bg_hex,
                fg_hex=fg_hex,
                accent_hex=accent_hex,
            ),
            "src/tokens.css": self._build_tokens_css(
                bg_hex=bg_hex,
                fg_hex=fg_hex,
                accent_hex=accent_hex,
                cta_bg=cta_bg,
                cta_fg=cta_fg,
                cta_border=cta_border,
                palette=palette,
                typography=typography,
            ),
            "src/styles.css": self._build_styles_css(),
            "index.html": self._build_index_html(
                brand=resolved_brand,
                headline=headline,
                summary_line=summary_line,
                primary=primary,
                palette_arch=palette_arch,
            ),
            "package.json": json.dumps(
                {
                    "name": site_slug,
                    "private": True,
                    "version": "0.1.0",
                    "description": f"Vibe Coding landing page scaffold for {resolved_brand} ({palette_note})",
                    "scripts": {
                        "preview": "python -m http.server 4173",
                        "audit": "python -m harness.cli audit-page --path .",
                    },
                    "dependencies": {},
                    "devDependencies": {},
                },
                indent=2,
                ensure_ascii=False,
            )
            + "\n",
        }

        created_files: List[str] = []
        skipped_files: List[str] = []
        for rel_path, content in files_to_write.items():
            target = site_dir / rel_path
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists() and not force:
                skipped_files.append(rel_path)
                continue
            target.write_text(content, encoding="utf-8")
            created_files.append(rel_path)

        audit = LandingPageAuditor.audit_directory(site_dir, archetype_id=palette_arch["id"])
        return {
            "blocked": False,
            "site_dir": str(site_dir),
            "site_slug": site_slug,
            "brand": resolved_brand,
            "layout_archetype": primary["id"],
            "palette_archetype": palette_arch["id"],
            "mixed": palette_arch["id"] != primary["id"],
            "created_files": created_files,
            "skipped_files": skipped_files,
            "audit": audit,
        }

    @staticmethod
    def _build_design_md(
        brand: str,
        site_slug: str,
        palette_note: str,
        primary: Dict[str, Any],
        palette_arch: Dict[str, Any],
        contrast_rows: str,
        typography: Dict[str, str],
        bg_hex: str,
        fg_hex: str,
        accent_hex: str,
    ) -> str:
        sections_list = "\n".join(f"{i}. {s}" for i, s in enumerate(primary["sections"], 1))
        avoid_list = "\n".join(f"- {a}" for a in primary["avoid_list"])
        return f"""# DESIGN.md — {brand}

- **Vibe Source:** {palette_note}
- **Raw Archetype Spec:** `prompts/awesome_frontend/{primary['id']}.md` (read in full before editing layout)
- **Layout Highlight:** {primary['highlight']}
- **Scroll Experience:** {primary['scroll_experience']}

## Color Tokens

| Token | Value | Role |
| :--- | :--- | :--- |
| `--color-bg` | `{bg_hex}` | Primary background surface |
| `--color-fg` | `{fg_hex}` | Primary readable foreground |
| `--color-accent` | `{accent_hex}` | Brand accent / focal highlight |

## WCAG 2.2 AA Contrast Check

| Role | Foreground | Background | Ratio | Status |
| :--- | :--- | :--- | :--- | :--- |
{contrast_rows}

## Typography

- **Display:** {typography['display']}
- **Body:** {typography['body']}
- **Mono:** {typography['mono']}

## Planned Sections

{sections_list}

## Visual Self-Audit Loop (Browser & Vision)

Static analysis (`python -m harness.cli audit-page --path sites/{site_slug}`) cannot evaluate rendered aesthetics.
After Step 1 (Hero) and Step 4 (Full Page), launch the local preview server and capture **Desktop (`1440px`)** and **Mobile (`375px`)** screenshots:

```powershell
python -m http.server 4173 --directory sites/{site_slug}
```

Inspect screenshots against the **5-Point Visual Inspection Rubric** and the De-Slop Guide in `README.md`:

- [ ] **Grid & Layout Asymmetry:** Matches raw archetype spatial structure (no equal-width SaaS card spam)
- [ ] **Typography Scale & Hierarchy:** Dramatic `clamp()` display-to-body contrast, tight display tracking, airy Thai/English leading
- [ ] **Negative Space & Pacing:** Generous margins and breathing room; Hero has ONE primary CTA
- [ ] **Alignment & Overlap:** Zero text overlap, clipped elements, awkward orphan wraps, or broken aspect ratios
- [ ] **Mobile (`375px`) Integrity:** Zero horizontal overflow, readable fluid fonts, tappable controls (>= 44px)

## Strict Anti-Slop Avoid List

{avoid_list}
"""

    @staticmethod
    def _build_tokens_css(
        bg_hex: str,
        fg_hex: str,
        accent_hex: str,
        cta_bg: str,
        cta_fg: str,
        cta_border: str,
        palette: List[str],
        typography: Dict[str, str],
    ) -> str:
        palette_vars = "\n".join(f"  --palette-{i}: {hx};" for i, hx in enumerate(palette, 1))
        return f""":root {{
  --color-bg: {bg_hex};
  --color-fg: {fg_hex};
  --color-accent: {accent_hex};
  --color-cta-bg: {cta_bg};
  --color-cta-fg: {cta_fg};
  --color-cta-border: {cta_border};
{palette_vars}

  /* Typography pairing (replace with licensed webfonts as needed) */
  --font-display: "Space Grotesk", "IBM Plex Sans Thai", system-ui, sans-serif;
  --font-body: "Inter", "Noto Sans Thai", system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, monospace;

  /* Spatial rhythm */
  --space-section: clamp(4rem, 9vw, 8rem);
  --space-inline: clamp(1.25rem, 5vw, 4rem);
  --container-max: 76rem;
}}

/* Mandatory motion accessibility guard */
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }}
}}
"""

    @staticmethod
    def _build_styles_css() -> str:
        return """*, *::before, *::after {
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
}

body {
  margin: 0;
  background-color: var(--color-bg);
  color: var(--color-fg);
  font-family: var(--font-body);
  line-height: 1.65;
  overflow-x: clip;
  -webkit-font-smoothing: antialiased;
}

a {
  color: inherit;
}

a:focus-visible,
button:focus-visible {
  outline: 2px solid var(--color-fg);
  outline-offset: 3px;
}

.site-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1.25rem var(--space-inline);
  border-bottom: 1px solid color-mix(in srgb, var(--color-fg) 16%, transparent);
}

.brand-mark {
  font-family: var(--font-display);
  font-weight: 700;
  letter-spacing: -0.02em;
  text-decoration: none;
}

.site-nav {
  display: flex;
  gap: 1.5rem;
  font-size: 0.95rem;
}

.site-nav a {
  text-decoration: none;
  opacity: 0.85;
  transition: opacity 200ms ease, transform 200ms ease;
}

.site-nav a:hover {
  opacity: 1;
  transform: translateY(-1px);
}

.container {
  max-width: var(--container-max);
  margin: 0 auto;
  padding: var(--space-section) var(--space-inline);
}

.hero {
  min-height: 76vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 1.5rem;
}

.eyebrow {
  font-family: var(--font-mono);
  font-size: 0.82rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  opacity: 0.8;
  margin: 0;
}

.hero h1 {
  font-family: var(--font-display);
  font-size: clamp(2.5rem, 6.5vw, 5.5rem);
  line-height: 1.05;
  letter-spacing: -0.03em;
  margin: 0;
  max-width: 16ch;
}

.hero-lead {
  font-size: clamp(1.05rem, 1.8vw, 1.35rem);
  max-width: 58ch;
  margin: 0;
  opacity: 0.9;
}

.cta-row {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
  margin-top: 0.5rem;
}

.btn-primary {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  padding: 0.75rem 1.75rem;
  background-color: var(--color-cta-bg);
  color: var(--color-cta-fg);
  border: 1.5px solid var(--color-cta-border);
  font-family: var(--font-display);
  font-weight: 600;
  text-decoration: none;
  transition: transform 200ms ease, opacity 200ms ease;
}

.btn-primary:hover {
  transform: translateY(-2px);
  opacity: 0.92;
}

.sections-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 2rem;
  border-top: 1px solid color-mix(in srgb, var(--color-fg) 18%, transparent);
  padding-top: 3rem;
}

.section-item {
  border-top: 1px solid color-mix(in srgb, var(--color-fg) 22%, transparent);
  padding-top: 1rem;
}

.section-num {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  opacity: 0.7;
}

.section-item h2 {
  font-family: var(--font-display);
  font-size: 1.25rem;
  margin: 0.35rem 0 0.5rem;
}

.site-footer {
  padding: 2rem var(--space-inline);
  border-top: 1px solid color-mix(in srgb, var(--color-fg) 16%, transparent);
  font-size: 0.9rem;
  opacity: 0.82;
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 1rem;
}
"""

    @staticmethod
    def _build_index_html(
        brand: str,
        headline: str,
        summary_line: str,
        primary: Dict[str, Any],
        palette_arch: Dict[str, Any],
    ) -> str:
        safe_brand = brand.replace("<", "&lt;").replace(">", "&gt;")
        safe_headline = headline.replace("<", "&lt;").replace(">", "&gt;")
        safe_summary = summary_line.replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
        section_cards = "\n".join(
            f'        <article class="section-item">\n'
            f'          <span class="section-num">0{i}</span>\n'
            f'          <h2>{sec.replace("<", "&lt;").replace(">", "&gt;")}</h2>\n'
            f'        </article>'
            for i, sec in enumerate(primary["sections"], 1)
        )
        return f"""<!doctype html>
<html lang="th">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{safe_brand} — {primary['style']}</title>
    <meta name="description" content="{safe_summary}" />
    <meta property="og:title" content="{safe_brand} — {primary['style']}" />
    <link rel="stylesheet" href="src/tokens.css" />
    <link rel="stylesheet" href="src/styles.css" />
  </head>
  <body>
    <header class="site-header">
      <a class="brand-mark" href="#top">{safe_brand}</a>
      <nav class="site-nav" aria-label="Primary">
        <a href="#sections">Structure</a>
        <a href="#action">Get Started</a>
      </nav>
    </header>

    <main id="top" class="container">
      <section class="hero" aria-labelledby="hero-heading">
        <p class="eyebrow">{primary['id']} · {palette_arch['style']}</p>
        <h1 id="hero-heading">{safe_headline}</h1>
        <p class="hero-lead">{safe_summary}</p>
        <div class="cta-row" id="action">
          <a class="btn-primary" href="#sections">Explore Structure</a>
        </div>
      </section>

      <section id="sections" class="sections-list" aria-label="Planned sections">
{section_cards}
      </section>
    </main>

    <footer class="site-footer">
      <span>{safe_brand}</span>
      <span>Scaffolded with Landing-page-Master</span>
    </footer>
  </body>
</html>
"""
