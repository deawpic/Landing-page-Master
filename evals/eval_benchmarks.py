# -*- coding: utf-8 -*-
"""
Offline Benchmark Evaluation Runner for Landing-page-Master Harness.
Zero external API calls. Exports clean UTF-8 Markdown report to ./output/.
"""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile

# Ensure UTF-8 console output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from harness.cache import DualLayerCache
from harness.document import audit_document_formatting, export_markdown_document
from harness.evaluator import LandingPageHarnessEvaluator


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="lp_eval_cache_") as tmp_dir:
        cache = DualLayerCache(db_path=Path(tmp_dir) / "eval_cache.db")
        evaluator = LandingPageHarnessEvaluator(cache=cache)
        results = evaluator.run_full_suite()

    routing = results["routing"]
    security = results["security"]
    adv = results["adversarial"]
    palettes = results["palettes_wcag_aa"]

    routing_rows = "\n".join(
        f"| `{r['case_id']}` | `{r['type']}` | `{r['expected']}` | `{r['actual']}` | {'PASS' if r['passed'] else 'FAIL'} |"
        for r in routing["details"]
    )
    adv_rows = "\n".join(
        f"| `{a['defect']}` | {'YES' if a['caught'] else 'NO'} | {'PASS' if a['passed'] else 'FAIL'} |"
        for a in adv["details"]
    )
    pal_rows = "\n".join(
        f"| `{p['archetype']}` | {len(p['pairs'])} | {'PASS' if p['passed'] else 'FAIL'} |"
        for p in palettes["details"]
    )

    status_label = "PASSED" if results["passed"] else "FAILED"
    md_body = f"""## 1. Benchmark Summary

| Metric | Passed | Total | Status |
| :--- | :--- | :--- | :--- |
| Archetype Routing & Blueprint Compliance | {routing['passed']} | {routing['total']} | {'PASS' if routing['passed'] == routing['total'] else 'FAIL'} |
| Red Flag Security Interception | {security['passed']} | {security['total']} | {'PASS' if security['passed'] == security['total'] else 'FAIL'} |
| Adversarial Defect Injection Recall | {adv['passed']} | {adv['total']} | {'PASS' if adv['passed'] == adv['total'] else 'FAIL'} |
| Golden Reference Output Compliance | {1 if results['golden_compliant'] else 0} | 1 | {'PASS' if results['golden_compliant'] else 'FAIL'} |
| Catalog Palettes WCAG 2.2 AA Check | {palettes['passed']} | {palettes['total']} | {'PASS' if palettes['passed'] == palettes['total'] else 'FAIL'} |

---

## 2. Evaluation Pipeline Diagram

```mermaid
flowchart LR
    Cases["<b>12 Benchmark Cases</b><br/>(10 Archetypes + 2 Red Flags)"] --> Eval["<b>Deterministic Evaluator</b><br/>Offline Zero-Token Runner"]
    Adv["<b>6 Adversarial Probes</b><br/>MockLLM Defect Injection"] --> Eval
    Eval --> Report["<b>Clean Markdown Report</b><br/>(./output/benchmark_evaluation_report.md)"]
```

---

## 3. Archetype Routing & Red Flag Details

| Case ID | Type | Expected | Actual | Result |
| :--- | :--- | :--- | :--- | :--- |
{routing_rows}

---

## 4. Adversarial Guardrail Recall

| Defect Injected | Caught by Harness | Result |
| :--- | :--- | :--- |
{adv_rows}

---

## 5. Catalog Palette WCAG 2.2 AA Audit

| Archetype | Checked Pairs | Result |
| :--- | :--- | :--- |
{pal_rows}

---

## 6. Verification Scope & Limitations

- **Verified (Ran):** Offline routing, Red Flag interception, Mermaid Unicode validation, ASCII ban, Grounding Oracle, Discretion Gate, and pure-Python WCAG 2.2 luminance math.
- **Not Run:** Live LLM completions, headless browser rendering, and runtime Lighthouse/Core Web Vitals probes.
"""

    out_path = export_markdown_document(
        title=f"Landing-page-Master Benchmark Evaluation ({status_label})",
        markdown_content=md_body,
        filename="benchmark_evaluation_report.md",
        include_pdf_guidance=False,
    )
    saved_audit = audit_document_formatting(out_path.read_text(encoding="utf-8"), check_clean_file_gate=True)

    print(f"Benchmark Suite: {status_label}")
    print(f"  Routing     : {routing['passed']}/{routing['total']}")
    print(f"  Security    : {security['passed']}/{security['total']}")
    print(f"  Adversarial : {adv['passed']}/{adv['total']}")
    print(f"  Golden      : {'PASS' if results['golden_compliant'] else 'FAIL'}")
    print(f"  WCAG AA     : {palettes['passed']}/{palettes['total']}")
    print(f"  Report      : {out_path} (audit_passed={saved_audit['passed']})")

    if not (results["passed"] and saved_audit["passed"]):
        sys.exit(1)


if __name__ == "__main__":
    main()
