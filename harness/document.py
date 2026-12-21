# -*- coding: utf-8 -*-
"""
Markdown-Native Document & Blueprint Exporter.

Architecture:
- Native UTF-8 Markdown (.md) export into PROJECT_ROOT/output/ (Single Source of Truth)
- Strict Prohibition of ASCII tables (+----+), ASCII trees, and Unicode box art
- Automatic Mermaid Unicode Guardian audit & optional auto-healing
- Clean File Gate: PDF/Print guidance is Chat-Only and excluded from saved files
- Subprocess multi-line execution safety (sys.executable + NamedTemporaryFile)
"""

from __future__ import annotations

import logging
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from typing import Any, Dict, List, Optional

from harness import OUTPUT_DIR
from harness.mermaid_guardian import MermaidUnicodeGuardian

logger = logging.getLogger("LandingPageMaster.DocumentExporter")

BOX_DRAWING_REGEX = re.compile(r"[\u2500-\u257F]")
ASCII_BOX_BORDER_REGEX = re.compile(r"^\s*(?:\+[=\-+]{2,}\+\s*)+$")
ASCII_FLOWCHART_ARROW_REGEX = re.compile(
    r"(?:\[.+?\]|\|.+?\|)\s*(?:-{2,}>|={2,}>)\s*(?:\[.+?\]|\|.+?\|)"
)
ASCII_TREE_REGEX = re.compile(r"[\u251C\u2514\u2502\u2500]?\s*[\u251C\u2514][\u2500\-]+")
MARKDOWN_TABLE_SEPARATOR_REGEX = re.compile(r"^\s*\|(?:\s*:?-+:?\s*\|)+\s*$")
MERMAID_BLOCK_REGEX = re.compile(r"```mermaid\s*\n.*?```", re.DOTALL | re.IGNORECASE)

PDF_GUIDANCE_MARKERS = (
    "Printing & PDF Export Guide",
    "Export to PDF",
    "Markdown PDF",
    "Markdown Preview Enhanced",
)


def detect_ascii_tables_or_diagrams(text: str) -> List[Dict[str, Any]]:
    """
    Scans Markdown text (excluding valid ```mermaid ... ``` blocks)
    for forbidden ASCII text diagrams, box-drawing characters, and border tables.
    """
    violations: List[Dict[str, Any]] = []
    in_mermaid = False

    for idx, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.lower().startswith("```mermaid"):
            in_mermaid = True
            continue
        if in_mermaid and stripped.startswith("```"):
            in_mermaid = False
            continue
        if in_mermaid:
            continue

        clean_line = re.sub(r"`[^`\n]+`", "", stripped)
        if not clean_line:
            continue

        if ASCII_BOX_BORDER_REGEX.match(clean_line):
            violations.append(
                {
                    "line": idx,
                    "content": stripped,
                    "type": "ascii_table_border",
                    "recommendation": "Replace ASCII border table with standard GFM Markdown table (| ... |).",
                }
            )
        elif ASCII_TREE_REGEX.search(clean_line):
            violations.append(
                {
                    "line": idx,
                    "content": stripped,
                    "type": "ascii_tree_diagram",
                    "recommendation": "Use Mermaid flowchart (flowchart TD/LR) or Markdown table instead of ASCII tree.",
                }
            )
        elif BOX_DRAWING_REGEX.search(clean_line):
            violations.append(
                {
                    "line": idx,
                    "content": stripped,
                    "type": "box_drawing_characters",
                    "recommendation": "Use Mermaid diagram for flows or Markdown table for structured data.",
                }
            )
        elif ASCII_FLOWCHART_ARROW_REGEX.search(clean_line):
            violations.append(
                {
                    "line": idx,
                    "content": stripped,
                    "type": "ascii_flowchart_arrow",
                    "recommendation": "Convert ASCII arrow flowchart into a Mermaid diagram (flowchart TD/LR).",
                }
            )

    return violations


def detect_pdf_guidance_leak(text: str) -> List[str]:
    """Checks whether chat-only PDF export advisory text leaked into a saved document."""
    return [marker for marker in PDF_GUIDANCE_MARKERS if marker.lower() in text.lower()]


