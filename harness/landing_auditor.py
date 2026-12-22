# -*- coding: utf-8 -*-
"""
Landing Page Static Quality, Accessibility (WCAG 2.2 AA), SEO, Security & Anti-Slop Auditor.

Pure Python (standard library only). Zero external network calls.
Honest reporting: explicitly lists runtime checks NOT run statically (Lighthouse / live browser).
"""

from __future__ import annotations

from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Tuple

from harness.grounding_oracle import GroundingOracle
from harness.red_flag_interceptor import RedFlagInterceptor

SKIP_DIRS = {"node_modules", "dist", "build", ".git", ".next", "__pycache__", ".venv", "venv"}
SOURCE_EXTS = {".html", ".tsx", ".jsx", ".ts", ".js", ".css", ".mjs"}

SLOP_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("Lorem ipsum placeholder text", re.compile(r"\blorem\s+ipsum\b", re.IGNORECASE)),
    ("Generic Acme Corp placeholder", re.compile(r"\bacme\s+corp\b", re.IGNORECASE)),
    ("via.placeholder.com dead image stub", re.compile(r"placeholder\.com", re.IGNORECASE)),
    ("Unresolved TODO comment in shipped UI", re.compile(r"//\s*TODO:|<!--\s*TODO:", re.IGNORECASE)),
]

PURPLE_CLICHE_REGEX = re.compile(
    r"\b(?:from-purple-|via-purple-|to-purple-|from-indigo-|to-indigo-|bg-purple-600|bg-violet-600)\b|"
    r"#(?:7c3aed|8b5cf6|a855f7|6366f1)\b",
    re.IGNORECASE,
)

LAYOUT_THRASH_ANIM_REGEX = re.compile(
    r"(?:@keyframes[\s\S]{0,240}\b(?:top|left|right|bottom|width|height|margin)\s*:)|"
    r"(?:gsap\.(?:to|from|fromTo)\s*\([^)]*\{[^}]*\b(?:top|left|width|height|margin)\s*:)",
    re.IGNORECASE,
)

EMPTY_BUTTON_REGEX = re.compile(r"<button\b([^>]*)>\s*</button>", re.IGNORECASE | re.DOTALL)


