# -*- coding: utf-8 -*-
"""
CLI Interface for the Landing-page-Master Production Agent Harness.

Commands:
- catalog      : List all 10 curated awesome-frontend-prompts archetypes
- route        : Route a user brief to an archetype and synthesize a compliant blueprint
- init         : Initialize a root task onto stack.json (auto-routes archetype if --brief given)
- status       : Print current state machine status and Top of Stack
- build-prompt : Assemble token-optimized JIT prompt for Top of Stack
- transition   : Apply structured JSON output to advance deterministic state machine
- verify       : Run deterministic verification on Top of Stack artifacts
- audit-page   : Run static Security, SEO, A11y, Anti-Slop, and Dependency Grounding audit
- audit-doc    : Audit a Markdown file for ASCII ban, Mermaid Unicode, Clean File Gate & policy
- cache-stats  : Display L1/L2 dual-layer cache telemetry
- inspect-stack: Output full stack.json JSON
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

# Ensure UTF-8 console output on Windows PowerShell / cp874 / cp1252
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from harness import PROJECT_ROOT
from harness.cache import DualLayerCache
from harness.document import audit_document_formatting, get_pdf_export_guidance
from harness.landing_auditor import LandingPageAuditor
from harness.mermaid_guardian import MermaidUnicodeGuardian
from harness.prompt_builder import PromptOnDemandBuilder
from harness.prompt_router import LandingPagePromptRouter
from harness.sandbox import validate_site_slug
from harness.scaffolder import LandingPageScaffolder
from harness.schemas import StrictLevel, TaskFrame, TaskStatus
from harness.state_machine import DeterministicStateMachine
from harness.task_stack import TaskStackManager
from harness.test_guardian import audit_test_policy_compliance
from harness.verifier import DeterministicVerifier


MODE_TO_STRICT = {
    "explore": StrictLevel.LENIENT,
    "build": StrictLevel.STRICT,
    "ship": StrictLevel.HARDCORE,
}


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="landing-page-harness",
        description="Landing-page-Master Production Agent Harness CLI",
    )
    parser.add_argument("--stack-file", default="stack.json", help="Path to stack.json (default: stack.json)")
    parser.add_argument(
        "--strict-level",
        choices=["lenient", "strict", "hardcore"],
        default="strict",
        help="Strict Mode enforcement level (default: strict)",
    )
    parser.add_argument(
        "--mode",
        choices=["explore", "build", "ship"],
        default=None,
        help="Vibe workflow preset (explore=lenient, build=strict, ship=hardcore); overrides --strict-level",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    # catalog
    sub.add_parser("catalog", help="List all 10 awesome-frontend-prompts archetypes")

    # route
    route_p = sub.add_parser("route", help="Route user brief to best archetype and synthesize blueprint")
    route_p.add_argument("--brief", required=True, help="User landing page requirement brief")
    route_p.add_argument("--brand", default="", help="Brand or project name")
    route_p.add_argument("--archetype", default=None, help="Optional explicit layout archetype ID/name override")
    route_p.add_argument("--palette-from", default=None, dest="palette_from", help="Optional Vibe Mix palette/typography archetype ID")
    route_p.add_argument("--tier", type=int, choices=[1, 2, 3], default=None, help="Persona tier override (1/2/3)")
    route_p.add_argument("--stack", default="React + TypeScript + Vite + Tailwind CSS + GSAP", help="Preferred tech stack")
    route_p.add_argument("--export", action="store_true", help="Export clean Markdown blueprint to ./output/")
    route_p.add_argument("--json", action="store_true", dest="as_json", help="Print structured JSON output")

    # scaffold
    scaf_p = sub.add_parser("scaffold", help="Scaffold an instant WCAG/SEO-ready starter site under sites/<slug>/")
    scaf_p.add_argument("--site-slug", required=True, dest="site_slug", help="Isolated workspace slug (e.g. sora-botanicals)")
    scaf_p.add_argument("--brand", required=True, help="Brand or project name")
    scaf_p.add_argument("--brief", default="", help="Optional brief for auto routing and hero copy")
    scaf_p.add_argument("--archetype", default=None, help="Explicit layout archetype ID (e.g. 09-strata)")
    scaf_p.add_argument("--palette-from", default=None, dest="palette_from", help="Optional Vibe Mix palette/typography archetype ID")
    scaf_p.add_argument("--force", action="store_true", help="Overwrite existing scaffold files")
    scaf_p.add_argument("--json", action="store_true", dest="as_json", help="Print structured JSON output")

    # init
    init_p = sub.add_parser("init", help="Initialize a root task on stack.json")
    init_p.add_argument("--task-id", default="LP-001", help="Root task ID")
    init_p.add_argument("--title", required=True, help="Root task title")
    init_p.add_argument("--desc", default="", help="Task description / acceptance criteria")
    init_p.add_argument("--brief", default="", help="Optional brief for auto archetype routing")
    init_p.add_argument("--brand", default="", help="Optional brand name")
    init_p.add_argument("--archetype", default=None, help="Explicit layout archetype ID (e.g. 09-strata)")
    init_p.add_argument("--palette-from", default=None, dest="palette_from", help="Optional Vibe Mix palette/typography archetype ID")
    init_p.add_argument("--round", type=int, choices=[1, 2, 3, 4], default=None, dest="vibe_round", help="Vibe Coding iteration round (1-4)")
    init_p.add_argument("--site-slug", default=None, help="Optional isolated workspace slug under sites/")
    init_p.add_argument("--tier", type=int, choices=[1, 2, 3], default=3, help="Persona tier (default: 3)")
    init_p.add_argument("--agent", default="strategist_agent", help="Initial assigned agent")
    init_p.add_argument("--allowed-files", nargs="*", default=[], help="Strict allowed file paths")
    init_p.add_argument("--max-lines", type=int, default=200, help="Atomic blast radius max lines")

    # status
    sub.add_parser("status", help="Show current state machine status and Top of Stack")

    # build-prompt
    bp_p = sub.add_parser("build-prompt", help="Build JIT prompt on demand for Top of Stack")
    bp_p.add_argument("--agent", default=None, help="Override target agent")
    bp_p.add_argument("--round", type=int, choices=[1, 2, 3, 4], default=None, dest="vibe_round", help="Override Vibe Coding round (1-4)")
    bp_p.add_argument("--output", default=None, help="Save generated prompt to file")

    # transition
    tr_p = sub.add_parser("transition", help="Apply structured agent output to advance state machine")
    tr_p.add_argument("--input", required=True, help="JSON string or path to file containing JSON output")

    # verify
    sub.add_parser("verify", help="Run deterministic artifact verification on Top of Stack")

    # audit-page
    ap_p = sub.add_parser("audit-page", help="Run static Security, SEO, A11y, Anti-Slop v2 & Grounding audit")
    ap_p.add_argument("--path", required=True, help="Path to landing page project directory")
    ap_p.add_argument("--archetype", default=None, help="Optional archetype ID (e.g. 08-frequency allows neon purple)")
    ap_p.add_argument("--json", action="store_true", dest="as_json", help="Print JSON output")

    # audit-doc
    ad_p = sub.add_parser("audit-doc", help="Audit Markdown doc for ASCII ban, Mermaid Unicode & Clean File Gate")
    ad_p.add_argument("--path", required=True, help="Path to Markdown file")
    ad_p.add_argument("--heal", action="store_true", help="Auto-heal Mermaid Unicode violations in place")
    ad_p.add_argument("--check-clean-gate", action="store_true", help="Check for leaked chat-only PDF guidance")

    # cache-stats
    sub.add_parser("cache-stats", help="Display Dual-Layer Cache telemetry")

    # inspect-stack
    sub.add_parser("inspect-stack", help="Print full stack.json JSON")

    args = parser.parse_args()

    if args.command == "catalog":
        router = LandingPagePromptRouter()
        print("| ID | Name | Style | Highlight | Palette |")
        print("| :--- | :--- | :--- | :--- | :--- |")
        for item in router.list_archetypes():
            pal = ", ".join(item["palette"])
            print(f"| `{item['id']}` | {item['name']} | {item['style']} | {item['highlight']} | {pal} |")
        return

    if args.command == "route":
        router = LandingPagePromptRouter()
        result = router.synthesize_blueprint(
            brief=args.brief,
            brand_name=args.brand,
            preferred_archetype=args.archetype,
            palette_from=args.palette_from,
            explicit_tier=args.tier,
            stack_preference=args.stack,
            export_to_output=args.export,
        )
        if args.as_json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif result["blocked"]:
            print(f"BLOCKED: {result['red_flag']['message']}", file=sys.stderr)
            sys.exit(2)
        else:
            arch = result["primary_archetype"]
            pal_arch = result.get("palette_archetype", arch)
            mix_tag = f" + {pal_arch['id']} (palette mix)" if result.get("vibe_mixed") else ""
            print(f"Archetype : {arch['id']} ({arch['name']} — {arch['style']}){mix_tag}")
            print(f"Confidence: {result['confidence']} (score={result['match_score']}, cache_hit={result['cache_hit']})")
            print(f"Tier      : {result['persona_tier']['name']}")
            print(f"Doc Audit : {result['document_audit']['summary']}")
            print(f"Oracle    : {result['oracle_audit']['summary']}")
            if result.get("exported_path"):
                print(f"Exported  : {result['exported_path']}")
                print("")
                print(get_pdf_export_guidance())
            else:
                print("\n" + result["markdown"])
        return

    if args.command == "scaffold":
        scaffolder = LandingPageScaffolder()
        res = scaffolder.scaffold_site(
            site_slug=args.site_slug,
            brand_name=args.brand,
            brief=args.brief,
            archetype_id=args.archetype,
            palette_from=args.palette_from,
            force=args.force,
        )
        if args.as_json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        elif res["blocked"]:
            print(f"BLOCKED: {res['red_flag']['message']}", file=sys.stderr)
            sys.exit(2)
        else:
            mix_info = (
                f"{res['layout_archetype']} (layout) + {res['palette_archetype']} (palette)"
                if res["mixed"]
                else res["layout_archetype"]
            )
            audit = res["audit"]
            print(f"Scaffolded : {res['site_dir']}")
            print(f"Vibe       : {mix_info}")
            print(f"Created    : {', '.join(res['created_files']) if res['created_files'] else '(none — use --force to overwrite)'}")
            if res["skipped_files"]:
                print(f"Skipped    : {', '.join(res['skipped_files'])}")
            print(f"Audit      : {'PASSED' if audit['passed'] else 'FAILED'} (Score: {audit['score']}/100)")
        return

    if args.command == "audit-page":
        report = LandingPageAuditor.audit_directory(Path(args.path), archetype_id=args.archetype)
        if args.as_json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            status = "PASSED" if report["passed"] else "FAILED"
            print(f"Landing Page Static Audit: {status} (Score: {report['score']}/100, Files: {report['files_scanned']})")
            if report["checks_passed"]:
                print("Passed Checks: " + ", ".join(report["checks_passed"]))
            if report["checks_failed"]:
                print("Failed Checks: " + ", ".join(report["checks_failed"]))
            for finding in report["findings"]:
                print(f"  - [{finding['severity']}][{finding['axis']}] {finding['file']}: {finding['message']}")
            if report["checks_not_run"]:
                print("Checks Not Run (Static Limits):")
                for item in report["checks_not_run"]:
                    print(f"  - {item}")
        if not report["passed"]:
            sys.exit(1)
        return

    if args.command == "audit-doc":
        doc_path = Path(args.path)
        if not doc_path.exists():
            print(f"File not found: {doc_path}", file=sys.stderr)
            sys.exit(1)
        text = doc_path.read_text(encoding="utf-8")
        if args.heal:
            healed = MermaidUnicodeGuardian.audit_markdown_text(text)
            if healed["sanitized_markdown"] != text:
                text = healed["sanitized_markdown"]
                doc_path.write_text(text, encoding="utf-8")
                print(f"Auto-healed Mermaid blocks in {doc_path}")

        audit = audit_document_formatting(text, check_clean_file_gate=args.check_clean_gate)
        print(f"Document Audit ({doc_path.name}): {'PASS' if audit['passed'] else 'FAIL'} — {audit['summary']}")
        print(
            f"  Mermaid blocks: {audit['mermaid_block_count']} (valid={audit['mermaid_passed']}) | "
            f"GFM tables: {audit['markdown_table_count']} | ASCII violations: {audit['violation_count']}"
        )
        for v in audit["violations"]:
            print(f"  - [ASCII Line {v['line']}] {v['type']}: {v['content'][:80]}")
        for err in audit["mermaid_errors"]:
            print(f"  - [Mermaid Line {err['line_number']}] {err['rule']}: {err['message']}")
        for leak in audit["pdf_guidance_leaks"]:
            print(f"  - [Clean File Gate Leak] Found chat-only marker: {leak}")

        policy_ok = True
        if doc_path.name.upper() == "AGENTS.MD":
            pol = audit_test_policy_compliance(text)
            policy_ok = pol["passed"]
            print(f"  Zero-Test Policy Compliance: {pol['score']}% ({'PASS' if policy_ok else 'FAIL'})")
            if pol["missing_rules"]:
                print(f"  Missing policy rules: {', '.join(pol['missing_rules'])}")

        if not (audit["passed"] and policy_ok):
            sys.exit(1)
        return

    if args.command == "cache-stats":
        cache = DualLayerCache()
        print(json.dumps(cache.get_stats(), indent=2, ensure_ascii=False))
        return

    # State machine commands
    strict_lvl = MODE_TO_STRICT[args.mode] if args.mode else StrictLevel(args.strict_level)
    stack_mgr = TaskStackManager(file_path=args.stack_file, strict_level=strict_lvl)
    fsm = DeterministicStateMachine(stack_mgr, workspace_root=str(PROJECT_ROOT))

    if args.command == "init":
        archetype_id = args.archetype
        if args.brief and not archetype_id:
            router = LandingPagePromptRouter()
            routed = router.route_archetype(args.brief)
            if routed["blocked"]:
                print(f"BLOCKED: {routed['red_flag']['message']}", file=sys.stderr)
                sys.exit(2)
            archetype_id = routed["primary_archetype"]["id"]

        site_slug = validate_site_slug(args.site_slug) if args.site_slug else None
        task = TaskFrame(
            task_id=args.task_id,
            title=args.title,
            description=args.desc or args.brief,
            assigned_agent=args.agent,
            status=TaskStatus.PENDING,
            archetype_id=archetype_id,
            palette_from=args.palette_from,
            vibe_round=args.vibe_round,
            site_slug=site_slug,
            persona_tier=args.tier,
            allowed_files=list(args.allowed_files),
            max_lines_changed=args.max_lines,
        )
        stack_mgr.set_strict_level(strict_lvl)
        stack_mgr.push(task)
        init_state = fsm.state_for_agent(args.agent)
        stack_mgr.set_system_state(init_state)
        print(f"Initialized task '{args.task_id}' | State: {init_state.value} | Agent: {args.agent}")
        if archetype_id:
            print(f"Archetype: {archetype_id}")
        if site_slug:
            print(f"Site Slug: {site_slug}")
        return

    if args.command == "status":
        print(f"STATE: {stack_mgr.current_state.value} | STRICT: {stack_mgr.strict_level.value.upper()} | DEPTH: {len(stack_mgr.stack)}")
        top = stack_mgr.peek()
        if top:
            print(f"Top Task  : {top.task_id} — {top.title} ({top.status.value})")
            print(f"Agent     : {top.assigned_agent} | Tier: {top.persona_tier} | Archetype: {top.archetype_id or 'none'}")
            print(f"Budget    : steps={top.budget.current_steps}/{top.budget.max_steps}, retries={top.budget.current_retries}/{top.budget.max_retries}, tokens={top.budget.used_tokens}/{top.budget.max_tokens}, cost=${top.budget.used_cost_usd:.4f}/${top.budget.max_cost_usd:.2f}")
            print(f"Allowed   : {', '.join(top.allowed_files) if top.allowed_files else '(unrestricted)'}")
            print(f"Artifacts : {', '.join(top.artifacts) if top.artifacts else '(none)'}")
        else:
            print("Stack is empty.")
        return

    if args.command == "build-prompt":
        top = stack_mgr.peek()
        if not top:
            print("Cannot build prompt: Task stack is empty.", file=sys.stderr)
            sys.exit(1)
        builder = PromptOnDemandBuilder()
        prompt = builder.build_prompt(
            top,
            target_agent=args.agent,
            strict_level=stack_mgr.strict_level,
            vibe_round=args.vibe_round,
        )
        if args.output:
            out_path = Path(args.output)
            out_path.write_text(prompt, encoding="utf-8")
            print(f"Prompt saved to {out_path} ({len(prompt)} chars).")
        else:
            print(prompt)
        return

    if args.command == "transition":
        raw = args.input
        p = Path(raw)
        if p.exists() and p.is_file():
            raw = p.read_text(encoding="utf-8")
        res = fsm.step_with_raw_output(raw)
        print(f"Transition: {'SUCCESS' if res.success else 'REJECTED'} | {res.previous_state.value} -> {res.new_state.value} | Next: {res.next_agent or '(none)'}")
        print(f"Message   : {res.message}")
        if res.rejection_feedback:
            print(f"Feedback  : {res.rejection_feedback}")
        if not res.success:
            sys.exit(1)
        return

    if args.command == "verify":
        top = stack_mgr.peek()
        if not top:
            print("Stack is empty.", file=sys.stderr)
            sys.exit(1)
        verifier = DeterministicVerifier(str(PROJECT_ROOT))
        v_res = verifier.verify_artifacts(top.artifacts)
        print(v_res.summary())
        if not v_res.passed:
            for err in v_res.errors:
                print(f"  - {err}")
            sys.exit(1)
        return

    if args.command == "inspect-stack":
        print(json.dumps(stack_mgr.to_dict(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
