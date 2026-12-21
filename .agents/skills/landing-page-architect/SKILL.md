---
name: landing-page-architect
description: >-
  Flagship creative direction and conversion architecture skill for Landing-page-Master.
  Routes user briefs across 10 curated awesome-frontend-prompts archetypes, enforces WCAG 2.2 AA,
  AIDA/PAS conversion flow, Anti-Slop discipline, 3-Tier Persona Routing, and the 8 Golden Production Standards.
---

# Landing Page Architect Skill

Flagship domain skill for designing and planning distinctive, conversion-focused, accessible, anti-slop landing pages inside the **Landing-page-Master** agent harness.

---

## 1. Execution Workflow (5 Deterministic Stages)

```mermaid
flowchart TD
    S1["<b>1. Safety & Red Flag Gate</b><br/>Scan brief for phishing, secrets, XSS, scams"] --> S2["<b>2. 1-Turn Intake & Persona Tier</b><br/>Detect Tier 1 / Tier 2 / Tier 3 & clarify only material gaps"]
    S2 --> S3["<b>3. Archetype Routing</b><br/>Match brief to 10 awesome-frontend-prompts archetypes"]
    S3 --> S4["<b>4. Blueprint & Token Synthesis</b><br/>Palette WCAG 2.2 AA, AIDA/PAS sections, Avoid List"]
    S4 --> S5["<b>5. Clean Export & Handoff</b><br/>Mermaid Unicode check, UTF-8 .md to ./output/"]
```

---

## 2. Core Design & Conversion Invariants

1. **1-Turn Grounded Intake**: Never ask vague questionnaires. Infer sensible defaults from the user's brief and ask at most 3 compact questions only when brand identity, primary conversion goal, or audience is missing.
2. **Anti-Slop Commitment**: Every landing page must explicitly declare a visual direction inspired by one of the 10 curated archetypes (`01-void` through `10-synapse`) and enforce its **Avoid List** (no purple AI clichés, no `Lorem ipsum`, no unreplaced `Acme Corp`, no generic card spam).
3. **Conversion Architecture (AIDA / PAS)**:
   - **Above the Fold**: Clear value proposition, visual focal point, single primary CTA.
   - **Proof Without Fabrication**: Use only verified metrics, real testimonials, or clearly labeled fictional demo data (`Grounding Oracle`).
   - **Objection Handling & Action**: Address friction concisely and end with a focused CTA section.
4. **WCAG 2.2 AA Accessibility Baseline**:
   - Normal text contrast $\ge 4.5:1$; large text and UI controls $\ge 3.0:1$ (verified via `LandingPageAuditor.contrast_ratio`).
   - Semantic landmarks (`<header>`, `<nav>`, `<main>`, `<footer>`), single `<h1>`, `alt` attributes on images, keyboard `focus-visible` rings, and `prefers-reduced-motion` fallbacks for all GSAP/WebGL animations.
5. **SEO & Performance Discipline**:
   - Require `<html lang>`, `<title>`, `<meta name="description">`, `<meta name="viewport">`, and OpenGraph `og:title`.
   - Prefer GPU-composited properties (`transform`, `opacity`), responsive media sizing, and lazy loading below the fold.
6. **Adaptive 3-Tier Persona Routing**:
   - **Tier 1 (Expert / Principal Architect)**: Technical depth, animation lifecycle cleanup, Core Web Vitals budgets, and proactive deep-dive offer.
   - **Tier 2 (Builder / Designer-Developer)**: Step-by-step Tailwind CSS v4 tokens, component hierarchy, and subtask breakdown offer.
   - **Tier 3 (Founder / Client)**: Plain business language focusing on brand impression, trust, conversion journey, and objective disclaimers (never guaranteeing 100% conversion or sales).

---

## 3. Archetype Selection Guide

| Archetype | Style | Best Fit |
| :--- | :--- | :--- |
| `01-void` | Cinematic Luxury | Flagship hardware, audio, wearables, 3D product showcases |
| `02-forma` | Swiss Editorial | Creative studios, agencies, portfolios, design magazines |
| `03-orbital` | Sci-Fi Interface | Aerospace, deep tech, cybersecurity, mission telemetry |
| `04-brut` | Neo-Brutalism | Streetwear, bold youth drops, creative campaigns |
| `05-aether` | Organic Minimalism | Skincare, botanical beauty, spas, wellness, sustainable brands |
| `06-velocity` | Motorsport / EV | Automotive, EVs, performance hardware, interactive configurators |
| `07-nocturne` | Japanese Minimalism (Ma) | Boutique hotels, ryokans, fine dining, cafes, quiet luxury |
| `08-frequency` | Experimental Audio | Music festivals, concerts, digital art events, gaming |
| `09-strata` | Architectural Editorial | Architecture practices, real estate, interiors, museums |
| `10-synapse` | Generative Scientific | AI labs, B2B SaaS, fintech, biotech, research & data platforms |

---

## 4. Token Optimization & Clean Output Gate

- **Zero-Test by Default**: Stay in Implementation-Only Mode unless the user explicitly triggers testing.
- **Strict ASCII Ban**: Never draw ASCII boxes, trees, or tables. Use Mermaid (`flowchart TD/LR`, ASCII Node IDs, quoted labels) and GFM Markdown tables.
- **Clean File Gate**: Export blueprints to `./output/<slug>_blueprint.md` (UTF-8). Keep PDF export guidance exclusively in chat responses.