class LandingPageAuditor:
    """Deterministic static auditor for landing page repositories and color systems."""

    @staticmethod
    def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
        cleaned = hex_color.strip().lstrip("#")
        if len(cleaned) == 3:
            cleaned = "".join(ch * 2 for ch in cleaned)
        if len(cleaned) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", cleaned):
            raise ValueError(f"Invalid hex color: {hex_color}")
        return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)

    @classmethod
    def relative_luminance(cls, hex_color: str) -> float:
        r, g, b = cls.hex_to_rgb(hex_color)
        channels = []
        for c in (r, g, b):
            srgb = c / 255.0
            channels.append(srgb / 12.92 if srgb <= 0.03928 else ((srgb + 0.055) / 1.055) ** 2.4)
        return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]

    @classmethod
    def contrast_ratio(cls, fg_hex: str, bg_hex: str) -> Dict[str, Any]:
        l1 = cls.relative_luminance(fg_hex)
        l2 = cls.relative_luminance(bg_hex)
        lighter, darker = max(l1, l2), min(l1, l2)
        ratio = round((lighter + 0.05) / (darker + 0.05), 2)
        return {
            "fg": fg_hex,
            "bg": bg_hex,
            "ratio": ratio,
            "aa_normal": ratio >= 4.5,
            "aa_large": ratio >= 3.0,
            "aaa_normal": ratio >= 7.0,
        }

    @classmethod
    def audit_palette(cls, pairs: List[Dict[str, str]]) -> Dict[str, Any]:
        results: List[Dict[str, Any]] = []
        all_aa = True
        for item in pairs:
            role = item.get("role", "Unnamed pair")
            fg = item["fg"]
            bg = item["bg"]
            res = cls.contrast_ratio(fg, bg)
            res["role"] = role
            if not res["aa_normal"]:
                all_aa = False
            results.append(res)
        return {"passed": all_aa, "pairs": results}

    @classmethod
    def audit_directory(
        cls,
        target_dir: Path | str,
        archetype_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        root = Path(target_dir).resolve()
        if not root.exists() or not root.is_dir():
            return {
                "passed": False,
                "score": 0,
                "error": f"Directory not found: {root}",
                "checks_passed": [],
                "checks_failed": [f"Target directory missing: {root}"],
                "checks_not_run": [],
                "findings": [],
            }

        files: List[Path] = []
        for p in root.rglob("*"):
            if any(part in SKIP_DIRS for part in p.parts):
                continue
            if p.is_file() and p.suffix.lower() in SOURCE_EXTS:
                files.append(p)

        checks_passed: List[str] = []
        checks_failed: List[str] = []
        findings: List[Dict[str, Any]] = []
        all_imports: List[str] = []
        uses_motion = False
        has_reduced_motion = False
        has_font_tokens = False
        html_docs: List[Tuple[Path, str]] = []
        has_landmarks = {"main": False, "header": False, "nav": False}

        for fp in files:
            rel = str(fp.relative_to(root))
            try:
                content = fp.read_text(encoding="utf-8", errors="replace")
            except Exception as exc:
                findings.append({"axis": "IO", "severity": "MEDIUM", "file": rel, "message": f"Could not read file: {exc}"})
                continue

            # 1. Security / Red Flag scan
            rf = RedFlagInterceptor.scan_text(content, source_label=rel)
            if rf["triggered"]:
                for flag in rf["flags"]:
                    findings.append(
                        {
                            "axis": "SECURITY",
                            "severity": flag["severity"],
                            "file": rel,
                            "message": f"{flag['category']}: {flag['description']} ({flag['match_preview']})",
                        }
                    )

            # 2. Anti-slop v2 scan
            for label, pat in SLOP_PATTERNS:
                if pat.search(content):
                    findings.append({"axis": "ANTI_SLOP", "severity": "MEDIUM", "file": rel, "message": label})

            if archetype_id != "08-frequency" and PURPLE_CLICHE_REGEX.search(content):
                findings.append(
                    {
                        "axis": "ANTI_SLOP",
                        "severity": "MEDIUM",
                        "file": rel,
                        "message": "AI-cliche purple/indigo gradient token detected outside 08-frequency archetype",
                    }
                )

            if fp.suffix.lower() in {".css", ".ts", ".tsx", ".js", ".jsx"}:
                if "font-family" in content or "--font-" in content:
                    has_font_tokens = True
                if LAYOUT_THRASH_ANIM_REGEX.search(content):
                    findings.append(
                        {
                            "axis": "MOTION_PERF",
                            "severity": "MEDIUM",
                            "file": rel,
                            "message": "Animation appears to mutate layout property (top/left/width/height/margin); prefer transform/opacity",
                        }
                    )

            # 3. Accessibility img alt & empty button check (HTML/JSX/TSX)
            if fp.suffix.lower() in {".html", ".tsx", ".jsx"}:
                for m in re.finditer(r"<img\b([^>]*)>", content, re.IGNORECASE | re.DOTALL):
                    attrs = m.group(1)
                    if not re.search(r"\balt\s*=", attrs, re.IGNORECASE):
                        findings.append(
                            {"axis": "A11Y", "severity": "HIGH", "file": rel, "message": "<img> missing alt attribute"}
                        )
                for bm in EMPTY_BUTTON_REGEX.finditer(content):
                    battrs = bm.group(1)
                    if not re.search(r"\baria-label\s*=", battrs, re.IGNORECASE):
                        findings.append(
                            {
                                "axis": "A11Y",
                                "severity": "HIGH",
                                "file": rel,
                                "message": "Empty <button> missing aria-label attribute",
                            }
                        )
                if re.search(r"<main\b", content, re.IGNORECASE):
                    has_landmarks["main"] = True
                if re.search(r"<header\b", content, re.IGNORECASE):
                    has_landmarks["header"] = True
                if re.search(r"<nav\b", content, re.IGNORECASE):
                    has_landmarks["nav"] = True

            # 4. Motion / reduced-motion detection
            if re.search(r"\b(gsap|ScrollTrigger|framer-motion|@keyframes|animation:)\b", content):
                uses_motion = True
            if "prefers-reduced-motion" in content or "useReducedMotion" in content:
                has_reduced_motion = True

            # 5. Imports extraction for dependency grounding
            if fp.suffix.lower() in {".ts", ".tsx", ".js", ".jsx", ".mjs"}:
                all_imports.extend(GroundingOracle.extract_bare_imports(content))

            # 6. Collect HTML files for SEO checks
            if fp.suffix.lower() == ".html":
                html_docs.append((fp, content))

        # Check Security outcome
        sec_issues = [f for f in findings if f["axis"] == "SECURITY"]
        if sec_issues:
            checks_failed.append(f"Security / Red Flags ({len(sec_issues)} issue(s))")
        else:
            checks_passed.append("Security / Red Flag scan")

        # Check Anti-slop outcome
        slop_issues = [f for f in findings if f["axis"] == "ANTI_SLOP"]
        if slop_issues:
            checks_failed.append(f"Anti-Slop hygiene ({len(slop_issues)} placeholder(s))")
        else:
            checks_passed.append("Anti-Slop hygiene")

        # Check SEO on index.html (or first HTML file)
        if html_docs:
            html_path, html_text = html_docs[0]
            rel_html = str(html_path.relative_to(root))
            h1_count = len(re.findall(r"<h1\b", html_text, re.IGNORECASE))
            seo_requirements = [
                ("<html lang=...>", bool(re.search(r"<html\b[^>]*\blang\s*=", html_text, re.IGNORECASE))),
                ("<title>", bool(re.search(r"<title>[^<]+</title>", html_text, re.IGNORECASE))),
                ('<meta name="viewport">', bool(re.search(r'<meta\b[^>]*name=["\']viewport["\']', html_text, re.IGNORECASE))),
                ('<meta name="description">', bool(re.search(r'<meta\b[^>]*name=["\']description["\']', html_text, re.IGNORECASE))),
                ('OpenGraph og:title', bool(re.search(r'property=["\']og:title["\']', html_text, re.IGNORECASE))),
                ("single <h1>", h1_count == 1),
            ]
            seo_missing = [name for name, ok in seo_requirements if not ok]
            if seo_missing:
                checks_failed.append(f"SEO metadata ({len(seo_missing)} missing in {rel_html})")
                for missing_item in seo_missing:
                    findings.append(
                        {"axis": "SEO", "severity": "MEDIUM", "file": rel_html, "message": f"Missing {missing_item}"}
                    )
            else:
                checks_passed.append(f"SEO metadata ({rel_html})")
        else:
            checks_failed.append("SEO metadata (no .html file found)")

        # Check Accessibility landmarks & reduced motion
        a11y_img_issues = [f for f in findings if f["axis"] == "A11Y"]
        if a11y_img_issues:
            checks_failed.append(f"A11y image alt attributes ({len(a11y_img_issues)} missing)")
        else:
            checks_passed.append("A11y image alt attributes")

        if any(has_landmarks.values()):
            checks_passed.append("Semantic landmarks detected")
        else:
            checks_failed.append("Semantic landmarks (<main>/<header>/<nav>) missing")
            findings.append(
                {"axis": "A11Y", "severity": "MEDIUM", "file": ".", "message": "No semantic <main>, <header>, or <nav> landmarks found"}
            )

        if uses_motion and not has_reduced_motion:
            checks_failed.append("Motion accessibility (prefers-reduced-motion missing)")
            findings.append(
                {
                    "axis": "A11Y",
                    "severity": "HIGH",
                    "file": ".",
                    "message": "Animations detected without prefers-reduced-motion / useReducedMotion guard",
                }
            )
        else:
            checks_passed.append("Motion accessibility (prefers-reduced-motion)")

        motion_perf_issues = [f for f in findings if f["axis"] == "MOTION_PERF"]
        if motion_perf_issues:
            checks_failed.append(f"Motion compositor hygiene ({len(motion_perf_issues)} layout-thrashing rule(s))")
        else:
            checks_passed.append("Motion compositor hygiene")

        if has_font_tokens:
            checks_passed.append("Typography tokens defined")
        else:
            findings.append(
                {
                    "axis": "ANTI_SLOP",
                    "severity": "LOW",
                    "file": ".",
                    "message": "No explicit font-family or --font-* tokens detected (consider intentional display/body pairing)",
                }
            )

        # Check Dependency Grounding against package.json
        pkg_res = GroundingOracle.verify_package_dependencies(all_imports, root / "package.json")
        if pkg_res["checked"]:
            if pkg_res["passed"]:
                checks_passed.append("Dependency grounding (package.json)")
            else:
                checks_failed.append(f"Dependency grounding ({len(pkg_res['missing_packages'])} undeclared)")
                for pkg in pkg_res["missing_packages"]:
                    findings.append(
                        {
                            "axis": "GROUNDING",
                            "severity": "HIGH",
                            "file": "package.json",
                            "message": f"Phantom/undeclared imported npm package: {pkg}",
                        }
                    )

        total_checks = len(checks_passed) + len(checks_failed)
        score = int(round((len(checks_passed) / total_checks) * 100)) if total_checks else 0
        has_critical_or_high = any(f["severity"] in ("CRITICAL", "HIGH") for f in findings)

        checks_not_run = [
            "Mandatory Browser & Vision Visual Self-Audit Loop NOT replaced by static checks: inspect Desktop (1440px) and Mobile (375px) screenshots for grid asymmetry, typography scale, negative space, alignment/overlap, and mobile overflow",
            "Runtime Lighthouse / Core Web Vitals (LCP, INP, CLS) measurement & console error check (requires live browser)",
            "Live computed CSS contrast inspection across responsive viewports",
        ]

        return {
            "passed": (len(checks_failed) == 0) and not has_critical_or_high,
            "score": score,
            "target_dir": str(root),
            "files_scanned": len(files),
            "checks_passed": checks_passed,
            "checks_failed": checks_failed,
            "checks_not_run": checks_not_run,
            "findings": findings,
        }
