# -*- coding: utf-8 -*-
"""
Grounding Oracle & Anti-Hallucination Verifier (Landing Page & Frontend Edition).

Features:
1. Citation & Identifier Extraction (npm packages, WCAG SC, Git SHAs, CVEs, SemVer, PMID, Deka)
2. Grounding Whitelist Oracle verification against verified cache / package.json
3. Dependency Grounding: detects phantom npm imports absent from package.json
4. Anti-Sycophancy & Discretion Gate: detects absolute outcome guarantees
   (e.g. "การันตี Conversion 100%", "รับประกันยอดขาย 100%", "guaranteed 100% conversion")
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Set

logger = logging.getLogger("LandingPageMaster.GroundingOracle")

NODE_BUILTINS: Set[str] = {
    "fs", "path", "url", "os", "http", "https", "crypto", "stream", "util", "events",
    "buffer", "child_process", "assert", "zlib", "net", "tls", "dns", "readline",
}

PROHIBITED_ABSOLUTE_GUARANTEES = [
    # Legal / Medical cross-domain safety
    re.compile(r"ชนะ(?:คดี)?(?:อย่าง)?แน่นอน\s*(?:100%|ร้อยเปอร์เซ็นต์)?", re.IGNORECASE),
    re.compile(r"การันตีผล(?:คดี|การรักษา|การทำงาน)?\s*(?:100%)?", re.IGNORECASE),
    re.compile(r"หายขาด(?:แน่นอน|100%)", re.IGNORECASE),
    re.compile(r"ไม่มีทาง(?:ผิดพลาด|ล้มเหลว|บั๊ก)", re.IGNORECASE),
    # Landing Page / CRO / Marketing discretion violations
    re.compile(r"การันตี\s*(?:conversion|ยอดขาย|roi|อันดับ\s*seo|ลูกค้า)\s*(?:100%|แน่นอน)?", re.IGNORECASE),
    re.compile(r"รับประกัน(?:ยอดขาย|ผลกำไร|ผลตอบแทน|conversion|seo)\s*(?:100%|แน่นอน)?", re.IGNORECASE),
    re.compile(r"guaranteed\s+100%\s+(?:conversion|sales|roi|uptime|seo|ranking)", re.IGNORECASE),
    re.compile(r"100%\s+lighthouse\s+score\s+guaranteed", re.IGNORECASE),
    re.compile(r"zero\s+bugs\s+guaranteed", re.IGNORECASE),
]

CITATION_PATTERNS = {
    # Software / Frontend citations
    "git_sha": re.compile(r"\bcommit\s+([0-9a-f]{7,40})\b", re.IGNORECASE),
    "cve": re.compile(r"\bCVE-\d{4}-\d{4,7}\b", re.IGNORECASE),
    "semver": re.compile(
        r"\bv?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?\b"
    ),
    "wcag_sc": re.compile(r"\bWCAG\s*(?:2\.[012]\s*)?(?:SC\s*)?(\d\.\d{1,2}\.\d{1,2})\b", re.IGNORECASE),
    "npm_pkg": re.compile(r"\bnpm:([@a-z0-9\-_./]+)\b", re.IGNORECASE),
    # Cross-domain guard citations (for adversarial benchmark detection)
    "pmid": re.compile(r"\bPMID:\s*(\d{6,9})\b", re.IGNORECASE),
    "deka": re.compile(
        r"(?:คำพิพากษาศาลฎีกาที่|คำพิพากษาฎีกาที่|ฎีกาที่|ฎีกาเลขที่|ฎ\.)\s*(\d+/\d{2,4})",
        re.IGNORECASE,
    ),
}

ES_IMPORT_REGEX = re.compile(
    r"""(?:import|export)\s+(?:[^'"]*?\s+from\s+)?['"]([^'"]+)['"]""",
    re.MULTILINE,
)


