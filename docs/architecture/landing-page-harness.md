# Architecture Specification: Landing-page-Master Deterministic Harness

This document specifies the Control-Plane vs Data-Plane separation, 8 Golden Production Standards integration, safety circuit breakers, and data contracts powering **Landing-page-Master**.

---

## 1. Six-Layer Harness Architecture

```mermaid
flowchart TD
    L1["<b>Layer 1: Intake & Archetype Router</b><br/>prompt_router.py + prompt_catalog.json"]
    L2["<b>Layer 2: Tier-0 Cache & Observability</b><br/>cache.py (L1 LRU + L2 SQLite WAL zlib) + stack.json"]
    L3["<b>Layer 3: Verification & Audit Engine</b><br/>verifier.py + landing_auditor.py + evaluator.py"]
    L4["<b>Layer 4: Guardrails & Circuit Breakers</b><br/>red_flag_interceptor.py + grounding_oracle.py + TaskBudget"]
    L5["<b>Layer 5: Prompt-on-Demand & Mock Testbed</b><br/>prompt_builder.py + mock_llm.py"]
    L6["<b>Layer 6: Isolated Sandbox</b><br/>sandbox.py (ephemeral_workspace + sites/slug/)"]

    L1 --> L2 --> L3 --> L4 --> L5 --> L6
```

---

## 2. Control Plane vs Data Plane Separation

| Plane | Components | Determinism | Responsibility |
| :--- | :--- | :--- | :--- |
| **Control Plane** | `state_machine.py`, `task_stack.py`, `verifier.py`, `sanitizer.py`, `red_flag_interceptor.py` | 100% Deterministic | Owns transitions, `allowed_files` boundaries, FinOps caps, and `VerificationReceipt` issuance |
| **Data Plane** | LLM Agent turns executing `strategist_agent`, `design_architect_agent`, `builder_agent`, `reviewer_agent`, `qa_agent` | Probabilistic | Generates creative specs, design tokens, and frontend code within constraints |

---

## 3. State Machine Transitions

```mermaid
flowchart LR
    IDLE["<b>IDLE</b>"] --> DISCOVERY["<b>DISCOVERY</b><br/>strategist_agent"]
    DISCOVERY --> DESIGN["<b>DESIGN_SYSTEM</b><br/>design_architect_agent"]
    DESIGN --> BUILDING["<b>BUILDING</b><br/>builder_agent"]
    BUILDING["<b>BUILDING</b><br/>builder_agent (Incremental)"] --> VISUAL{"<b>VISUAL_SELF_AUDIT</b><br/>Browser 1440px &amp; 375px"}
    VISUAL -- "Slop / Layout Defect" --> BUILDING
    VISUAL -- "Visual Pass" --> REVIEWING["<b>REVIEWING</b><br/>reviewer_agent"]
    REVIEWING -- "changes_requested" --> BUILDING
    REVIEWING -- "approved" --> QA["<b>QA_VERIFICATION</b><br/>qa_agent"]
    QA -- "pop_task (verified)" --> DONE["<b>COMPLETED</b>"]
    BUILDING -- "red flag / cap breached" --> ESC["<b>ESCALATED</b>"]
    REVIEWING -- "max retries" --> ESC
```

---

## 4. FinOps & Loop Circuit Breakers (`TaskBudget`)

| Limit | Default Cap | Trigger Action |
| :--- | :--- | :--- |
| `max_tokens` | `50,000` | Halt transition, set `SystemState.ESCALATED` |
| `max_cost_usd` | `\$1.00` | Halt transition, set `SystemState.ESCALATED` |
| `max_retries` | `2` | Aligns with Zero-Test 2-attempt auto-fix cap |
| `max_steps` | `15` | Prevent runaway multi-agent loops |

---

## 5. Grounding, Security & Contrast Checks

1. **Red Flag Interceptor (`harness/red_flag_interceptor.py`)**: Scans inputs and code for secret keys, XSS sinks (`dangerouslySetInnerHTML`, `innerHTML`, `document.write`, `eval`), destructive shell commands, and phishing/scam claims.
2. **Grounding Oracle (`harness/grounding_oracle.py`)**: Extracts citations and ES module imports, flags undeclared npm packages against `package.json`, and blocks absolute conversion/sales guarantees.
3. **Static Landing Page Auditor (`harness/landing_auditor.py`)**: Computes WCAG 2.2 luminance contrast ratios directly from hex colors, checks SEO metadata (`<html lang>`, `<title>`, `description`, `viewport`, `og:title`), checks `<img alt>` / landmarks / `prefers-reduced-motion`, scans for anti-slop placeholders, and explicitly flags that static checks do not replace the Mandatory Browser & Vision Visual Self-Audit Loop (Desktop `1440px` & Mobile `375px`).
4. **Full-Context Archetype Injection (`harness/prompt_builder.py`)**: Injects complete raw markdown files from `prompts/awesome_frontend/` (including palette mix archetypes) without truncation, paired with section-by-section Vibe Round guides and prioritized visual skills (`cinematic-ui-ux`, `atelier-ui`, `design-taste-frontend`).
5. **Tier-0 Dual-Layer Cache (`harness/cache.py`)**: Uses thread-safe `OrderedDict` LRU for L1 and SQLite WAL (`PRAGMA journal_mode = WAL`, `MMAP`, `zlib` level 6) for L2, initialized automatically on first run. Live latency probes are capped at `MAX_LATENCY_PROBE_REQUESTS = 3`.
