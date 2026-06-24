from __future__ import annotations

"""
Gnawbone MCP Server — exposes flowchains, providers, and agents as MCP tools.

Usage:
  python3 -m gnawbone.api.mcp

Requires: pip install mcp
"""

import json
from typing import Any

from gnawbone.api.python import Gnawbone

try:
    from mcp.server import Server
    from mcp.server.models import InitializationOptions
    from mcp.server.stdio import stdio_server
    from mcp.types import (
        Tool,
        TextContent,
        ServerCapabilities,
        ToolsCapability,
    )

    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False


def create_mcp_server(gb: Gnawbone | None = None) -> Any:
    if not MCP_AVAILABLE:
        raise ImportError("MCP not available. Install with: pip install mcp")

    gb = gb or Gnawbone()
    server = Server("gnawbone")

    @server.list_tools()
    async def list_tools() -> list[Tool]:
        nodes = gb.list_nodes()
        node_descs = "\n".join(f"  - {n}" for n in nodes[:20])

        return [
            Tool(
                name="run_flowchain",
                description="Execute a flowchain from a JSON file path",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Path to flowchain JSON file"},
                        "data": {"type": "object", "description": "Optional input data"},
                    },
                    "required": ["path"],
                },
            ),
            Tool(
                name="chat",
                description="Send a chat message to an LLM provider",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "provider": {"type": "string", "description": "Provider name (ollama, lmstudio, openai)", "default": "ollama"},
                        "message": {"type": "string", "description": "User message"},
                        "model": {"type": "string", "description": "Model name (optional)"},
                    },
                    "required": ["message"],
                },
            ),
            Tool(
                name="list_providers",
                description="List all registered LLM providers",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
            Tool(
                name="list_nodes",
                description="List all registered flowchain nodes",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
        if name == "run_flowchain":
            try:
                result = gb.run_flowchain(arguments["path"], arguments.get("data"))
                return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
            except Exception as e:
                return [TextContent(type="text", text=f"Error: {e}")]

        elif name == "chat":
            try:
                response = gb.chat(arguments.get("provider", "ollama"), arguments["message"], arguments.get("model"))
                return [TextContent(type="text", text=response)]
            except Exception as e:
                return [TextContent(type="text", text=f"Error: {e}")]

        elif name == "list_providers":
            return [TextContent(type="text", text=json.dumps(gb.list_providers(), ensure_ascii=False, indent=2))]

        elif name == "list_nodes":
            return [TextContent(type="text", text=json.dumps(gb.list_nodes(), ensure_ascii=False, indent=2))]

        else:
            raise ValueError(f"Unknown tool: {name}")

    return server


async def serve(gb: Gnawbone | None = None) -> None:
    if not MCP_AVAILABLE:
        raise ImportError("MCP not available")

    server = create_mcp_server(gb)

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="gnawbone-mcp",
                server_version="3.0.0",
                capabilities=ServerCapabilities(tools=ToolsCapability(listChanged=False)),
            ),
        )


def main() -> None:
    import asyncio
    asyncio.run(serve())


if __name__ == "__main__":
    main()
