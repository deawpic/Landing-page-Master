# DESIGN.md — VOID V1 (`01-void` Cinematic Luxury)

## 1. Creative Direction

- **Archetype:** `01-void` (Cinematic Luxury — faithful adaptation of `prompts/awesome_frontend/01-void.md`)
- **Product:** Futuristic carbon monocoque aero e-bike (`VOID V1`)
- **Mood:** Precision industrial design, generous negative space, dramatic monochrome studio directional lighting, almost invisible navigation

## 2. Color Tokens & Contrast (WCAG 2.2 AA)

| Token | Hex | Role | Contrast on `#080808` |
| :--- | :--- | :--- | :--- |
| `--bg-void` | `#080808` | Deep obsidian canvas | — |
| `--bg-elevated` | `#0E0E10` | Finish stage & demo cart drawer | — |
| `--text-primary` | `#F5F5F4` | Warm white display & body text | 18.36:1 (PASS) |
| `--text-secondary` | `#D4D4D8` | Titanium silver labels & specs | 13.55:1 (PASS) |
| `--text-muted` | `#A1A1AA` | Quiet metadata & hairlines | 7.64:1 (PASS) |

## 3. Avoid List (`01-void`)

- No colorful gradients
- No conventional feature card grids
- No generic SaaS layouts
- No excessive glassmorphism
- No fabricated metrics, testimonials, or real payment processing

## 4. Interactions & Motion Accessibility

- Pinned scroll-driven exploded view (`0%` to `100%`) using GPU-composited `transform` and `opacity`
- Pointer-driven directional key light following the cursor (`pointer: fine` only)
- Magnetic CTA buttons (`pointer: fine` only)
- Metallic finish configurator (`Obsidian Matte`, `Brushed Titanium`, `Raw Aluminum`, `Graphite Satin`)
- Minimalist purchase bar + functional client-side Demo Cart drawer (safe DOM creation, zero `innerHTML`)
- Complete `@media (prefers-reduced-motion: reduce)` fallback
