# -*- coding: utf-8 -*-
"""
Creative Archetype Prompt Router & Landing Page Blueprint Synthesizer.

Connects:
- ohmiler/awesome-frontend-prompts local catalog (10 creative archetypes)
- Pillar 5: Red Flag Interceptor (early-exit before routing/caching)
- Pillar 6: Tier-0 Dual-Layer Cache (L1 LRU + L2 SQLite WAL + zlib)
- Pillar 7: Adaptive 3-Tier Persona Routing & Proactive Evidence-on-Demand
- Pillar 1 & 2: Mermaid Unicode Guardian + Clean Markdown-Native Export
- WCAG 2.2 AA Contrast Verification via LandingPageAuditor
"""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any, Dict, List, Optional

from harness import PROJECT_ROOT
from harness.cache import DualLayerCache
from harness.document import audit_document_formatting, export_markdown_document
from harness.grounding_oracle import GroundingOracle
from harness.landing_auditor import LandingPageAuditor
from harness.mermaid_guardian import MermaidUnicodeGuardian
from harness.red_flag_interceptor import RedFlagInterceptor

DEFAULT_CATALOG_PATH = Path(__file__).resolve().parent / "prompt_catalog.json"

TIER_PROFILES: Dict[int, Dict[str, str]] = {
    1: {
        "name": "Tier 1 — Expert / Principal Frontend Architect",
        "tone": "Peer-to-peer, technical, concise; emphasizes architecture, perf budgets, Core Web Vitals, GLSL/GSAP lifecycle cleanup, and WCAG 2.2 AA invariants.",
        "footer": "**Proactive Deep-Dive Offer:** ต้องการให้ลงลึกสเปก `WebGL/GSAP ScrollTrigger` lifecycle, Core Web Vitals budget, หรือ JSON Schema ของ Design Tokens เพิ่มเติมหรือไม่?",
    },
    2: {
        "name": "Tier 2 — Builder / Designer-Developer",
        "tone": "Structured mentorship style; step-by-step section breakdown, Tailwind CSS v4 tokens, component hierarchy, and clear implementation checklist.",
        "footer": "**Proactive Deep-Dive Offer:** ต้องการให้แตกเป็น Atomic Subtasks สำหรับ `harness/cli.py` หรือสร้างไฟล์ `DESIGN.md` และโครงสร้าง React/Vite เริ่มต้นหรือไม่?",
    },
    3: {
        "name": "Tier 3 — Founder / Client / Non-Technical",
        "tone": "Clear, empathetic, jargon-free business language focusing on brand feel, customer trust, conversion flow, and practical launch considerations.",
        "footer": (
            "**หมายเหตุและข้อจำกัด (Objectivity Disclaimer):** แผนออกแบบและโครงสร้าง Conversion นี้อิงตามหลักการ UX/UI และ CRO มาตรฐาน "
            "ผลลัพธ์ด้านยอดขายหรืออัตราการเปลี่ยนเป็นลูกค้าขึ้นอยู่กับคุณภาพสินค้า ราคา กลุ่มเป้าหมาย และการทดสอบจริง (ไม่สามารถรับประกันผลลัพธ์ 100% ล่วงหน้าได้)"
        ),
    },
}


