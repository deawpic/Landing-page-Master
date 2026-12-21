# -*- coding: utf-8 -*-
"""
Deterministic State Machine (Landing-page-Master Control Plane).

Enforces:
- Pillar 5: Early-Exit Red Flag Interceptor on structured outputs & summaries
- FinOps Circuit Breaker: tokens, USD cost, retries, and max steps
- Stack Hygiene: Allowed-file boundary checks
- Atomic Decomposition: Blast radius enforcement
- Mandatory Verification before Pop with VerificationReceipt
- Deterministic agent handoffs: builder -> reviewer -> qa
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from harness.red_flag_interceptor import RedFlagInterceptor
from harness.sanitizer import OutputSanitizer
from harness.schemas import (
    AgentAction,
    StrictLevel,
    StructuredOutput,
    SystemState,
    TaskFrame,
    TaskStatus,
    VerificationReceipt,
)
from harness.task_stack import TaskStackManager
from harness.verifier import DeterministicVerifier, VerificationResult


@dataclass
class TransitionResult:
    success: bool
    previous_state: SystemState
    new_state: SystemState
    next_agent: Optional[str]
    message: str
    rejection_feedback: Optional[str] = None
    verification_result: Optional[VerificationResult] = None
    verification_receipt: Optional[VerificationReceipt] = None


class DeterministicStateMachine:
    """Central deterministic orchestrator enforcing Landing-page-Master standards."""

    def __init__(self, stack_manager: TaskStackManager, workspace_root: str = "."):
        self.stack = stack_manager
        self.verifier = DeterministicVerifier(workspace_root)
        self.workspace_root = workspace_root

    @property
    def current_state(self) -> SystemState:
        return self.stack.current_state

    @property
    def strict_level(self) -> StrictLevel:
        return self.stack.strict_level

    @staticmethod
    def state_for_agent(agent: Optional[str]) -> SystemState:
        if agent == "strategist_agent":
            return SystemState.DISCOVERY
        if agent == "design_architect_agent":
            return SystemState.DESIGN_SYSTEM
        if agent == "reviewer_agent":
            return SystemState.REVIEWING
        if agent == "qa_agent":
            return SystemState.QA_VERIFICATION
        return SystemState.BUILDING

    def _collect_exempt_files(self, active_task_id: str) -> List[str]:
        exempt: List[str] = []
        for frame in self.stack.stack:
            if frame.task_id != active_task_id:
                exempt.extend(frame.allowed_files)
                exempt.extend(frame.artifacts)
        for hist in self.stack.history:
            exempt.extend(hist.get("allowed_files", []))
            exempt.extend(hist.get("artifacts", []))
        return exempt

    def step_with_raw_output(self, raw_output: str) -> TransitionResult:
        enforce_brevity = self.strict_level in (StrictLevel.STRICT, StrictLevel.HARDCORE)
        structured_out, error = OutputSanitizer.parse_structured_output(
            raw_output,
            enforce_brevity=enforce_brevity,
            max_summary_chars=250,
            max_feedback_chars=1000,
        )
        if error or not structured_out:
            top = self.stack.peek()
            curr_state = self.current_state
            if top:
                top.budget.record_retry()
                self.stack.save()
            return TransitionResult(
                success=False,
                previous_state=curr_state,
                new_state=curr_state,
                next_agent=top.assigned_agent if top else None,
                message="Structured Output parsing failed.",
                rejection_feedback=f"Output must be valid JSON: {error}",
            )
        return self.transition(structured_out)

    def transition(self, output: StructuredOutput) -> TransitionResult:
        prev_state = self.current_state
        top = self.stack.peek()

        if not top and output.action != AgentAction.PUSH_TASK:
            return TransitionResult(
                success=False,
                previous_state=prev_state,
                new_state=SystemState.IDLE,
                next_agent=None,
                message="Cannot transition: Task stack is empty.",
            )

        # Pillar 5: Early-Exit Red Flag Interceptor on summary / feedback
        combined_text = f"{output.summary}\n{output.review_feedback or ''}"
        rf = RedFlagInterceptor.scan_text(combined_text, source_label="agent_output")
        if rf["triggered"]:
            if top:
                top.status = TaskStatus.BLOCKED
            self.stack.set_system_state(SystemState.ESCALATED)
            return TransitionResult(
                success=False,
                previous_state=prev_state,
                new_state=SystemState.ESCALATED,
                next_agent=None,
                message=rf["message"],
                rejection_feedback=rf["message"],
            )

        # FinOps Circuit Breaker & Step Counting
        if top:
            tokens = int(output.metrics.get("tokens_estimated", 0)) if output.metrics else 0
            cost_usd = float(output.metrics.get("cost_usd_estimated", 0.0)) if output.metrics else 0.0
            top.budget.record_step(tokens=tokens, cost_usd=cost_usd)
            if top.budget.is_exhausted():
                reason = top.budget.exhaustion_reason()
                self.stack.set_system_state(SystemState.ESCALATED)
                return TransitionResult(
                    success=False,
                    previous_state=prev_state,
                    new_state=SystemState.ESCALATED,
                    next_agent=None,
                    message=f"FinOps / Loop Circuit Breaker tripped: {reason}",
                    rejection_feedback=f"Budget exhausted: {reason}",
                )
            self.stack.save()

        action = output.action

        # Rule 1: File Boundary Check
        if top and action in (
            AgentAction.PUSH_TASK,
            AgentAction.REQUEST_REVIEW,
            AgentAction.COMPLETE,
            AgentAction.POP_TASK,
        ):
            if top.allowed_files and self.strict_level in (StrictLevel.STRICT, StrictLevel.HARDCORE):
                exempt_files = self._collect_exempt_files(top.task_id)
                is_clean, unauth_files = self.verifier.check_file_boundaries(
                    top.allowed_files, exempt_files=exempt_files
                )
                if not is_clean:
                    top.budget.record_retry()
                    self.stack.save()
                    err_msg = (
                        f"Stack Hygiene Violation: Unauthorized file(s) touched: {', '.join(unauth_files)}. "
                        f"Allowed: {', '.join(top.allowed_files)}."
                    )
                    return TransitionResult(
                        success=False,
                        previous_state=prev_state,
                        new_state=prev_state,
                        next_agent=top.assigned_agent,
                        message="Boundary check failed.",
                        rejection_feedback=err_msg,
                    )

        # Rule 2: Blast Radius Check (Hardcore blocks, Strict warns)
        if top and action in (AgentAction.REQUEST_REVIEW, AgentAction.COMPLETE):
            is_design_agent = top.assigned_agent in ("strategist_agent", "design_architect_agent")
            if not is_design_agent and self.strict_level == StrictLevel.HARDCORE:
                within_radius, blast_reason = self.verifier.check_blast_radius(
                    max_lines=top.max_lines_changed,
                    max_files=4,
                    target_files=top.allowed_files or top.artifacts or None,
                )
                if not within_radius:
                    top.budget.record_retry()
                    self.stack.save()
                    return TransitionResult(
                        success=False,
                        previous_state=prev_state,
                        new_state=prev_state,
                        next_agent=top.assigned_agent,
                        message="Atomic Decomposition blast radius exceeded.",
                        rejection_feedback=f"Atomic Decomposition Violation: {blast_reason}",
                    )

        # 1. PUSH_TASK
        if action == AgentAction.PUSH_TASK:
            if not output.subtasks:
                return TransitionResult(
                    success=False,
                    previous_state=prev_state,
                    new_state=prev_state,
                    next_agent=top.assigned_agent if top else None,
                    message="action='push_task' requires 'subtasks' list.",
                    rejection_feedback="Provide at least one subtask in 'subtasks'.",
                )

            if top and output.artifacts:
                self.stack.update_top(status=TaskStatus.IN_PROGRESS, artifacts=output.artifacts)
                ver_res = self.verifier.verify_artifacts(top.artifacts)
                if not ver_res.passed:
                    top.budget.record_retry()
                    self.stack.save()
                    return TransitionResult(
                        success=False,
                        previous_state=prev_state,
                        new_state=prev_state,
                        next_agent=top.assigned_agent,
                        message="Artifact verification failed before pushing subtasks.",
                        rejection_feedback=ver_res.summary(),
                        verification_result=ver_res,
                    )

            parent_id = top.task_id if top else None
            parent_archetype = top.archetype_id if top else None
            parent_slug = top.site_slug if top else None
            parent_tier = top.persona_tier if top else 3

            for sub_data in reversed(output.subtasks):
                task_id = str(sub_data.get("task_id", f"SUB-{len(self.stack.stack) + 1}"))
                allowed = sub_data.get("allowed_files", [])
                sub_frame = TaskFrame(
                    task_id=task_id,
                    parent_id=parent_id,
                    title=str(sub_data.get("title", "")),
                    description=str(sub_data.get("description", "")),
                    assigned_agent=str(sub_data.get("assigned_agent", "builder_agent")),
                    status=TaskStatus.PENDING,
                    archetype_id=sub_data.get("archetype_id", parent_archetype),
                    site_slug=sub_data.get("site_slug", parent_slug),
                    persona_tier=int(sub_data.get("persona_tier", parent_tier)),
                    allowed_files=list(allowed) if isinstance(allowed, list) else [],
                    max_lines_changed=int(sub_data.get("max_lines_changed", 200)),
                )
                self.stack.push(sub_frame)

            new_top = self.stack.peek()
            next_agent = new_top.assigned_agent if new_top else "builder_agent"
            new_state = self.state_for_agent(next_agent)
            self.stack.set_system_state(new_state)
            return TransitionResult(
                success=True,
                previous_state=prev_state,
                new_state=new_state,
                next_agent=next_agent,
                message=f"Pushed {len(output.subtasks)} subtask(s) to stack.",
            )

        # 2. REQUEST_REVIEW or COMPLETE
        if action in (AgentAction.REQUEST_REVIEW, AgentAction.COMPLETE):
            assert top is not None
            if output.artifacts:
                self.stack.update_top(artifacts=output.artifacts)

            ver_res = self.verifier.verify_artifacts(top.artifacts)
            if not ver_res.passed:
                top.budget.record_retry()
                if top.budget.is_exhausted():
                    self.stack.set_system_state(SystemState.ESCALATED)
                    return TransitionResult(
                        success=False,
                        previous_state=prev_state,
                        new_state=SystemState.ESCALATED,
                        next_agent=None,
                        message="Circuit breaker tripped during pre-handoff verification.",
                        rejection_feedback=ver_res.summary(),
                        verification_result=ver_res,
                    )
                fallback_state = self.state_for_agent(top.assigned_agent)
                self.stack.set_system_state(fallback_state)
                return TransitionResult(
                    success=False,
                    previous_state=prev_state,
                    new_state=fallback_state,
                    next_agent=top.assigned_agent,
                    message="Pre-handoff verification failed. Handed back to implementer.",
                    rejection_feedback=ver_res.summary(),
                    verification_result=ver_res,
                )

            self.stack.update_top(status=TaskStatus.WAITING_REVIEW)
            new_state = SystemState.REVIEWING
            self.stack.set_system_state(new_state)
            return TransitionResult(
                success=True,
                previous_state=prev_state,
                new_state=new_state,
                next_agent="reviewer_agent",
                message="Pre-handoff verification passed. Handed off to reviewer_agent.",
                verification_result=ver_res,
                verification_receipt=ver_res.receipt,
            )

        # 3. SUBMIT_REVIEW
        if action == AgentAction.SUBMIT_REVIEW:
            assert top is not None
            if output.status == "changes_requested":
                top.budget.record_retry()
                if top.budget.is_exhausted():
                    self.stack.set_system_state(SystemState.ESCALATED)
                    return TransitionResult(
                        success=False,
                        previous_state=prev_state,
                        new_state=SystemState.ESCALATED,
                        next_agent=None,
                        message="Circuit breaker tripped: Max review iterations exceeded.",
                        rejection_feedback=output.review_feedback or "Max review iterations exceeded.",
                    )
                self.stack.update_top(status=TaskStatus.IN_PROGRESS)
                next_agent = top.assigned_agent
                new_state = self.state_for_agent(next_agent)
                self.stack.set_system_state(new_state)
                return TransitionResult(
                    success=True,
                    previous_state=prev_state,
                    new_state=new_state,
                    next_agent=next_agent,
                    message="Changes requested by reviewer_agent. Routed back to implementer.",
                    rejection_feedback=output.review_feedback,
                )

            if output.status in ("approved", "completed"):
                self.stack.update_top(status=TaskStatus.VERIFYING)
                self.stack.set_system_state(SystemState.QA_VERIFICATION)
                return TransitionResult(
                    success=True,
                    previous_state=prev_state,
                    new_state=SystemState.QA_VERIFICATION,
                    next_agent="qa_agent",
                    message="Review approved. Transitioned to qa_agent Verification Gate.",
                )

        # 4. POP_TASK
        if action == AgentAction.POP_TASK:
            assert top is not None
            if output.artifacts:
                self.stack.update_top(artifacts=output.artifacts)

            ver_res = None
            if top.artifacts:
                ver_res = self.verifier.verify_artifacts(top.artifacts)
                if not ver_res.passed:
                    top.budget.record_retry()
                    self.stack.save()
                    return TransitionResult(
                        success=False,
                        previous_state=prev_state,
                        new_state=prev_state,
                        next_agent=top.assigned_agent,
                        message="Mandatory Verification before Pop failed.",
                        rejection_feedback=f"Cannot pop task: {ver_res.summary()}",
                        verification_result=ver_res,
                    )

            receipt = ver_res.receipt if ver_res else VerificationReceipt(
                details=f"Task {top.task_id} completed without file artifacts."
            )
            popped = self.stack.pop(completion_summary=output.summary, verification_receipt=receipt)
            if self.stack.is_empty():
                self.stack.set_system_state(SystemState.COMPLETED)
                return TransitionResult(
                    success=True,
                    previous_state=prev_state,
                    new_state=SystemState.COMPLETED,
                    next_agent=None,
                    message=f"Task {popped.task_id if popped else ''} popped. All tasks completed!",
                    verification_receipt=receipt,
                )

            new_top = self.stack.peek()
            next_agent = new_top.assigned_agent if new_top else "builder_agent"
            new_state = self.state_for_agent(next_agent)
            self.stack.set_system_state(new_state)
            return TransitionResult(
                success=True,
                previous_state=prev_state,
                new_state=new_state,
                next_agent=next_agent,
                message=f"Task {popped.task_id if popped else ''} verified and popped. Resuming {new_top.task_id if new_top else ''}.",
                verification_receipt=receipt,
            )

        # 5. FAIL
        if action == AgentAction.FAIL:
            assert top is not None
            top.status = TaskStatus.FAILED
            self.stack.set_system_state(SystemState.ESCALATED)
            return TransitionResult(
                success=False,
                previous_state=prev_state,
                new_state=SystemState.ESCALATED,
                next_agent=None,
                message=f"Task failed: {output.summary}",
                rejection_feedback=output.summary,
            )

        return TransitionResult(
            success=False,
            previous_state=prev_state,
            new_state=prev_state,
            next_agent=top.assigned_agent if top else None,
            message=f"Unhandled action '{action.value}'.",
        )
