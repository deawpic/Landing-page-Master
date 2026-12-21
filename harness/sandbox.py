# -*- coding: utf-8 -*-
"""
Isolated Ephemeral Workspace & Safe Site Sandbox Manager.

Enforces:
- Clean temp workspace creation and guaranteed teardown
- Path-traversal-safe site slug validation under PROJECT_ROOT/sites/<slug>
"""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import re
import shutil
import tempfile
from typing import Dict, Iterator, Optional

from harness import SITES_DIR

SAFE_SLUG_REGEX = re.compile(r"^[a-z0-9][a-z0-9\-]{1,48}$")


@contextmanager
def ephemeral_workspace(seed_files: Optional[Dict[str, str]] = None) -> Iterator[Path]:
    """Yields an isolated temporary workspace directory and removes it on exit."""
    temp_dir = tempfile.mkdtemp(prefix="landing_page_harness_")
    workspace = Path(temp_dir).resolve()
    try:
        if seed_files:
            for rel_path, content in seed_files.items():
                dest = (workspace / rel_path).resolve()
                if not str(dest).startswith(str(workspace)):
                    raise ValueError(f"Unsafe seed file path escapes sandbox: {rel_path}")
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(content, encoding="utf-8")
        yield workspace
    finally:
        shutil.rmtree(workspace, ignore_errors=True)


def validate_site_slug(slug: str) -> str:
    """Validates a landing-page site slug to prevent path traversal."""
    normalized = slug.strip().lower()
    if not SAFE_SLUG_REGEX.match(normalized):
        raise ValueError(
            f"Invalid site slug '{slug}'. Must match ^[a-z0-9][a-z0-9\\-]{{1,48}}$ (lowercase ASCII, digits, hyphens)."
        )
    return normalized


def ensure_site_workspace(slug: str, base_dir: Optional[Path] = None) -> Path:
    """Creates and returns an isolated site workspace under sites/<slug>."""
    clean_slug = validate_site_slug(slug)
    root = (Path(base_dir) if base_dir else SITES_DIR).resolve()
    root.mkdir(parents=True, exist_ok=True)
    target = (root / clean_slug).resolve()
    if not str(target).startswith(str(root)):
        raise ValueError(f"Site path escapes sites directory: {target}")
    target.mkdir(parents=True, exist_ok=True)
    return target
