from __future__ import annotations

import json
from typing import Any

from gnawbone.core.agents.tools import Tool, ToolParameter, ToolParameterType, ToolResult, ToolRegistry
from gnawbone.core.nodes.registry import NodeRegistry


class NodeToolBridge:
    def __init__(self, node_registry: NodeRegistry | None = None):
        self.node_registry = node_registry or NodeRegistry()

    def tool_run_node(self, node: str, data: str) -> ToolResult:
        try:
            data_dict = json.loads(data) if isinstance(data, str) else data
            result = self.node_registry.execute_node(node, data_dict or {})
            return ToolResult.ok(
                json.dumps(result, ensure_ascii=False),
                {"node": node, "result": result},
            )
        except Exception as e:
            return ToolResult.fail(f"Node execution error: {e}")


def register_node_tools(registry: ToolRegistry, node_registry: NodeRegistry | None = None) -> NodeToolBridge:
    bridge = NodeToolBridge(node_registry)
    registry.register(
        Tool(
            name="run_node",
            description="Execute any registered node with JSON data",
            function=bridge.tool_run_node,
            parameters=[
                ToolParameter(name="node", type=ToolParameterType.STRING, description="Node ID (e.g. builtin.echo)"),
                ToolParameter(name="data", type=ToolParameterType.STRING, description="JSON data to pass to the node"),
            ],
        )
    )
    return bridge
