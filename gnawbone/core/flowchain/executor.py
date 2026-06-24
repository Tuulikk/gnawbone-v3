from __future__ import annotations

import time
import traceback
from typing import Any

from gnawbone.core.flowchain.resolver import VariableResolver
from gnawbone.core.nodes.registry import NodeRegistry
from gnawbone.core.types import (
    ExecutionContext,
    ExecutionResult,
    ExecutionStatus,
    FlowchainConfig,
    FlowchainStep,
    NodeOutput,
)


class FlowchainExecutor:
    def __init__(
        self,
        node_registry: NodeRegistry | None = None,
    ):
        self.node_registry = node_registry or NodeRegistry()
        self.resolver = VariableResolver()

    def execute(
        self,
        config: FlowchainConfig,
        state_data: dict[str, Any] | None = None,
        return_global_data: bool = False,
        initial_step_results: dict[str, Any] | None = None,
        initial_global_data: dict[str, Any] | None = None,
    ) -> ExecutionResult:
        start_time = time.monotonic()

        try:
            global_data = (config.global_data or {}).copy()
            if initial_global_data:
                global_data.update(initial_global_data)

            context = ExecutionContext(
                prev_data={},
                state_data=state_data,
                global_data=global_data,
                foundation_data={},
                step_results=initial_step_results or {},
            )

            if config.foundation:
                self._run_foundation(config.foundation, context)

            result_data = self._run_flowchain(config.flowchain, context)

            elapsed = time.monotonic() - start_time
            return ExecutionResult(
                status=ExecutionStatus.COMPLETED,
                data=result_data,
                execution_time=elapsed,
                step_results=context.step_results,
                global_data=context.global_data if return_global_data else None,
                foundation_data=context.foundation_data if return_global_data else None,
            )

        except Exception as e:
            elapsed = time.monotonic() - start_time
            return ExecutionResult(
                status=ExecutionStatus.FAILED,
                data={},
                error=str(e),
                traceback=traceback.format_exc(),
                execution_time=elapsed,
                step_results=context.step_results if "context" in dir() else {},
            )

    def _run_foundation(
        self,
        steps: list[FlowchainStep],
        context: ExecutionContext,
    ) -> None:
        for step in steps:
            result = self._execute_step(step, context)
            output_key = step.id or step.node
            context.foundation_data[output_key] = result

    def _run_flowchain(
        self,
        steps: list[FlowchainStep],
        context: ExecutionContext,
    ) -> dict[str, Any]:
        current_data: dict[str, Any] = {}

        for step in steps:
            context.prev_data = current_data
            result = self._execute_step(step, context)

            if step.id:
                context.step_results[step.id] = result

            if isinstance(result, dict):
                current_data = result
            else:
                current_data = {"result": result}

        return current_data

    def _execute_step(
        self,
        step: FlowchainStep,
        context: ExecutionContext,
    ) -> NodeOutput:
        resolved_data = self.resolver.resolve_variables(step.data, context)

        if step.inputs:
            for target_key, source_expr in step.inputs.items():
                resolved_value = self.resolver._resolve_expression(
                    source_expr, context
                )
                if resolved_value is not None:
                    resolved_data[target_key] = resolved_value

        return self.node_registry.execute_node(step.node, resolved_data)

    def execute_single_node(
        self,
        node_name: str,
        node_data: dict[str, Any] | None = None,
        prev_data: dict[str, Any] | None = None,
        state_data: dict[str, Any] | None = None,
        global_data: dict[str, Any] | None = None,
        foundation_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        try:
            context = ExecutionContext(
                prev_data=prev_data or {},
                state_data=state_data,
                global_data=global_data or {},
                foundation_data=foundation_data or {},
            )

            resolved_data = self.resolver.resolve_variables(
                node_data or {}, context
            )
            output = self.node_registry.execute_node(node_name, resolved_data)

            return {
                "status": "success",
                "node": node_name,
                "input": resolved_data,
                "output": output,
            }

        except Exception as e:
            return {
                "status": "error",
                "node": node_name,
                "error": str(e),
                "traceback": traceback.format_exc(),
            }
