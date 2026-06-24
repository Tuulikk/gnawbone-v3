from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from gnawbone.core.agents.tools.base import ToolResult


class StepStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class PlanStep:
    id: str
    description: str
    tool: str | None = None
    args: dict[str, Any] = field(default_factory=dict)
    depends_on: list[str] = field(default_factory=list)
    status: StepStatus = StepStatus.PENDING
    result: Any = None
    error: str | None = None


@dataclass
class Plan:
    goal: str
    steps: list[PlanStep] = field(default_factory=list)


class PlanExecutor:
    def __init__(self, tools):
        self.tools = tools

    def execute(self, plan: Plan) -> Plan:
        completed: dict[str, Any] = {}

        for step in plan.steps:
            step.status = StepStatus.RUNNING

            deps_met = all(d in completed for d in step.depends_on)
            if not deps_met:
                step.status = StepStatus.SKIPPED
                step.error = "Dependencies not met"
                continue

            if step.tool is None:
                step.status = StepStatus.COMPLETED
                step.result = None
                completed[step.id] = None
                continue

            tool = self.tools.get(step.tool)
            if tool is None:
                step.status = StepStatus.FAILED
                step.error = f"Tool not found: {step.tool}"
                continue

            try:
                result = tool.execute(**step.args)
                if result.success:
                    step.status = StepStatus.COMPLETED
                    step.result = result.data or result.output
                    completed[step.id] = step.result
                else:
                    step.status = StepStatus.FAILED
                    step.error = result.error
            except Exception as e:
                step.status = StepStatus.FAILED
                step.error = str(e)

        return plan

    def format_result(self, plan: Plan) -> str:
        lines = [f"Plan: {plan.goal}", ""]
        for step in plan.steps:
            icon = {
                StepStatus.COMPLETED: "✅",
                StepStatus.FAILED: "❌",
                StepStatus.SKIPPED: "⏭️",
                StepStatus.RUNNING: "🔄",
                StepStatus.PENDING: "⬜",
            }.get(step.status, "❓")
            status_line = f"  {icon} {step.id}: {step.description}"
            if step.error:
                status_line += f" — {step.error}"
            lines.append(status_line)
        return "\n".join(lines)
