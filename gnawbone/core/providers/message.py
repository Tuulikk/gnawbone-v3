from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, AsyncGenerator


class Role(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


@dataclass
class ChatMessage:
    role: Role
    content: str
    name: str | None = None
    tool_calls: list[dict[str, Any]] | None = None
    tool_call_id: str | None = None

    @classmethod
    def system(cls, content: str) -> ChatMessage:
        return cls(role=Role.SYSTEM, content=content)

    @classmethod
    def user(cls, content: str) -> ChatMessage:
        return cls(role=Role.USER, content=content)

    @classmethod
    def assistant(cls, content: str = "") -> ChatMessage:
        return cls(role=Role.ASSISTANT, content=content)

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"role": self.role.value, "content": self.content}
        if self.name:
            d["name"] = self.name
        if self.tool_calls:
            d["tool_calls"] = self.tool_calls
        if self.tool_call_id:
            d["tool_call_id"] = self.tool_call_id
        return d


@dataclass
class ChatResponse:
    content: str
    role: Role = Role.ASSISTANT
    finish_reason: str | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    tool_calls: list[dict[str, Any]] | None = None

    @property
    def text(self) -> str:
        return self.content


@dataclass
class StreamChunk:
    content: str = ""
    done: bool = False
    finish_reason: str | None = None


@dataclass
class ModelInfo:
    id: str
    provider: str
    name: str
    description: str = ""
    context_length: int = 0
    capabilities: set[str] = field(default_factory=set)
    category: str = "general"
    size: str = "medium"


class ModelCategory(str, Enum):
    GENERAL = "general"
    CODE = "code"
    CHAT = "chat"
    INSTRUCT = "instruct"
    VISION = "vision"
    REASONING = "reasoning"
    EMBEDDING = "embedding"
