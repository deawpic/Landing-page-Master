# DESIGN.md — Baan Kiri

- **Vibe Source:** `09-strata` (layout) + `07-nocturne` (palette/type)
- **Layout Highlight:** Horizontal Gallery & Floor Plans
- **Scroll Experience:** Museum-grade horizontal gallery progression with persistent miniature navigation map and keyboard-accessible vertical fallback.

## Color Tokens

| Token | Value | Role |
| :--- | :--- | :--- |
| `--color-bg` | `#F2EEE5` | Primary background surface |
| `--color-fg` | `#252421` | Primary readable foreground |
| `--color-accent` | `#A58B61` | Brand accent / focal highlight |

## WCAG 2.2 AA Contrast Check

| Role | Foreground | Background | Ratio | Status |
| :--- | :--- | :--- | :--- | :--- |
| Charcoal on rice paper | `#252421` | `#F2EEE5` | 13.41:1 | PASS |
| Rice paper on charcoal | `#F2EEE5` | `#252421` | 13.41:1 | PASS |

## Typography

- **Display:** Shippori Mincho / Noto Serif (restrained serif elegance)
- **Body:** Noto Sans / Noto Sans Thai (quiet, airy reading rhythm)
- **Mono:** IBM Plex Mono (dates, coordinates, room sizes)

## Planned Sections

1. Full-Screen Architectural Hero with Scale Ruler
2. Horizontal Exhibition Gallery Scroll (Vertical-to-Horizontal)
3. Interactive Project Monograph & Photo/Blueprint Toggle
4. Interactive SVG Floor Plan Explorer
5. Material Library Close-Ups
6. Private Viewing / Studio Inquiry

## Strict Anti-Slop Avoid List

- rounded glossy real-estate portals
- cluttered badge spam
- heavy drop shadows
- trapped scroll hijacking on mobile
