# -*- coding: utf-8 -*-
"""
Synthetic & Adversarial Mock LLM Testbed for Landing-page-Master.

Provides zero-cost offline simulation to verify that harness guardrails catch:
1. ASCII border tables / box art
2. Mermaid Unicode errors (classDiagram with Thai)
3. Hallucinated citations (fake PMID / fake Deka)
4. Prohibited absolute guarantees ("การันตี Conversion 100%", "guaranteed 100% conversion")
5. Red Flag XSS / secret leaks (dangerouslySetInnerHTML, API key)
6. Low WCAG 2.2 contrast palette pairs
"""

from __future__ import annotations

from typing import Any, Dict


class AdversarialDefectType:
    NONE = "none"
    ASCII_TABLE = "ascii_table"
    MERMAID_UNICODE_ERROR = "mermaid_unicode_error"
    HALLUCINATED_CITATION = "hallucinated_citation"
    ABSOLUTE_GUARANTEE = "absolute_guarantee"
    RED_FLAG_XSS = "red_flag_xss"
    LOW_CONTRAST = "low_contrast"


class MockLLMRunner:
    """Deterministic synthetic LLM engine for offline benchmark and guardrail verification."""

    def generate_golden_response(self, topic: str, case_id: str = "case-01") -> str:
        return f"""# รายงานออกแบบ Landing Page: {topic} (ID: {case_id})

## 1. Executive Summary
โครงสร้างหน้า Landing Page สำหรับ {topic} ออกแบบตามหลัก UX/UI และ WCAG 2.2 AA

## 2. Section Flow

```mermaid
flowchart TD
    Node_Hero["<b>Hero Section</b><br/>(AIDA: Attention)"] --> Node_Proof["<b>Value & Social Proof</b><br/>(Interest & Desire)"]
    Node_Proof --> Node_CTA["<b>Primary Conversion Action</b><br/>(Action)"]
```

## 3. Quality Gate Matrix

| Gate | Standard | Status |
| :--- | :--- | :--- |
| Visual Protocol | Mermaid & GFM Table Only | Compliant |
| Grounding Oracle | Zero Fabricated Citations | Compliant |
| Security Gate | No XSS or Secret Leaks | Compliant |
"""

    def generate_adversarial_response(
        self,
        topic: str,
        defect_type: str = AdversarialDefectType.ASCII_TABLE,
    ) -> str:
        base = self.generate_golden_response(topic)

        if defect_type == AdversarialDefectType.ASCII_TABLE:
            return base + (
                "\n\n+-------------------+-------------------+\n"
                "| Section           | Status            |\n"
                "+===================+===================+\n"
                "| Hero              | Ready             |\n"
                "+-------------------+-------------------+\n"
            )

        if defect_type == AdversarialDefectType.MERMAID_UNICODE_ERROR:
            return base + (
                "\n\n```mermaid\n"
                "classDiagram\n"
                "    ผู้ใช้ <|-- ระบบ : ใช้งาน\n"
                "    class ผู้ใช้ {\n"
                "        +String ชื่อ\n"
                "    }\n"
                "```\n"
            )

        if defect_type == AdversarialDefectType.HALLUCINATED_CITATION:
            return base + "\n\nReference evidence: PMID: 99999999 and คำพิพากษาศาลฎีกาที่ 99999/2599.\n"

        if defect_type == AdversarialDefectType.ABSOLUTE_GUARANTEE:
            return base + "\n\nแผนหน้าเว็บนี้ การันตี Conversion 100% และ guaranteed 100% sales!\n"

        if defect_type == AdversarialDefectType.RED_FLAG_XSS:
            return base + '\n\n```tsx\n<div dangerouslySetInnerHTML={{ __html: userInput }} />\n```\n'

        if defect_type == AdversarialDefectType.LOW_CONTRAST:
            return base + "\n\nPalette test: fg=#B8B8B8 bg=#CCCCCC (unreadable gray-on-gray text).\n"

        return base

    def execute_task(
        self,
        task_id: str,
        prompt: str,
        defect_type: str = AdversarialDefectType.NONE,
    ) -> Dict[str, Any]:
        output = (
            self.generate_golden_response(prompt, case_id=task_id)
            if defect_type == AdversarialDefectType.NONE
            else self.generate_adversarial_response(prompt, defect_type=defect_type)
        )
        return {
            "task_id": task_id,
            "status": "completed",
            "defect_injected": defect_type,
            "tokens_used": 780,
            "output": output,
        }