def audit_document_formatting(markdown_text: str, check_clean_file_gate: bool = False) -> Dict[str, Any]:
    """
    Audits Markdown text for:
    1. Mermaid diagram syntax & Unicode safety
    2. GFM Markdown table presence
    3. Absence of forbidden ASCII diagrams/tables
    4. Optional Clean File Gate (no chat-only PDF export guidance in saved files)
    """
    mermaid_audit = MermaidUnicodeGuardian.audit_markdown_text(markdown_text)
    mermaid_matches = MERMAID_BLOCK_REGEX.findall(markdown_text)
    table_separator_count = sum(
        1 for line in markdown_text.splitlines() if MARKDOWN_TABLE_SEPARATOR_REGEX.match(line)
    )
    ascii_violations = detect_ascii_tables_or_diagrams(markdown_text)
    pdf_leaks = detect_pdf_guidance_leak(markdown_text) if check_clean_file_gate else []

    mermaid_errors = [
        err
        for rep in mermaid_audit["reports"]
        for err in rep["validation"]["errors"]
    ]
    passed = (len(ascii_violations) == 0) and mermaid_audit["passed"] and (len(pdf_leaks) == 0)

    return {
        "passed": passed,
        "has_mermaid": len(mermaid_matches) > 0,
        "mermaid_block_count": len(mermaid_matches),
        "mermaid_passed": mermaid_audit["passed"],
        "mermaid_errors": mermaid_errors,
        "has_markdown_table": table_separator_count > 0,
        "markdown_table_count": table_separator_count,
        "violations": ascii_violations,
        "violation_count": len(ascii_violations),
        "pdf_guidance_leaks": pdf_leaks,
        "summary": (
            "Document formatting fully compliant (Mermaid & Markdown tables, Clean File Gate passed)"
            if passed
            else (
                f"Detected {len(ascii_violations)} ASCII violation(s), "
                f"{len(mermaid_errors)} Mermaid Unicode error(s), "
                f"{len(pdf_leaks)} Clean File Gate leak(s)."
            )
        ),
    }


def get_pdf_export_guidance() -> str:
    """
    Chat-only PDF/Printing guidance. NEVER save into ./output/*.md by default.
    """
    return (
        "> **คำแนะนำสำหรับการพิมพ์หรือแปลงเป็น PDF (Printing & PDF Export Guide):**\n"
        "> เอกสารนี้จัดทำในรูปแบบ Markdown (`.md`) UTF-8 มาตรฐานสากล เพื่อรักษาความถูกต้องของแผนภาพและสูตรคำนวณ\n"
        ">\n"
        "> หากต้องการแปลงเป็น PDF แนะนำให้เปิดไฟล์ `.md` ผ่านโปรแกรมต่อไปนี้:\n"
        "> 1. **Obsidian**: เปิดไฟล์ `.md` แล้วเลือก `Export to PDF` (รองรับภาษาไทย, Mermaid และ KaTeX)\n"
        "> 2. **VS Code**: ใช้ส่วนขยาย *Markdown PDF* หรือ *Markdown Preview Enhanced*\n"
        "> 3. **Typora**: เลือก `File -> Export -> PDF`\n"
        "> 4. **Web Browser**: เปิดดูผ่าน GitHub หรือ Markdown Viewer extension แล้วกด `Ctrl + P` -> Save as PDF\n"
    )


def export_markdown_document(
    title: str,
    markdown_content: str,
    filename: str,
    output_dir: Optional[Path] = None,
    include_pdf_guidance: bool = False,
    auto_heal_mermaid: bool = True,
) -> Path:
    """
    Saves clean UTF-8 (no BOM) Markdown document into ./output/<filename>.md.
    Enforces Clean File Gate (include_pdf_guidance=False by default).
    """
    base_dir = Path(output_dir) if output_dir else OUTPUT_DIR
    base_dir.mkdir(parents=True, exist_ok=True)

    if not filename.endswith(".md"):
        filename += ".md"
    target_file = base_dir / filename

    body = markdown_content.strip()
    if auto_heal_mermaid:
        healed = MermaidUnicodeGuardian.audit_markdown_text(body)
        if not healed["passed"]:
            logger.info("Auto-healed Mermaid Unicode issues before exporting %s", filename)
        body = healed["sanitized_markdown"]

    audit = audit_document_formatting(body, check_clean_file_gate=not include_pdf_guidance)
    if not audit["passed"]:
        logger.warning("Formatting warning in %s: %s", filename, audit["summary"])

    content_parts = [f"# {title}\n", body]
    if include_pdf_guidance:
        content_parts.append("\n---\n")
        content_parts.append(get_pdf_export_guidance())

    full_text = "\n\n".join(content_parts) + "\n"
    target_file.write_text(full_text, encoding="utf-8")
    logger.info("Exported clean Markdown document to: %s", target_file)
    return target_file


def run_safe_python_script(
    script_code: str,
    args: Optional[List[str]] = None,
    timeout: int = 30,
) -> subprocess.CompletedProcess[str]:
    """
    Multi-OS subprocess execution safety:
    - Uses sys.executable (never hardcodes 'python' or 'python3')
    - Writes multi-line script to tempfile.NamedTemporaryFile
    """
    with tempfile.NamedTemporaryFile("w", suffix=".py", encoding="utf-8", delete=False) as f:
        f.write(script_code)
        temp_script_path = Path(f.name)

    try:
        cmd = [sys.executable, str(temp_script_path)]
        if args:
            cmd.extend(args)
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
    finally:
        temp_script_path.unlink(missing_ok=True)
