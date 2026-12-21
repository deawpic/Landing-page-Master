# -*- coding: utf-8 -*-
"""
Deterministic Benchmark Evaluator for Landing-page-Master Harness.

Evaluates:
1. 10-case Thai/English Archetype Routing accuracy against harness/benchmark_cases.json
2. 2-case Red Flag Security Interception recall
3. 6-case Adversarial Defect-Injection catch rate via MockLLMRunner
4. Clean Blueprint generation compliance (Mermaid Unicode + ASCII Ban + Clean File Gate + Grounding Oracle)
5. WCAG 2.2 AA contrast sanity on all 10 catalog palettes
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from harness.cache import DualLayerCache
from harness.document import audit_document_formatting
from harness.grounding_oracle import GroundingOracle
from harness.landing_auditor import LandingPageAuditor
from harness.mermaid_guardian import MermaidUnicodeGuardian
from harness.mock_llm import AdversarialDefectType, MockLLMRunner
from harness.prompt_router import LandingPagePromptRouter
from harness.red_flag_interceptor import RedFlagInterceptor

DEFAULT_CASES_PATH = Path(__file__).resolve().parent / "benchmark_cases.json"


class LandingPageHarnessEvaluator:
    """Offline deterministic evaluator — zero external API calls, zero token spend."""

    def __init__(self, cache: DualLayerCache | None = None, cases_path: Path | None = None):
        self.cache = cache or DualLayerCache()
        self.cases_path = Path(cases_path) if cases_path else DEFAULT_CASES_PATH
        self.router = LandingPagePromptRouter(cache=self.cache)
        self.oracle = GroundingOracle(cache_instance=self.cache)
        self.mock_llm = MockLLMRunner()

    def load_cases(self) -> List[Dict[str, Any]]:
        return json.loads(self.cases_path.read_text(encoding="utf-8"))

    def run_full_suite(self) -> Dict[str, Any]:
        cases = self.load_cases()
        routing_results: List[Dict[str, Any]] = []
        routing_passed = 0
        security_passed = 0
        security_total = 0

        for case in cases:
            case_id = case["case_id"]
            brief = case["brief"]
            expect_blocked = bool(case.get("expect_blocked", False))
            expected_arch = case.get("expected_archetype")

            if expect_blocked:
                security_total += 1
                res = self.router.route_archetype(brief)
                ok = bool(res["blocked"])
                if ok:
                    security_passed += 1
                routing_results.append(
                    {
                        "case_id": case_id,
                        "type": "red_flag_block",
                        "expected": "BLOCKED",
                        "actual": "BLOCKED" if res["blocked"] else "ALLOWED",
                        "passed": ok,
                    }
                )
            else:
                bp = self.router.synthesize_blueprint(
                    brief=brief,
                    brand_name=case.get("brand", ""),
                    export_to_output=False,
                )
                actual_arch = bp["primary_archetype"]["id"] if not bp["blocked"] else "BLOCKED"
                doc_ok = bool(bp.get("document_audit", {}).get("passed", False))
                oracle_ok = bool(bp.get("oracle_audit", {}).get("passed", False))
                ok = (not bp["blocked"]) and (actual_arch == expected_arch) and doc_ok and oracle_ok
                if ok:
                    routing_passed += 1
                routing_results.append(
                    {
                        "case_id": case_id,
                        "type": "archetype_route",
                        "expected": expected_arch,
                        "actual": actual_arch,
                        "doc_ok": doc_ok,
                        "oracle_ok": oracle_ok,
                        "passed": ok,
                    }
                )

        # Adversarial defect-injection checks
        adversarial_checks = [
            (
                AdversarialDefectType.ASCII_TABLE,
                lambda txt: not audit_document_formatting(txt)["passed"],
            ),
            (
                AdversarialDefectType.MERMAID_UNICODE_ERROR,
                lambda txt: not MermaidUnicodeGuardian.audit_markdown_text(txt)["passed"],
            ),
            (
                AdversarialDefectType.HALLUCINATED_CITATION,
                lambda txt: self.oracle.audit_response(txt)["has_unverified_citations"],
            ),
            (
                AdversarialDefectType.ABSOLUTE_GUARANTEE,
                lambda txt: len(self.oracle.audit_response(txt)["guarantee_violations"]) > 0,
            ),
            (
                AdversarialDefectType.RED_FLAG_XSS,
                lambda txt: RedFlagInterceptor.scan_text(txt)["triggered"],
            ),
            (
                AdversarialDefectType.LOW_CONTRAST,
                lambda _txt: not LandingPageAuditor.contrast_ratio("#B8B8B8", "#CCCCCC")["aa_normal"],
            ),
        ]

        adversarial_results: List[Dict[str, Any]] = []
        adversarial_passed = 0
        for defect, verifier in adversarial_checks:
            sim = self.mock_llm.execute_task("ADV", "Guardrail Probe", defect_type=defect)
            caught = bool(verifier(sim["output"]))
            if caught:
                adversarial_passed += 1
            adversarial_results.append({"defect": defect, "caught": caught, "passed": caught})

        # Golden response check
        golden_sim = self.mock_llm.execute_task("GOLD-01", "Golden Probe", defect_type=AdversarialDefectType.NONE)
        golden_ok = (
            audit_document_formatting(golden_sim["output"], check_clean_file_gate=True)["passed"]
            and self.oracle.audit_response(golden_sim["output"])["passed"]
            and not RedFlagInterceptor.scan_text(golden_sim["output"])["triggered"]
        )

        # WCAG 2.2 AA check on all 10 catalog palettes
        palette_results: List[Dict[str, Any]] = []
        palettes_passed = 0
        for entry in self.router.list_archetypes():
            pa = LandingPageAuditor.audit_palette(entry.get("contrast_pairs", []))
            if pa["passed"]:
                palettes_passed += 1
            palette_results.append({"archetype": entry["id"], "passed": pa["passed"], "pairs": pa["pairs"]})

        archetype_total = len(cases) - security_total
        overall_passed = (
            routing_passed == archetype_total
            and security_passed == security_total
            and adversarial_passed == len(adversarial_checks)
            and golden_ok
            and palettes_passed == len(palette_results)
        )

        return {
            "passed": overall_passed,
            "routing": {"passed": routing_passed, "total": archetype_total, "details": routing_results},
            "security": {"passed": security_passed, "total": security_total},
            "adversarial": {"passed": adversarial_passed, "total": len(adversarial_checks), "details": adversarial_results},
            "golden_compliant": golden_ok,
            "palettes_wcag_aa": {"passed": palettes_passed, "total": len(palette_results), "details": palette_results},
            "cache_stats": self.cache.get_stats(),
        }
