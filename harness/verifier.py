# -*- coding: utf-8 -*-
"""
Deterministic Ground-Truth Verifier (Pre-Handoff Fast Gate & Boundary Enforcer).

Validates:
1. Physical file existence (prevents hallucinated artifacts)
2. Syntax checks (.py via py_compile, .json via json.load)
3. Markdown checks (non-empty + ASCII Ban + Mermaid Unicode Guardian)
4. Frontend source checks (.html/.tsx/.jsx/.ts/.js/.css via Red Flag Interceptor)
5. Git boundary hygiene & blast radius (gracefully skipped if not a git repo)
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
import subprocess
import sys
import time
from typing import List, Optional, Tuple

from harness.document import audit_document_formatting
from harness.red_flag_interceptor import RedFlagInterceptor
from harness.schemas import VerificationReceipt

IGNORE_BOUNDARY_FILES = {
    "stack.json",
    ".gitignore",
    ".tmp",
    ".gitkeep",
}
IGNORE_BOUNDARY_PREFIXES = ("cache/", "output/", "cache\\", "output\\")


@dataclass
class VerificationResult:
    passed: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    verified_files: List[str] = field(default_factory=list)
    receipt: Optional[VerificationReceipt] = None

    def summary(self) -> str:
        if self.passed:
            return f"Deterministic Verification Passed ({len(self.verified_files)} file(s) verified)."
        return f"Deterministic Verification Failed with {len(self.errors)} error(s): " + "; ".join(self.errors[:3])


class DeterministicVerifier:
    """Fast ground-truth verification without invoking LLMs."""

    def __init__(self, workspace_root: str = "."):
        self.workspace_root = Path(workspace_root).resolve()

    def _normalize_rel_path(self, raw_path: str) -> str:
        p = Path(raw_path.strip().strip('"'))
        if p.is_absolute():
            try:
                return str(p.relative_to(self.workspace_root))
            except ValueError:
                return str(p)
        return str(p)

    def check_file_boundaries(
        self,
        allowed_files: List[str],
        exempt_files: Optional[List[str]] = None,
    ) -> Tuple[bool, List[str]]:
        if not allowed_files:
            return True, []

        allowed_normalized = {self._normalize_rel_path(f) for f in allowed_files if f}
        if exempt_files:
            allowed_normalized.update(self._normalize_rel_path(f) for f in exempt_files if f)

        try:
            res = subprocess.run(
                ["git", "status", "--porcelain", "-uall"],
                cwd=self.workspace_root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            if res.returncode != 0:
                return True, []
            lines = res.stdout.strip().splitlines()
        except Exception:
            return True, []

        unauthorized_files: List[str] = []
        for line in lines:
            if not line or len(line) < 4:
                continue
            file_entry = line[2:].strip()
            if " -> " in file_entry:
                file_entry = file_entry.split(" -> ")[-1].strip()
            file_entry = self._normalize_rel_path(file_entry)

            entry_name = Path(file_entry).name
            if entry_name in IGNORE_BOUNDARY_FILES or file_entry.endswith(".tmp"):
                continue
            if file_entry.startswith(IGNORE_BOUNDARY_PREFIXES):
                continue

            if file_entry not in allowed_normalized:
                unauthorized_files.append(file_entry)

        return (len(unauthorized_files) == 0), unauthorized_files

    def check_blast_radius(
        self,
        max_lines: int = 200,
        max_files: int = 4,
        target_files: Optional[List[str]] = None,
        exempt_extensions: Tuple[str, ...] = (".md", ".json", ".svg"),
    ) -> Tuple[bool, str]:
        rel_targets = [self._normalize_rel_path(f) for f in target_files if f] if target_files else []
        cmd = ["git", "diff", "--numstat"] + (["--"] + rel_targets if rel_targets else [])

        try:
            res = subprocess.run(
                cmd,
                cwd=self.workspace_root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            if res.returncode != 0:
                return True, ""
            output = res.stdout.strip()
            if not output:
                staged_cmd = ["git", "diff", "--cached", "--numstat"] + (["--"] + rel_targets if rel_targets else [])
                res_staged = subprocess.run(
                    staged_cmd,
                    cwd=self.workspace_root,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    check=False,
                )
                output = res_staged.stdout.strip() if res_staged.returncode == 0 else ""
        except Exception:
            return True, ""

        if not output:
            return True, ""

        total_lines = 0
        total_files = 0
        for line in output.splitlines():
            parts = line.split("\t")
            if len(parts) >= 3:
                ins, dels, fname = parts[0], parts[1], parts[2]
                path_obj = Path(fname)
                if path_obj.name in IGNORE_BOUNDARY_FILES:
                    continue
                if exempt_extensions and path_obj.suffix.lower() in exempt_extensions:
                    continue
                try:
                    total_lines += int(ins) + int(dels)
                    total_files += 1
                except ValueError:
                    pass

        if total_files > max_files:
            return False, f"Modified {total_files} files (exceeds atomic limit of {max_files}). Push smaller subtasks."
        if total_lines > max_lines:
            return False, f"Modified {total_lines} lines (exceeds atomic limit of {max_lines}). Push smaller subtasks."
        return True, ""

    def verify_artifacts(self, artifact_paths: List[str]) -> VerificationResult:
        result = VerificationResult(passed=True)
        if not artifact_paths:
            result.warnings.append("No artifacts declared for verification.")
            return result

        for raw_path in artifact_paths:
            path = Path(raw_path)
            if not path.is_absolute():
                path = self.workspace_root / path

            if not path.exists():
                result.passed = False
                result.errors.append(f"Physical file missing (hallucinated artifact): {raw_path}")
                continue
            if not path.is_file():
                result.passed = False
                result.errors.append(f"Artifact path is not a regular file: {raw_path}")
                continue

            result.verified_files.append(str(path))
            ext = path.suffix.lower()

            if ext == ".py":
                py_valid, py_err = self._verify_python_syntax(path)
                if not py_valid:
                    result.passed = False
                    result.errors.append(f"Python syntax error in {path.name}: {py_err}")

            elif ext == ".json":
                json_valid, json_err = self._verify_json_syntax(path)
                if not json_valid:
                    result.passed = False
                    result.errors.append(f"Invalid JSON syntax in {path.name}: {json_err}")

            elif ext == ".md":
                if path.stat().st_size == 0:
                    result.passed = False
                    result.errors.append(f"Markdown artifact is empty (0 bytes): {path.name}")
                else:
                    md_text = path.read_text(encoding="utf-8", errors="replace")
                    doc_audit = audit_document_formatting(md_text)
                    if not doc_audit["passed"]:
                        result.passed = False
                        result.errors.append(f"Markdown formatting error in {path.name}: {doc_audit['summary']}")

            elif ext in {".html", ".tsx", ".jsx", ".ts", ".js", ".css"}:
                src_text = path.read_text(encoding="utf-8", errors="replace")
                rf = RedFlagInterceptor.scan_text(src_text, source_label=path.name)
                if rf["triggered"]:
                    result.passed = False
                    result.errors.append(rf["message"])

        if result.passed and result.verified_files:
            result.receipt = VerificationReceipt(
                timestamp=time.time(),
                gate_type="LIGHTWEIGHT_STATIC",
                verified_files=result.verified_files,
                exit_code=0,
                status="PASSED",
                details=f"Verified {len(result.verified_files)} artifact(s) successfully.",
            )
        return result

    @staticmethod
    def _verify_python_syntax(file_path: Path) -> Tuple[bool, str]:
        cmd = [sys.executable, "-m", "py_compile", str(file_path)]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            return True, ""
        err_msg = res.stderr.strip().splitlines()[-1] if res.stderr.strip() else "Unknown syntax error"
        return False, err_msg

    @staticmethod
    def _verify_json_syntax(file_path: Path) -> Tuple[bool, str]:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                json.load(f)
            return True, ""
        except Exception as exc:
            return False, str(exc)
