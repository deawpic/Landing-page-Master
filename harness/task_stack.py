# -*- coding: utf-8 -*-
"""
Task Call-Stack Engine.
Manages the persistent hierarchical call-stack in stack.json with atomic writes.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import time
from typing import Any, Dict, List, Optional
import uuid

from harness.schemas import StrictLevel, SystemState, TaskFrame, TaskStatus, VerificationReceipt


class TaskStackManager:
    """Manages the persistent task stack backed by stack.json."""

    def __init__(
        self,
        file_path: str = "stack.json",
        session_id: Optional[str] = None,
        strict_level: StrictLevel = StrictLevel.STRICT,
    ):
        self.file_path = Path(file_path).resolve()
        self.session_id = session_id or f"lp-{uuid.uuid4().hex[:8]}"
        self.current_state = SystemState.IDLE
        self.strict_level = strict_level
        self.stack: List[TaskFrame] = []
        self.history: List[Dict[str, Any]] = []
        self.metadata: Dict[str, Any] = {}
        self.created_at = time.time()
        self.updated_at = time.time()

        if self.file_path.exists():
            self.load()

    def is_empty(self) -> bool:
        return len(self.stack) == 0

    def peek(self) -> Optional[TaskFrame]:
        return self.stack[-1] if self.stack else None

    def push(self, task: TaskFrame) -> None:
        self.stack.append(task)
        self.updated_at = time.time()
        self.save()

    def pop(
        self,
        completion_summary: str = "",
        verification_receipt: Optional[VerificationReceipt] = None,
    ) -> Optional[TaskFrame]:
        if not self.stack:
            return None

        popped = self.stack.pop()
        popped.status = TaskStatus.COMPLETED
        popped.updated_at = time.time()
        if verification_receipt:
            popped.verification_receipt = verification_receipt

        record = popped.to_dict()
        record["completed_at"] = time.time()
        record["completion_summary"] = completion_summary
        if verification_receipt:
            record["verification_receipt"] = verification_receipt.to_dict()

        self.history.append(record)
        self.updated_at = time.time()
        self.save()
        return popped

    def update_top(
        self,
        status: Optional[TaskStatus] = None,
        artifacts: Optional[List[str]] = None,
        allowed_files: Optional[List[str]] = None,
        assigned_agent: Optional[str] = None,
        tokens_used: int = 0,
        cost_usd: float = 0.0,
        increment_retry: bool = False,
    ) -> Optional[TaskFrame]:
        top = self.peek()
        if not top:
            return None

        if status is not None:
            top.status = status
        if artifacts is not None:
            existing = set(top.artifacts)
            for art in artifacts:
                if art not in existing:
                    top.artifacts.append(art)
                    existing.add(art)
        if allowed_files is not None:
            existing_allowed = set(top.allowed_files)
            for af in allowed_files:
                if af not in existing_allowed:
                    top.allowed_files.append(af)
                    existing_allowed.add(af)
        if assigned_agent is not None:
            top.assigned_agent = assigned_agent
        if tokens_used > 0:
            top.budget.add_tokens(tokens_used)
        if cost_usd > 0:
            top.budget.add_cost(cost_usd)
        if increment_retry:
            top.budget.record_retry()

        top.updated_at = time.time()
        self.updated_at = time.time()
        self.save()
        return top

    def set_system_state(self, state: SystemState) -> None:
        self.current_state = state
        self.updated_at = time.time()
        self.save()

    def set_strict_level(self, level: StrictLevel) -> None:
        self.strict_level = level
        self.updated_at = time.time()
        self.save()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "current_state": self.current_state.value if isinstance(self.current_state, SystemState) else str(self.current_state),
            "strict_level": self.strict_level.value if isinstance(self.strict_level, StrictLevel) else str(self.strict_level),
            "stack_depth": len(self.stack),
            "stack": [task.to_dict() for task in self.stack],
            "history": self.history,
            "metadata": self.metadata,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    def save(self) -> None:
        """Atomic write to stack.json via temporary sibling file."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = self.file_path.with_suffix(".json.tmp")
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, self.file_path)

    def load(self) -> None:
        if not self.file_path.exists():
            return
        with open(self.file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.session_id = data.get("session_id", self.session_id)
        try:
            self.current_state = SystemState(data.get("current_state", SystemState.IDLE.value))
        except ValueError:
            self.current_state = SystemState.IDLE
        try:
            self.strict_level = StrictLevel(data.get("strict_level", StrictLevel.STRICT.value))
        except ValueError:
            self.strict_level = StrictLevel.STRICT

        self.metadata = data.get("metadata", {})
        self.created_at = float(data.get("created_at", time.time()))
        self.updated_at = float(data.get("updated_at", time.time()))
        self.history = list(data.get("history", []))
        self.stack = [TaskFrame.from_dict(item) for item in data.get("stack", [])]