class LandingPagePromptRouter:
    """Routes user briefs to the best awesome-frontend-prompts archetype and synthesizes compliant blueprints."""

    def __init__(
        self,
        catalog_path: Optional[Path] = None,
        cache: Optional[DualLayerCache] = None,
    ):
        self.catalog_path = Path(catalog_path) if catalog_path else DEFAULT_CATALOG_PATH
        self.cache = cache or DualLayerCache()
        self.oracle = GroundingOracle(cache_instance=self.cache)
        self.catalog: List[Dict[str, Any]] = self._load_catalog()
        self._by_id: Dict[str, Dict[str, Any]] = {entry["id"]: entry for entry in self.catalog}

    def _load_catalog(self) -> List[Dict[str, Any]]:
        if not self.catalog_path.exists():
            raise FileNotFoundError(f"Prompt catalog not found: {self.catalog_path}")
        return json.loads(self.catalog_path.read_text(encoding="utf-8"))

    def list_archetypes(self) -> List[Dict[str, Any]]:
        return list(self.catalog)

    def get_archetype(self, archetype_id: str) -> Optional[Dict[str, Any]]:
        key = archetype_id.strip().lower()
        if key in self._by_id:
            return self._by_id[key]
        for entry in self.catalog:
            if entry["name"].lower() == key or entry["id"].endswith(f"-{key}"):
                return entry
        return None

    def load_reference_prompt_text(self, archetype_id: str) -> str:
        entry = self.get_archetype(archetype_id)
        if not entry:
            return ""
        rel_path = entry.get("prompt_file", "")
        full_path = PROJECT_ROOT / rel_path
        if full_path.exists():
            return full_path.read_text(encoding="utf-8")
        return ""

    @staticmethod
    def detect_persona_tier(brief: str, explicit_tier: Optional[int] = None) -> Dict[str, Any]:
        if explicit_tier in (1, 2, 3):
            return {"tier": explicit_tier, **TIER_PROFILES[explicit_tier]}

        lower = brief.lower()
        expert_signals = (
            "glsl", "shader", "core web vitals", "lcp", "inp", "cls", "react three fiber",
            "scrolltrigger", "architect", "wcag 2.2", "bundle size", "lighthouse", "hydration",
        )
        builder_signals = (
            "tailwind", "component", "react", "next.js", "vite", "typescript", "gsap",
            "design token", "figma", "wireframe", "prompt",
        )
        if any(sig in lower for sig in expert_signals):
            tier = 1
        elif any(sig in lower for sig in builder_signals):
            tier = 2
        else:
            tier = 3
        return {"tier": tier, **TIER_PROFILES[tier]}

    def route_archetype(
        self,
        brief: str,
        preferred_archetype: Optional[str] = None,
    ) -> Dict[str, Any]:
        # Pillar 5: Early-Exit Red Flag Interceptor
        red_flag = RedFlagInterceptor.scan_text(brief, source_label="user_brief")
        if red_flag["triggered"]:
            return {
                "blocked": True,
                "red_flag": red_flag,
                "primary_archetype": None,
                "secondary_archetype": None,
                "match_score": 0,
                "rationale": red_flag["message"],
                "recommended_skills": ["anti-hallucination-guardian"],
            }

        # Explicit override if valid
        if preferred_archetype:
            forced = self.get_archetype(preferred_archetype)
            if forced:
                return {
                    "blocked": False,
                    "red_flag": red_flag,
                    "primary_archetype": forced,
                    "secondary_archetype": None,
                    "match_score": 100,
                    "confidence": "explicit_override",
                    "rationale": f"User explicitly selected archetype {forced['id']} ({forced['name']} — {forced['style']}).",
                    "recommended_skills": forced.get("skills", []),
                }

        brief_lower = brief.lower()
        scored: List[tuple[int, Dict[str, Any], List[str]]] = []

        for entry in self.catalog:
            score = 0
            reasons: List[str] = []

            if entry["name"].lower() in brief_lower or entry["id"] in brief_lower:
                score += 10
                reasons.append(f"name:{entry['name']}")

            for kw in entry.get("keywords", []):
                if kw.lower() in brief_lower:
                    score += 3 if any(ord(c) > 127 for c in kw) else 2
                    reasons.append(f"kw:{kw}")

            for ind in entry.get("industries", []):
                if ind.lower() in brief_lower:
                    score += 4
                    reasons.append(f"ind:{ind}")

            if entry["style"].lower() in brief_lower:
                score += 5
                reasons.append(f"style:{entry['style']}")

            scored.append((score, entry, reasons))

        scored.sort(key=lambda item: (-item[0], item[1]["id"]))
        top_score, primary, primary_reasons = scored[0]
        _, secondary, _ = scored[1]

        if top_score == 0:
            # Conservative fallback: 10-synapse for software/tech cues, else 02-forma
            if any(t in brief_lower for t in ("app", "software", "tech", "web", "ระบบ", "เว็บ")):
                primary = self._by_id["10-synapse"]
            else:
                primary = self._by_id["02-forma"]
            confidence = "fallback_default"
            rationale = (
                f"No strong keyword signal matched; selected conservative default "
                f"{primary['id']} ({primary['name']} — {primary['style']})."
            )
        else:
            confidence = "high" if top_score >= 6 else "medium"
            rationale = (
                f"Matched {primary['id']} ({primary['name']} — {primary['style']}) "
                f"with score {top_score} via: {', '.join(primary_reasons[:6])}."
            )

        return {
            "blocked": False,
            "red_flag": red_flag,
            "primary_archetype": primary,
            "secondary_archetype": secondary,
            "match_score": top_score,
            "confidence": confidence,
            "rationale": rationale,
            "recommended_skills": primary.get("skills", []),
        }

    def synthesize_blueprint(
        self,
        brief: str,
        brand_name: str = "",
        preferred_archetype: Optional[str] = None,
        palette_from: Optional[str] = None,
        explicit_tier: Optional[int] = None,
        stack_preference: str = "React + TypeScript + Vite + Tailwind CSS + GSAP",
        export_to_output: bool = False,
    ) -> Dict[str, Any]:
        # Pillar 5: Always run Red Flag Interceptor before cache lookup or generation
        red_flag = RedFlagInterceptor.scan_text(brief, source_label="user_brief")
        if red_flag["triggered"]:
            return {
                "blocked": True,
                "cache_hit": False,
                "red_flag": red_flag,
                "markdown": "",
                "exported_path": None,
            }

        cache_key = DualLayerCache.generate_cache_key(
            provider="landing_page_router",
            tool_name="synthesize_blueprint",
            args={
                "brief": brief.strip(),
                "brand_name": brand_name.strip(),
                "preferred_archetype": preferred_archetype or "",
                "palette_from": palette_from or "",
                "explicit_tier": explicit_tier or 0,
                "stack_preference": stack_preference.strip(),
            },
        )
        cached = self.cache.get(cache_key)
        if cached is not None:
            result = dict(cached)
            result["cache_hit"] = True
            if export_to_output and not result.get("exported_path"):
                slug = self._slugify(brand_name or result["primary_archetype"]["name"])
                out_path = export_markdown_document(
                    title=f"Landing Page Blueprint: {brand_name or result['primary_archetype']['name']}",
                    markdown_content=result["markdown"],
                    filename=f"{slug}_blueprint.md",
                    include_pdf_guidance=False,
                )
                result["exported_path"] = str(out_path)
            return result

        routing = self.route_archetype(brief, preferred_archetype=preferred_archetype)
        primary = routing["primary_archetype"]
        secondary = routing["secondary_archetype"]
        palette_arch = primary
        if palette_from:
            found_pal = self.get_archetype(palette_from)
            if not found_pal:
                raise ValueError(f"Unknown palette archetype for Vibe Mixing: {palette_from}")
            palette_arch = found_pal
        is_mixed = palette_arch["id"] != primary["id"]
        tier_info = self.detect_persona_tier(brief, explicit_tier=explicit_tier)
        palette_audit = LandingPageAuditor.audit_palette(palette_arch.get("contrast_pairs", []))
        resolved_brand = brand_name.strip() or f"{primary['name']} Concept"
        ref_prompt = self.load_reference_prompt_text(primary["id"])

        contrast_rows = "\n".join(
            f"| {p['role']} | `{p['fg']}` | `{p['bg']}` | {p['ratio']}:1 | "
            f"{'PASS' if p['aa_normal'] else 'LARGE_ONLY' if p['aa_large'] else 'FAIL'} |"
            for p in palette_audit["pairs"]
        )
        palette_list = ", ".join(f"`{hx}`" for hx in palette_arch["palette"])
        sections_md = "\n".join(f"{idx}. {sec}" for idx, sec in enumerate(primary["sections"], 1))
        avoid_md = "\n".join(f"- {item}" for item in primary["avoid_list"])
        combined_skills = list(dict.fromkeys(primary["skills"] + (palette_arch["skills"] if is_mixed else [])))
        skills_rows = "\n".join(
            f"| `{sk}` | `.agents/skills/{sk}/SKILL.md` |"
            for sk in combined_skills
        )

        # Build Mermaid User Journey Flowchart (strictly ASCII Node IDs + double-quoted labels)
        section_nodes = [
            f'    Sec_{i}["{i}. {sec.replace(chr(34), chr(39))}"]'
            for i, sec in enumerate(primary["sections"], 1)
        ]
        section_edges = [f"    Sec_{i} --> Sec_{i + 1}" for i in range(1, len(primary["sections"]))]
        mermaid_journey = "\n".join(
            [
                "```mermaid",
                "flowchart TD",
                '    Start["<b>Entry & Hero Attention</b><br/>(AIDA: Attention)"] --> Sec_1',
                *section_nodes,
                *section_edges,
                f'    Sec_{len(primary["sections"])} --> CTA["<b>Primary Conversion Action</b><br/>(AIDA: Action / WCAG 2.2 AA)"]',
                "```",
            ]
        )

        secondary_note = (
            f"`{palette_arch['id']}` ({palette_arch['name']} — Palette & Typography Mix)"
            if is_mixed
            else (
                f"`{secondary['id']}` ({secondary['name']} — {secondary['style']})"
                if secondary
                else "None (explicit override)"
            )
        )
        vibe_mix_label = (
            f"MIXED: `{primary['id']}` (Layout) + `{palette_arch['id']}` (Palette/Type)"
            if is_mixed
            else f"SINGLE: `{primary['id']}`"
        )

        markdown_lines = [
            f"## 1. Executive Summary & Archetype Routing",
            "",
            "| Attribute | Value |",
            "| :--- | :--- |",
            f"| **Brand / Project** | {resolved_brand} |",
            f"| **Primary Archetype** | `{primary['id']}` — **{primary['name']}** ({primary['style']}) |",
            f"| **Vibe Mode** | {vibe_mix_label} |",
            f"| **Secondary Reference** | {secondary_note} |",
            f"| **Routing Confidence** | `{routing['confidence']}` (Score: {routing['match_score']}) |",
            f"| **Persona Routing** | {tier_info['name']} |",
            f"| **Preferred Tech Stack** | `{stack_preference}` |",
            f"| **Reference Source** | `{primary['prompt_file']}` (from `ohmiler/awesome-frontend-prompts`) |",
            "",
            f"**User Brief:** {brief.strip()}",
            "",
            f"**Routing Rationale:** {routing['rationale']}",
            "",
            f"**Tone & Output Adaptation:** {tier_info['tone']}",
            "",
            "---",
            "",
            "## 2. Landing Page Section Flow (Mermaid)",
            "",
            mermaid_journey,
            "",
            "---",
            "",
            "## 3. Design Tokens & WCAG 2.2 AA Contrast Verification",
            "",
            f"**Palette:** {palette_list}",
            "",
            "| Role | Foreground | Background | Ratio | WCAG 2.2 AA |",
            "| :--- | :--- | :--- | :--- | :--- |",
            contrast_rows,
            "",
            f"- **Display Typography:** {palette_arch['typography']['display']}",
            f"- **Body Typography:** {palette_arch['typography']['body']}",
            f"- **Monospace / Meta Typography:** {palette_arch['typography']['mono']}",
            "",
            "---",
            "",
            "## 4. Bespoke Build Prompt (awesome-frontend-prompts Format)",
            "",
            "```text",
            f"Build a distinctive, high-converting landing page for \"{resolved_brand}\".",
            "",
            "USER REQUIREMENT",
            f"{brief.strip()}",
            "",
            f"ART DIRECTION (Inspired by {primary['id']} — {primary['name']} / {primary['style']})",
            f"Highlight: {primary['highlight']}",
            f"Scroll Experience: {primary['scroll_experience']}",
            (
                f"Vibe Mix: Combine {primary['id']} structure/motion with {palette_arch['id']} palette & typography."
                if is_mixed
                else f"Vibe Mode: Pure {primary['id']} art direction."
            ),
            "",
            "VISUAL IDENTITY",
            f"- Color Palette: {', '.join(palette_arch['palette'])}",
            f"- Display Font: {palette_arch['typography']['display']}",
            f"- Body Font: {palette_arch['typography']['body']}",
            f"- Mono Font: {palette_arch['typography']['mono']}",
            "",
            "CONTENT SECTIONS (AIDA / PAS Conversion Flow)",
            *[f"{i}. {s}" for i, s in enumerate(primary["sections"], 1)],
            "",
            "CONVERSION, SEO & ACCESSIBILITY INVARIANTS",
            "- Semantic HTML5 (<header>, <main>, <nav>, <footer>) with a single <h1>.",
            "- Complete SEO metadata (<title>, meta description, viewport, og:title, html lang).",
            "- WCAG 2.2 AA contrast >= 4.5:1 for normal text and >= 3:1 for large text/controls.",
            "- Full prefers-reduced-motion fallback for every scroll/animation effect.",
            "- Zero lorem ipsum, zero fabricated stats/testimonials, zero hardcoded secrets.",
            "",
            "TECHNOLOGY STACK",
            f"{stack_preference} (Reference archetype stack: {', '.join(primary['stack'])})",
            "",
            "STRICT ANTI-SLOP AVOID LIST",
            *[f"- {a}" for a in primary["avoid_list"]],
            "```",
            "",
            "---",
            "",
            "## 5. Planned Page Sections",
            "",
            sections_md,
            "",
            "### Anti-Slop Avoid List",
            "",
            avoid_md,
            "",
            "---",
            "",
            "## 6. Activated Specialist Skills Matrix",
            "",
            "| Skill | Local Path |",
            "| :--- | :--- |",
            skills_rows,
            "",
            "---",
            "",
            "## 7. Next Steps & Guidance",
            "",
            tier_info["footer"],
            "",
            f"> Reference prompt file verified locally: `{primary['prompt_file']}` ({len(ref_prompt)} chars).",
        ]

        markdown = "\n".join(markdown_lines).strip()
        healed = MermaidUnicodeGuardian.audit_markdown_text(markdown)
        markdown = healed["sanitized_markdown"]
        doc_audit = audit_document_formatting(markdown, check_clean_file_gate=True)
        oracle_audit = self.oracle.audit_response(markdown)

        payload: Dict[str, Any] = {
            "blocked": False,
            "cache_hit": False,
            "brand_name": resolved_brand,
            "primary_archetype": primary,
            "palette_archetype": palette_arch,
            "vibe_mixed": is_mixed,
            "secondary_archetype": secondary,
            "match_score": routing["match_score"],
            "confidence": routing["confidence"],
            "rationale": routing["rationale"],
            "persona_tier": tier_info,
            "palette_audit": palette_audit,
            "document_audit": doc_audit,
            "oracle_audit": oracle_audit,
            "markdown": markdown,
            "exported_path": None,
        }

        estimated_tokens = max(200, len(markdown) // 4)
        self.cache.set(
            cache_key=cache_key,
            data=payload,
            tag=f"blueprint:{primary['id']}",
            query_raw=brief[:200],
            estimated_tokens=estimated_tokens,
        )

        if export_to_output:
            slug = self._slugify(resolved_brand)
            out_path = export_markdown_document(
                title=f"Landing Page Blueprint: {resolved_brand}",
                markdown_content=markdown,
                filename=f"{slug}_blueprint.md",
                include_pdf_guidance=False,
            )
            payload["exported_path"] = str(out_path)

        return payload

    @staticmethod
    def _slugify(value: str) -> str:
        ascii_slug = re.sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
        return ascii_slug[:48] if ascii_slug else "landing-page"
