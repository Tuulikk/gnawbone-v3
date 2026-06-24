from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ExecutionStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class FlowchainStep:
    node: str
    data: dict[str, Any] = field(default_factory=dict)
    id: str | None = None
    inputs: dict[str, str] | None = None
    outputs: list[str] | None = None
    condition: str | None = None
    parallel: bool = False
    priority: int = 0


@dataclass
class FlowchainConfig:
    name: str = ""
    description: str | None = None
    flowchain: list[FlowchainStep] = field(default_factory=list)
    foundation: list[FlowchainStep] | None = None
    global_data: dict[str, Any] | None = None


@dataclass
class ExecutionContext:
    prev_data: dict[str, Any] = field(default_factory=dict)
    state_data: dict[str, Any] | None = None
    global_data: dict[str, Any] = field(default_factory=dict)
    foundation_data: dict[str, Any] = field(default_factory=dict)
    step_results: dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionResult:
    status: ExecutionStatus = ExecutionStatus.PENDING
    data: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    traceback: str | None = None
    execution_time: float | None = None
    step_results: dict[str, Any] | None = None
    global_data: dict[str, Any] | None = None
    foundation_data: dict[str, Any] | None = None

    @property
    def success(self) -> bool:
        return self.status == ExecutionStatus.COMPLETED

    @property
    def failed(self) -> bool:
        return self.status == ExecutionStatus.FAILED


@dataclass
class NodeResult:
    success: bool
    data: dict[str, Any] | None = None
    error: str | None = None

    @classmethod
    def ok(cls, data: dict[str, Any]) -> NodeResult:
        return cls(success=True, data=data)

    @classmethod
    def fail(cls, error: str) -> NodeResult:
        return cls(success=False, error=error)


NodeInput = dict[str, Any]
NodeOutput = dict[str, Any] | str | int | float | bool | list[Any]
