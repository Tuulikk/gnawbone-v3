from __future__ import annotations

import os
import re
from typing import Any

from gnawbone.core.types import ExecutionContext

_VARIABLE_PATTERN = re.compile(
    r"\$\{(\$?\w+(?:\.\w+)*)\}|\$(\w+(?:\.\w+)*)"
)


class VariableResolver:
    def resolve_variables(
        self,
        data: dict[str, Any],
        context: ExecutionContext,
    ) -> dict[str, Any]:
        resolved: dict[str, Any] = {}
        for key, value in data.items():
            resolved[key] = self._resolve_value(value, context)
        return resolved

    def _resolve_value(self, value: Any, context: ExecutionContext) -> Any:
        if isinstance(value, str):
            return self._resolve_string(value, context, keep_type=True)
        if isinstance(value, dict):
            return {k: self._resolve_value(v, context) for k, v in value.items()}
        if isinstance(value, list):
            return [self._resolve_value(item, context) for item in value]
        return value

    def _resolve_string(self, text: str, context: ExecutionContext, keep_type: bool = False) -> Any:
        match = _VARIABLE_PATTERN.fullmatch(text.strip())
        if match:
            expr = match.group(1) or match.group(2)
            if expr:
                resolved = self._resolve_expression(f"${expr}", context)
                if resolved is not None:
                    return resolved

        def replacer(match: re.Match) -> str:
            expr = match.group(1) or match.group(2)
            if expr:
                resolved = self._resolve_expression(f"${expr}", context)
                if resolved is not None:
                    return str(resolved)
            return match.group(0)

        return _VARIABLE_PATTERN.sub(replacer, text)

    def _resolve_expression(self, expr: str, context: ExecutionContext) -> Any:
        if expr.startswith("$prev"):
            return self._resolve_dot_path(expr[5:], context.prev_data)
        if expr.startswith("$step."):
            path = expr[6:]
            step_id, _, rest = path.partition(".")
            step_result = context.step_results.get(step_id, {})
            return self._resolve_dot_path(f".{rest}" if rest else "", step_result)
        if expr.startswith("$global."):
            return self._resolve_dot_path(expr[8:], context.global_data)
        if expr.startswith("$foundation."):
            return self._resolve_dot_path(expr[12:], context.foundation_data)
        if expr.startswith("$state."):
            return self._resolve_dot_path(expr[7:], context.state_data or {})
        if expr.startswith("$env."):
            return os.environ.get(expr[5:], "")
        if expr.startswith("$input."):
            return self._resolve_dot_path(expr[7:], context.state_data or {})
        if expr.startswith("$source."):
            return self._resolve_dot_path(expr[8:], context.prev_data)
        return None

    def _resolve_dot_path(self, path: str, data: Any) -> Any:
        if not path or not data:
            return data if not path else None

        parts = path.strip(".").split(".")
        current = data
        for part in parts:
            if isinstance(current, dict):
                current = current.get(part)
            elif isinstance(current, (list, tuple)):
                try:
                    current = current[int(part)]
                except (ValueError, IndexError):
                    return None
            else:
                return None
            if current is None:
                return None
        return current
