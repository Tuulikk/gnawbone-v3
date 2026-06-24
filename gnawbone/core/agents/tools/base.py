from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable


class ToolParameterType(str, Enum):
    STRING = "string"
    INTEGER = "integer"
    NUMBER = "number"
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"


@dataclass
class ToolParameter:
    name: str
    type: ToolParameterType = ToolParameterType.STRING
    description: str = ""
    required: bool = True

    def to_openai(self) -> dict[str, Any]:
        return {
            "type": self.type.value,
            "description": self.description,
        }


@dataclass
class ToolResult:
    success: bool
    output: str = ""
    data: Any = None
    error: str | None = None

    @classmethod
    def ok(cls, output: str, data: Any = None) -> ToolResult:
        return cls(success=True, output=output, data=data)

    @classmethod
    def fail(cls, error: str) -> ToolResult:
        return cls(success=False, error=error)


class Tool:
    def __init__(
        self,
        name: str,
        description: str,
        function: Callable[..., ToolResult],
        parameters: list[ToolParameter] | None = None,
    ):
        self.name = name
        self.description = description
        self.function = function
        self.parameters = parameters or []

    def execute(self, **kwargs: Any) -> ToolResult:
        try:
            return self.function(**kwargs)
        except Exception as e:
            return ToolResult.fail(str(e))

    def to_openai_tool(self) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        p.name: p.to_openai() for p in self.parameters
                    },
                    "required": [p.name for p in self.parameters if p.required],
                },
            },
        }


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def register_multiple(self, tools: list[Tool]) -> None:
        for tool in tools:
            self.register(tool)

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name)

    def list_tools(self) -> list[str]:
        return list(self._tools.keys())

    def has(self, name: str) -> bool:
        return name in self._tools

    def to_openai_tools(self) -> list[dict[str, Any]]:
        return [t.to_openai_tool() for t in self._tools.values()]
