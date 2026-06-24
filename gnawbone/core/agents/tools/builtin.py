from __future__ import annotations

import datetime
import re
from typing import Any

from gnawbone.core.agents.tools import Tool, ToolParameter, ToolParameterType, ToolResult, ToolRegistry


def tool_calculate(expression: str) -> ToolResult:
    try:
        allowed = re.sub(r"[^0-9+\-*/.()% ]", "", expression)
        result = eval(allowed, {"__builtins__": {}}, {})
        return ToolResult.ok(str(result), {"result": result})
    except Exception as e:
        return ToolResult.fail(f"Calculation error: {e}")


def tool_get_time(format: str = "%Y-%m-%d %H:%M:%S") -> ToolResult:
    now = datetime.datetime.now()
    return ToolResult.ok(now.strftime(format), {"timestamp": now.isoformat()})


def tool_search_text(text: str, pattern: str) -> ToolResult:
    try:
        matches = re.findall(pattern, text)
        count = len(matches)
        return ToolResult.ok(
            f"Found {count} match{'es' if count != 1 else ''}",
            {"matches": matches, "count": count},
        )
    except Exception as e:
        return ToolResult.fail(f"Search error: {e}")


def tool_transform_text(text: str, operation: str) -> ToolResult:
    if operation == "uppercase":
        result = text.upper()
    elif operation == "lowercase":
        result = text.lower()
    elif operation == "reverse":
        result = text[::-1]
    elif operation == "count":
        result = str(len(text))
    elif operation == "trim":
        result = text.strip()
    else:
        return ToolResult.fail(f"Unknown operation: {operation}")
    return ToolResult.ok(result, {"transformed": result})


BUILTIN_TOOLS = [
    Tool(
        name="calculate",
        description="Evaluate a mathematical expression",
        function=tool_calculate,
        parameters=[
            ToolParameter(
                name="expression",
                type=ToolParameterType.STRING,
                description="Math expression (e.g. '15 * 7 + 23')",
            ),
        ],
    ),
    Tool(
        name="get_current_time",
        description="Get the current date and time",
        function=tool_get_time,
        parameters=[
            ToolParameter(
                name="format",
                type=ToolParameterType.STRING,
                description="strftime format string",
                required=False,
            ),
        ],
    ),
    Tool(
        name="search_text",
        description="Search for a regex pattern in text",
        function=tool_search_text,
        parameters=[
            ToolParameter(
                name="text",
                type=ToolParameterType.STRING,
                description="Text to search in",
            ),
            ToolParameter(
                name="pattern",
                type=ToolParameterType.STRING,
                description="Regex pattern to search for",
            ),
        ],
    ),
    Tool(
        name="transform_text",
        description="Transform text: uppercase, lowercase, reverse, count, trim",
        function=tool_transform_text,
        parameters=[
            ToolParameter(
                name="text",
                type=ToolParameterType.STRING,
                description="Text to transform",
            ),
            ToolParameter(
                name="operation",
                type=ToolParameterType.STRING,
                description="Operation: uppercase, lowercase, reverse, count, trim",
            ),
        ],
    ),
]


def register_builtin_tools(registry: ToolRegistry) -> None:
    registry.register_multiple(BUILTIN_TOOLS)
