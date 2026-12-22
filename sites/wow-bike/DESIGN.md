# DESIGN.md — WOW BIKE

- **Vibe Source:** `01-void` (VOID — Cinematic Luxury Dark)
- **Raw Archetype Spec:** `prompts/awesome_frontend/01-void.md` (read in full before editing layout)
- **Layout Highlight:** Studio-lit folding bike floating over oversized `FOLD THE VOID` editorial typography, pointer-driven lighting, scroll-synchronized exploded engineering view, interactive finish configurator & demo cart
- **Scroll Experience:** Continuous pinned storytelling sequence (Emerge → Exploded View → Annotations → Acoustic Hub → Configurator) with instant state buttons & `prefers-reduced-motion` fallback

## Color Tokens

| Token | Value | Role |
| :--- | :--- | :--- |
| `--color-bg` | `#080808` | Deep obsidian canvas background |
| `--color-surface` | `#111113` | Subtle brushed dark elevated surface |
| `--color-fg` | `#F5F5F4` | Warm white primary typography |
| `--color-silver` | `#D4D4D8` | Titanium silver secondary display / rims |
| `--color-muted` | `#A1A1AA` | Technical metadata & secondary copy |
| `--color-hairline` | `rgba(212, 212, 216, 0.14)` | Thin technical annotation lines |
| `--color-cta-bg` | `#F5F5F4` | Primary high-contrast CTA button fill |
| `--color-cta-fg` | `#080808` | Primary CTA button text |

## WCAG 2.2 AA Contrast Check

| Role | Foreground | Background | Ratio | Status |
| :--- | :--- | :--- | :--- | :--- |
| Primary text on obsidian | `#F5F5F4` | `#080808` | 18.67:1 | PASS |
| Titanium silver on obsidian | `#D4D4D8` | `#080808` | 13.73:1 | PASS |
| Muted meta on obsidian | `#A1A1AA` | `#080808` | 7.64:1 | PASS |
| Primary CTA text | `#080808` | `#F5F5F4` | 18.67:1 | PASS |

## Typography

- **Display:** `"Space Grotesk"`, `"IBM Plex Sans Thai"`, sans-serif (`clamp(3.2rem, 13.5vw, 13rem)`, tight tracking `-0.045em`)
- **Body:** `"IBM Plex Sans Thai"`, `system-ui`, sans-serif (`line-height: 1.7`)
- **Mono:** `"JetBrains Mono"`, `ui-monospace`, monospace (`tabular-nums`, uppercase tracking `0.12em`)

## Planned Sections

1. **Step 1 — Hero Experience:** Almost-invisible nav, directional cursor lighting, oversized `FOLD THE VOID` typography behind the procedural studio-lit folding bike, thin annotation ticks, single primary CTA (`Pre-order`)
2. **Step 2 — Pinned Scroll Storytelling:** Emerge → Exploded engineering view (frame parts separate smoothly via `transform`) → technical callouts → Assembled / Exploded / Folded switcher
3. **Step 3 — Precision Specs & Asymmetric Editorial Band:** Hairline-divided specification ledger (`[Demo Data]`), hinge tension schematic, and interactive acoustic freehub soundwave canvas
4. **Step 4 — Finish Configurator, Demo Cart, Test Ride / Contact & Footer:** Live color swatches (`Obsidian Matte`, `Raw Titanium`, `Graphite Bronze`), slide-over demo bag drawer, accessible booking/inquiry form, and minimalist footer

## Strict Anti-Slop Avoid List

- No purple/blue AI gradients or neon glows
- No conventional 3-column equal SaaS feature cards
- No nested cards inside cards or excessive glassmorphism
- No fabricated customer reviews, fake phone numbers, or unlabelled mock metrics (mark prototype figures `[Demo Data]`)
- Animate only compositor-friendly `transform` and `opacity` with full `prefers-reduced-motion` support
