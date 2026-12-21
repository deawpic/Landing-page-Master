# -*- coding: utf-8 -*-
"""
Git Delta & Diff Extractor (UTF-8 safe).
Extracts unified diffs for modified artifacts to reduce token consumption.
"""

from __future__ import annotations

from pathlib import Path
import subprocess
from typing import List, Optional


class GitDeltaExtractor:
    """Extracts git unified diffs for specified files with safe snippet fallback."""

    def __init__(self, repo_root: str = "."):
        self.repo_root = Path(repo_root).resolve()

    def get_diff(self, file_paths: Optional[List[str]] = None, context_lines: int = 4) -> str:
        rel_paths: List[str] = []
        if file_paths:
            for p in file_paths:
                path_obj = Path(p)
                if path_obj.is_absolute():
                    try:
                        rel_paths.append(str(path_obj.relative_to(self.repo_root)))
                    except ValueError:
                        rel_paths.append(str(path_obj))
                else:
                    rel_paths.append(str(p))

        cmd = ["git", "diff", f"-U{context_lines}"]
        if rel_paths:
            cmd.extend(["--"] + rel_paths)

        try:
            res = subprocess.run(
                cmd,
                cwd=self.repo_root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            if res.returncode == 0 and res.stdout.strip():
                return res.stdout.strip()

            cmd_head = ["git", "diff", f"-U{context_lines}", "HEAD~1"]
            if rel_paths:
                cmd_head.extend(["--"] + rel_paths)
            res_head = subprocess.run(
                cmd_head,
                cwd=self.repo_root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            if res_head.returncode == 0:
                return res_head.stdout.strip()
            return ""
        except Exception:
            return ""

    def get_file_content_snippet(self, file_path: str, max_lines: int = 120) -> str:
        path = Path(file_path)
        if not path.is_absolute():
            path = self.repo_root / path
        if not path.exists() or not path.is_file():
            return f"[File {file_path} not found]"

        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
            if len(lines) <= max_lines:
                return "".join(lines)
            return "".join(lines[:max_lines]) + f"\n... [Truncated: {len(lines) - max_lines} more lines]"
        except Exception as exc:
            return f"[Error reading file: {exc}]"
