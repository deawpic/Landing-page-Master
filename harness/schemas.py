# -*- coding: utf-8 -*-
"""
Data schemas and contracts for the Landing-page-Master Deterministic State Machine.
Enhanced with FinOps Runaway Guard caps (tokens, USD cost, retries, steps)
and landing-page task metadata (archetype_id, site_slug, persona_tier).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
import time
from typing import Any, Dict, List, Optional


class StrictLevel(str, Enum):
    LENIENT = "lenient"
    STRICT = "strict"
    HARDCORE = "hardcore"


class AgentAction(str, Enum):
    PUSH_TASK = "push_task"
    POP_TASK = "pop_task"
    REQUEST_REVIEW = "request_review"
    SUBMIT_REVIEW = "submit_review"
    COMPLETE = "complete"
    FAIL = "fail"


class TaskStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    WAITING_REVIEW = "WAITING_REVIEW"
    VERIFYING = "VERIFYING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"
    ESCALATED = "ESCALATED"


class SystemState(str, Enum):
    IDLE = "IDLE"
    DISCOVERY = "DISCOVERY"
    DESIGN_SYSTEM = "DESIGN_SYSTEM"
    BUILDING = "BUILDING"
    PRE_HANDOFF_VERIFICATION = "PRE_HANDOFF_VERIFICATION"
    REVIEWING = "REVIEWING"
    QA_VERIFICATION = "QA_VERIFICATION"
    BLOCKED = "BLOCKED"
    ESCALATED = "ESCALATED"
    COMPLETED = "COMPLETED"


@dataclass
class VerificationReceipt:
    timestamp: float = field(default_factory=time.time)
    gate_type: str = "LIGHTWEIGHT_STATIC"
    verified_files: List[str] = field(default_factory=list)
    exit_code: int = 0
    status: str = "PASSED"
    details: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> VerificationReceipt:
        return cls(
            timestamp=float(data.get("timestamp", time.time())),
            gate_type=str(data.get("gate_type", "LIGHTWEIGHT_STATIC")),
            verified_files=list(data.get("verified_files", [])),
            exit_code=int(data.get("exit_code", 0)),
            status=str(data.get("status", "PASSED")),
            details=str(data.get("details", "")),
        )


@dataclass
class TaskBudget:
    """FinOps & Loop Circuit Breaker caps."""

    max_tokens: int = 50_000
    used_tokens: int = 0
    max_cost_usd: float = 1.00
    used_cost_usd: float = 0.0
    max_retries: int = 2
    current_retries: int = 0
    max_steps: int = 15
    current_steps: int = 0

    def is_exhausted(self) -> bool:
        return (
            self.current_retries >= self.max_retries
            or (self.max_tokens > 0 and self.used_tokens >= self.max_tokens)
            or (self.max_cost_usd > 0 and self.used_cost_usd >= self.max_cost_usd)
            or (self.max_steps > 0 and self.current_steps >= self.max_steps)
        )

    def exhaustion_reason(self) -> str:
        reasons: List[str] = []
        if self.current_retries >= self.max_retries:
            reasons.append(f"retries ({self.current_retries}/{self.max_retries})")
        if self.max_tokens > 0 and self.used_tokens >= self.max_tokens:
            reasons.append(f"tokens ({self.used_tokens}/{self.max_tokens})")
        if self.max_cost_usd > 0 and self.used_cost_usd >= self.max_cost_usd:
            reasons.append(f"cost (${self.used_cost_usd:.4f}/${self.max_cost_usd:.2f})")
        if self.max_steps > 0 and self.current_steps >= self.max_steps:
            reasons.append(f"steps ({self.current_steps}/{self.max_steps})")
        return ", ".join(reasons)

    def record_retry(self) -> None:
        self.current_retries += 1

    def record_step(self, tokens: int = 0, cost_usd: float = 0.0) -> None:
        self.current_steps += 1
        self.add_tokens(tokens)
        self.add_cost(cost_usd)

    def add_tokens(self, tokens: int) -> None:
        self.used_tokens += max(0, int(tokens))

    def add_cost(self, cost_usd: float) -> None:
        self.used_cost_usd += max(0.0, float(cost_usd))

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> TaskBudget:
        return cls(
            max_tokens=int(data.get("max_tokens", 50_000)),
            used_tokens=int(data.get("used_tokens", 0)),
            max_cost_usd=float(data.get("max_cost_usd", 1.00)),
            used_cost_usd=float(data.get("used_cost_usd", 0.0)),
            max_retries=int(data.get("max_retries", 2)),
            current_retries=int(data.get("current_retries", 0)),
            max_steps=int(data.get("max_steps", 15)),
            current_steps=int(data.get("current_steps", 0)),
        )


@dataclass
class TaskFrame:
    task_id: str
    parent_id: Optional[str] = None
    title: str = ""
    description: str = ""
    assigned_agent: str = "strategist_agent"
    status: TaskStatus = TaskStatus.PENDING
    archetype_id: Optional[str] = None
    palette_from: Optional[str] = None
    vibe_round: Optional[int] = None
    site_slug: Optional[str] = None
    persona_tier: int = 3
    artifacts: List[str] = field(default_factory=list)
    allowed_files: List[str] = field(default_factory=list)
    max_lines_changed: int = 200
    budget: TaskBudget = field(default_factory=TaskBudget)
    verification_receipt: Optional[VerificationReceipt] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "parent_id": self.parent_id,
            "title": self.title,
            "description": self.description,
            "assigned_agent": self.assigned_agent,
            "status": self.status.value if isinstance(self.status, TaskStatus) else str(self.status),
            "archetype_id": self.archetype_id,
            "palette_from": self.palette_from,
            "vibe_round": self.vibe_round,
            "site_slug": self.site_slug,
            "persona_tier": self.persona_tier,
            "artifacts": list(self.artifacts),
            "allowed_files": list(self.allowed_files),
            "max_lines_changed": self.max_lines_changed,
            "budget": self.budget.to_dict(),
            "verification_receipt": self.verification_receipt.to_dict() if self.verification_receipt else None,
            "metadata": dict(self.metadata),
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> TaskFrame:
        raw_status = data.get("status", TaskStatus.PENDING.value)
        try:
            status = TaskStatus(raw_status)
        except ValueError:
            status = TaskStatus.PENDING

        budget_data = data.get("budget", {})
        budget = TaskBudget.from_dict(budget_data) if isinstance(budget_data, dict) else TaskBudget()
        receipt_data = data.get("verification_receipt")
        receipt = VerificationReceipt.from_dict(receipt_data) if isinstance(receipt_data, dict) else None

        return cls(
            task_id=str(data.get("task_id", "")),
            parent_id=data.get("parent_id"),
            title=str(data.get("title", "")),
            description=str(data.get("description", "")),
            assigned_agent=str(data.get("assigned_agent", "strategist_agent")),
            status=status,
            archetype_id=data.get("archetype_id"),
            palette_from=data.get("palette_from"),
            vibe_round=int(data["vibe_round"]) if data.get("vibe_round") is not None else None,
            site_slug=data.get("site_slug"),
            persona_tier=int(data.get("persona_tier", 3)),
            artifacts=list(data.get("artifacts", [])),
            allowed_files=list(data.get("allowed_files", [])),
            max_lines_changed=int(data.get("max_lines_changed", 200)),
            budget=budget,
            verification_receipt=receipt,
            metadata=dict(data.get("metadata", {})),
            created_at=float(data.get("created_at", time.time())),
            updated_at=float(data.get("updated_at", time.time())),
        )


@dataclass
class StructuredOutput:
    action: AgentAction
    status: str
    summary: str
    artifacts: List[str] = field(default_factory=list)
    subtasks: Optional[List[Dict[str, Any]]] = None
    review_feedback: Optional[str] = None
    next_agent_hint: Optional[str] = None
    metrics: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "action": self.action.value if isinstance(self.action, AgentAction) else str(self.action),
            "status": self.status,
            "summary": self.summary,
            "artifacts": list(self.artifacts),
            "subtasks": self.subtasks,
            "review_feedback": self.review_feedback,
            "next_agent_hint": self.next_agent_hint,
            "metrics": dict(self.metrics),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> StructuredOutput:
        raw_action = str(data.get("action", AgentAction.COMPLETE.value)).lower()
        try:
            action = AgentAction(raw_action)
        except ValueError:
            if "pop" in raw_action:
                action = AgentAction.POP_TASK
            elif "push" in raw_action:
                action = AgentAction.PUSH_TASK
            elif "review" in raw_action and "request" in raw_action:
                action = AgentAction.REQUEST_REVIEW
            elif "review" in raw_action:
                action = AgentAction.SUBMIT_REVIEW
            elif "fail" in raw_action:
                action = AgentAction.FAIL
            else:
                action = AgentAction.COMPLETE

        return cls(
            action=action,
            status=str(data.get("status", "completed")),
            summary=str(data.get("summary", "")).strip(),
            artifacts=list(data.get("artifacts", [])),
            subtasks=data.get("subtasks"),
            review_feedback=data.get("review_feedback"),
            next_agent_hint=data.get("next_agent_hint"),
            metrics=dict(data.get("metrics", {})),
        )
