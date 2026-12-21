# -*- coding: utf-8 -*-
"""
Landing-page-Master Agent Harness Package.

Synthesizes:
- HarnessMaster 8 Golden Production Standards (Enterprise Profile)
- TeamAgents Deterministic State Machine & Prompt-on-Demand Control Plane
- ohmiler/awesome-frontend-prompts 10 Creative Archetypes
- 18 Curated Frontend, Design, CRO, SEO, Accessibility & Governance Skills
"""

from pathlib import Path

__version__ = "1.0.0"

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
PROMPTS_DIR: Path = PROJECT_ROOT / "prompts" / "awesome_frontend"
SKILLS_DIR: Path = PROJECT_ROOT / ".agents" / "skills"
OUTPUT_DIR: Path = PROJECT_ROOT / "output"
CACHE_DIR: Path = PROJECT_ROOT / "cache"
SITES_DIR: Path = PROJECT_ROOT / "sites"
