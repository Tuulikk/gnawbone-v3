from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, AsyncGenerator

from gnawbone.core.agents.session import Conversation
from gnawbone.core.agents.tools import ToolRegistry, ToolResult
from gnawbone.core.agents.tools.builtin import register_builtin_tools
from gnawbone.core.agents.tools.files import register_file_tools
from gnawbone.core.agents.tools.nodes import register_node_tools
from gnawbone.core.nodes.registry import NodeRegistry
from gnawbone.core.providers.base import BaseProvider
from gnawbone.core.providers.message import ChatMessage
from gnawbone.core.providers.registry import ProviderRegistry


_TOOL_BLOCK_RE = re.compile(
    r"```tool\s*\n(.*?)```", re.DOTALL
)
_TOOL_CALL_RE = re.compile(
    r'<tool_call>\s*(\{.*?\})\s*</tool_call>', re.DOTALL
)


@dataclass
class AgentConfig:
    name: str = "agent"
    system_prompt: str = "You are a helpful assistant."
    provider_name: str = "ollama"
    model: str | None = None
    temperature: float | None = None
    max_tokens: int | None = None
    max_tool_calls: int = 10
    tools_enabled: bool = True
    file_tools_enabled: bool = True
    workspace: str | None = None


class Agent:
    def __init__(
        self,
        config: AgentConfig,
        tools: ToolRegistry | None = None,
        provider: BaseProvider | None = None,
    ):
        self.config = config
        self.conversation = Conversation()
        self.tools = tools or ToolRegistry()
        self.provider = provider or self._resolve_provider()

        if config.system_prompt and not self.conversation.messages:
            self.conversation.add_system(config.system_prompt)

        if config.tools_enabled:
            register_builtin_tools(self.tools)
            if config.file_tools_enabled:
                register_file_tools(self.tools, config.workspace)

    def _resolve_provider(self) -> BaseProvider:
        registry = ProviderRegistry.get_instance()
        provider = registry.get(self.config.provider_name)
        if provider is not None:
            return provider
        raise ValueError(f"Provider '{self.config.provider_name}' not found")

    def add_tool(self, tool) -> None:
        self.tools.register(tool)

    def register_nodes(self, node_registry: NodeRegistry) -> None:
        register_node_tools(self.tools, node_registry)

    async def chat(
        self,
        message: str,
    ) -> str:
        self.conversation.add_user(message)
        full_response = await self._execute()
        return full_response

    async def chat_stream(
        self,
        message: str,
    ) -> AsyncGenerator[str, None]:
        self.conversation.add_user(message)
        async for chunk in self._execute_stream():
            yield chunk

    async def _execute(self) -> str:
        tool_calls = 0

        while True:
            messages = self.conversation.to_list()
            current_tools = None

            if self.config.tools_enabled and self.tools.list_tools():
                current_tools = self.tools.to_openai_tools()

            response = await self.provider.chat(
                messages=[
                    ChatMessage(**m) if isinstance(m, dict) else m
                    for m in messages
                ],
                model=self.config.model,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens if not current_tools else None,
            )

            content = response.content or ""

            # Check for tool calls in response
            tool_results = []
            if response.tool_calls:
                for tc in response.tool_calls:
                    tool_calls += 1
                    if tool_calls > self.config.max_tool_calls:
                        content += "\n(Max tool calls reached)"
                        break

                    name = tc.get("function", {}).get("name", "")
                    args_str = tc.get("function", {}).get("arguments", "{}")
                    try:
                        args = json.loads(args_str) if isinstance(args_str, str) else args_str
                    except json.JSONDecodeError:
                        args = {}

                    tool = self.tools.get(name)
                    if tool:
                        result = tool.execute(**args)
                        tool_results.append({"tool": name, "result": result.output if result.success else f"Error: {result.error}"})
                        self.conversation.messages.append(
                            ChatMessage(
                                role="tool",
                                content=result.output if result.success else f"Error: {result.error}",
                                name=name,
                                tool_call_id=tc.get("id"),
                            )
                        )
                    else:
                        tool_results.append({"tool": name, "result": f"Unknown tool: {name}"})

            # Check for ```tool blocks in content
            if not response.tool_calls and self.config.tools_enabled:
                tool_match = _TOOL_BLOCK_RE.search(content)
                if tool_match:
                    try:
                        tc = json.loads(tool_match.group(1))
                        name = tc.get("name", tc.get("tool", ""))
                        args = tc.get("arguments", tc.get("args", {}))
                        tool = self.tools.get(name)
                        if tool:
                            tool_calls += 1
                            fresult = tool.execute(**args)
                            self.conversation.messages.append(
                                ChatMessage.tool(
                                    content=fresult.output if fresult.success else f"Error: {fresult.error}",
                                    name=name,
                                )
                            )
                            continue
                    except (json.JSONDecodeError, Exception):
                        pass

            if not tool_results and not response.tool_calls:
                self.conversation.add_assistant(content)
                return content

        # Fallback
        self.conversation.add_assistant(content or "No response generated")
        return content or "No response generated"

    async def _execute_stream(self) -> AsyncGenerator[str, None]:
        full = await self._execute()
        yield full

    def reset(self) -> None:
        self.conversation.clear()
        if self.config.system_prompt:
            self.conversation.add_system(self.config.system_prompt)

    @property
    def history(self) -> list[dict[str, Any]]:
        return self.conversation.to_list()