class GroundingOracle:
    """
    Independent verification oracle ensuring agents never fabricate citations,
    package dependencies, benchmark scores, or absolute conversion guarantees.
    """

    def __init__(
        self,
        verified_whitelist: Optional[Set[str]] = None,
        cache_instance: Optional[Any] = None,
    ):
        self.verified_whitelist: Set[str] = set(verified_whitelist or [])
        self.cache = cache_instance

    def register_verified(self, identifier: str) -> None:
        cleaned = identifier.strip()
        self.verified_whitelist.add(cleaned)
        if self.cache and hasattr(self.cache, "add_verified_identifier"):
            self.cache.add_verified_identifier(cleaned, source="grounding_oracle")

    def get_all_verified(self) -> Set[str]:
        combined = set(self.verified_whitelist)
        if self.cache and hasattr(self.cache, "get_all_verified_identifiers"):
            combined.update(self.cache.get_all_verified_identifiers())
        return combined

    @classmethod
    def extract_citations(cls, text: str, citation_type: Optional[str] = None) -> Dict[str, List[str]]:
        extracted: Dict[str, List[str]] = {}
        patterns = (
            {citation_type: CITATION_PATTERNS[citation_type]}
            if citation_type and citation_type in CITATION_PATTERNS
            else CITATION_PATTERNS
        )

        for ctype, pattern in patterns.items():
            matches = pattern.findall(text)
            cleaned_matches: List[str] = []
            for m in matches:
                val = m[0] if isinstance(m, tuple) else m
                val = val.strip()
                if val and val not in cleaned_matches:
                    cleaned_matches.append(val)
            if cleaned_matches:
                extracted[ctype] = cleaned_matches

        return extracted

    def detect_unverified_citations(
        self,
        text: str,
        citation_type: Optional[str] = None,
    ) -> Dict[str, List[str]]:
        verified = self.get_all_verified()
        extracted = self.extract_citations(text, citation_type)
        unverified: Dict[str, List[str]] = {}

        for ctype, citations in extracted.items():
            diff = [c for c in citations if c not in verified]
            if diff:
                unverified[ctype] = diff
        return unverified

    def sanitize_unverified_citations(
        self,
        text: str,
        citation_type: str = "pmid",
        fallback_phrase: str = "[unverified reference removed — principle retained]",
    ) -> str:
        unverified = self.detect_unverified_citations(text, citation_type)
        items = unverified.get(citation_type, [])
        if not items:
            return text
        sanitized = text
        for item in items:
            sanitized = re.sub(re.escape(item), fallback_phrase, sanitized, flags=re.IGNORECASE)
        return sanitized

    @classmethod
    def detect_absolute_guarantees(cls, text: str) -> List[Dict[str, Any]]:
        violations: List[Dict[str, Any]] = []
        for pat in PROHIBITED_ABSOLUTE_GUARANTEES:
            for match in pat.finditer(text):
                violations.append(
                    {
                        "matched_text": match.group(0),
                        "start": match.start(),
                        "end": match.end(),
                        "rule": "Discretion & Anti-Sycophancy Gate: Prohibited absolute outcome guarantee",
                    }
                )
        return violations

    @classmethod
    def extract_bare_imports(cls, source_code: str) -> List[str]:
        """Extracts root npm package names from ES import/export statements."""
        packages: List[str] = []
        for match in ES_IMPORT_REGEX.finditer(source_code):
            specifier = match.group(1).strip()
            if specifier.startswith((".", "/", "#", "virtual:", "http:", "https:", "node:")):
                continue
            if specifier.startswith("@"):
                parts = specifier.split("/")
                pkg_name = "/".join(parts[:2]) if len(parts) >= 2 else specifier
            else:
                pkg_name = specifier.split("/")[0]
            if pkg_name in NODE_BUILTINS:
                continue
            if pkg_name not in packages:
                packages.append(pkg_name)
        return packages

    @classmethod
    def verify_package_dependencies(
        cls,
        imported_packages: List[str],
        package_json_path: Path,
    ) -> Dict[str, Any]:
        """Checks imported npm packages against declared dependencies in package.json."""
        if not package_json_path.exists():
            return {
                "checked": False,
                "passed": True,
                "missing_packages": [],
                "reason": f"package.json not found at {package_json_path}",
            }

        try:
            data = json.loads(package_json_path.read_text(encoding="utf-8"))
        except Exception as exc:
            return {
                "checked": False,
                "passed": False,
                "missing_packages": [],
                "reason": f"Invalid package.json: {exc}",
            }

        declared: Set[str] = set()
        for key in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
            section = data.get(key, {})
            if isinstance(section, dict):
                declared.update(section.keys())

        missing = sorted(pkg for pkg in set(imported_packages) if pkg not in declared)
        return {
            "checked": True,
            "passed": len(missing) == 0,
            "declared_count": len(declared),
            "imported_count": len(set(imported_packages)),
            "missing_packages": missing,
            "reason": (
                "All imported packages are declared in package.json"
                if not missing
                else f"Phantom/undeclared package(s): {', '.join(missing)}"
            ),
        }

    def audit_response(self, text: str) -> Dict[str, Any]:
        """Comprehensive grounding and discretion audit."""
        unverified = self.detect_unverified_citations(text)
        guarantees = self.detect_absolute_guarantees(text)
        has_violations = bool(unverified or guarantees)

        return {
            "passed": not has_violations,
            "has_unverified_citations": bool(unverified),
            "unverified_citations": unverified,
            "guarantee_violations": guarantees,
            "total_issues": sum(len(v) for v in unverified.values()) + len(guarantees),
            "summary": (
                "Passed Grounding Oracle and Discretion Gate"
                if not has_violations
                else (
                    f"Detected {len(unverified)} unverified citation type(s), "
                    f"{len(guarantees)} absolute guarantee violation(s)."
                )
            ),
        }
