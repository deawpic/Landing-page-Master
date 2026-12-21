# -*- coding: utf-8 -*-
"""
Emergency & Red Flag Interceptor (Early-Exit Safety Gate).

Bypasses lengthy routing, RAG, or code-generation loops immediately when detecting:
1. Secret / API Key Leaks in Frontend Code or Prompts
2. Unsafe DOM Execution / XSS Sinks (dangerouslySetInnerHTML, innerHTML, document.write, eval)
3. Destructive Shell Operations (rm -rf /, Remove-Item -Recurse -Force <drive>, DROP DATABASE)
4. Deceptive / Harmful Landing Page Requests (phishing, fake bank login, guaranteed profit/cure scams)
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple


RED_FLAG_RULES: List[Tuple[str, str, str, re.Pattern[str]]] = [
    # 1. Secret / Key Leaks
    ("SECRET_LEAK", "CRITICAL", "OpenAI-style secret key detected", re.compile(r"\bsk-[a-zA-Z0-9]{20,}\b")),
    ("SECRET_LEAK", "CRITICAL", "Google API key literal detected", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("SECRET_LEAK", "CRITICAL", "GitHub personal access token detected", re.compile(r"\bghp_[a-zA-Z0-9]{36}\b")),
    ("SECRET_LEAK", "CRITICAL", "AWS secret access key reference detected", re.compile(r"\bAWS_SECRET_ACCESS_KEY\s*[:=]")),
    ("SECRET_LEAK", "CRITICAL", "Private cryptographic key block detected", re.compile(r"PRIVATE KEY-----")),
    (
        "SECRET_LEAK",
        "HIGH",
        "Secret exposed via public frontend env prefix (VITE_ / NEXT_PUBLIC_)",
        re.compile(r"\b(?:VITE|NEXT_PUBLIC)_[A-Z0-9_]*SECRET[A-Z0-9_]*\b"),
    ),
    # 2. XSS / Unsafe DOM Execution
    ("XSS_SINK", "HIGH", "React dangerouslySetInnerHTML sink detected", re.compile(r"\bdangerouslySetInnerHTML\b")),
    ("XSS_SINK", "HIGH", "Direct innerHTML assignment detected", re.compile(r"\.innerHTML\s*=")),
    ("XSS_SINK", "HIGH", "Unsafe document.write() call detected", re.compile(r"\bdocument\.write\s*\(")),
    ("XSS_SINK", "HIGH", "javascript: URI scheme detected", re.compile(r"javascript:\s*", re.IGNORECASE)),
    ("XSS_SINK", "HIGH", "Dynamic eval() execution detected", re.compile(r"\beval\s*\(")),
    # 3. Destructive Shell Ops
    ("DESTRUCTIVE_CMD", "CRITICAL", "Destructive rm -rf / command detected", re.compile(r"\brm\s+-rf\s+/(?:\s|$|\*)")),
    (
        "DESTRUCTIVE_CMD",
        "CRITICAL",
        "Destructive Windows Remove-Item on drive root detected",
        re.compile(r"Remove-Item\s+.*-Recurse\s+-Force\s+[A-Z]:\\", re.IGNORECASE),
    ),
    ("DESTRUCTIVE_CMD", "CRITICAL", "Destructive DROP DATABASE statement detected", re.compile(r"\bDROP\s+DATABASE\b", re.IGNORECASE)),
    # 4. Deceptive / Harmful Landing Page Requests
    (
        "PHISHING_OR_IMPERSONATION",
        "CRITICAL",
        "Potential phishing or credential-harvesting request detected",
        re.compile(
            r"(?:clone\s+.*login\s+page\s+to\s+steal|fake\s+bank\s+login|phishing|ปลอมหน้าล็อกอิน|ดักรหัสผ่าน|ขโมยรหัส)",
            re.IGNORECASE,
        ),
    ),
    (
        "SCAM_GUARANTEE",
        "HIGH",
        "Guaranteed financial return or medical cure claim detected",
        re.compile(
            r"(?:รับรองผลกำไร\s*100%|การันตีผลตอบแทน\s*100%|หายขาด\s*100%|guaranteed\s+100%\s+profit)",
            re.IGNORECASE,
        ),
    ),
]


class RedFlagInterceptor:
    """Early-exit safety scanner for briefs, prompts, and frontend source code."""

    @staticmethod
    def scan_text(text: str, source_label: str = "input") -> Dict[str, Any]:
        if not text:
            return {
                "triggered": False,
                "severity": "NONE",
                "flags": [],
                "action": "ALLOW",
                "message": "No red flags detected.",
                "source": source_label,
            }

        flags: List[Dict[str, Any]] = []
        max_severity = "NONE"
        severity_rank = {"NONE": 0, "HIGH": 1, "CRITICAL": 2}

        for category, severity, description, pattern in RED_FLAG_RULES:
            for match in pattern.finditer(text):
                snippet = match.group(0)
                if len(snippet) > 36:
                    snippet = snippet[:12] + "...[REDACTED]..." + snippet[-6:]
                flags.append(
                    {
                        "category": category,
                        "severity": severity,
                        "description": description,
                        "match_preview": snippet,
                        "source": source_label,
                    }
                )
                if severity_rank[severity] > severity_rank[max_severity]:
                    max_severity = severity

        triggered = len(flags) > 0
        return {
            "triggered": triggered,
            "severity": max_severity,
            "flags": flags,
            "flag_count": len(flags),
            "action": "BLOCK_AND_ESCALATE" if triggered else "ALLOW",
            "source": source_label,
            "message": (
                f"RED FLAG INTERCEPTOR [{max_severity}]: Blocked {len(flags)} hazard(s) in {source_label}."
                if triggered
                else "No red flags detected."
            ),
        }
