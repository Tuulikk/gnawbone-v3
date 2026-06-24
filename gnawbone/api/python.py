from __future__ import annotations

from pathlib import Path
from typing import Any

from gnawbone.core.agents.agent import Agent, AgentConfig
from gnawbone.core.agents.tools.base import ToolRegistry
from gnawbone.core.flowchain.executor import FlowchainExecutor
from gnawbone.core.nodes.registry import NodeRegistry
from gnawbone.core.providers.base import BaseProvider
from gnawbone.core.providers.ollama import OllamaProvider
from gnawbone.core.providers.openai import (
    create_custom_openai_provider,
    create_lmstudio_provider,
    create_openai_provider,
)
from gnawbone.core.providers.registry import ProviderRegistry
from gnawbone.core.types import FlowchainConfig, FlowchainStep


class Gnawbone:
    def __init__(self, node_registry: NodeRegistry | None = None):
        self.node_registry = node_registry or NodeRegistry()
        self.executor = FlowchainExecutor(node_registry=self.node_registry)
        self.providers = ProviderRegistry.get_instance()
        self._register_default_providers()

    def _register_default_providers(self) -> None:
        try:
            self.providers.register("ollama", OllamaProvider())
        except Exception:
            self.providers.register_factory("ollama", OllamaProvider)

        try:
            self.providers.register("lmstudio", create_lmstudio_provider())
        except Exception:
            pass

    def run_flowchain(self, path: str | Path, data: dict[str, Any] | None = None) -> dict[str, Any]:
        path = Path(path)
        import json
        with open(path) as f:
            raw = json.load(f)

        config = FlowchainConfig(
            name=raw.get("name", ""),
            description=raw.get("description"),
            flowchain=[FlowchainStep(**s) for s in raw.get("flowchain", [])],
            foundation=[
                FlowchainStep(**s) for s in raw.get("foundation", [])
            ] or None,
        )

        result = self.executor.execute(config, state_data=data)
        if result.success:
            return result.data
        raise RuntimeError(result.error or "Flowchain execution failed")

    def chat(
        self,
        provider: str,
        message: str,
        model: str | None = None,
    ) -> str:
        p = self.providers.get(provider)
        if p is None:
            raise ValueError(f"Provider '{provider}' not found. Available: {list(self.providers.list_all().keys())}")

        import asyncio
        from gnawbone.core.providers.message import ChatMessage

        async def _chat():
            response = await p.chat(
                [ChatMessage.user(message)],
                model=model,
            )
            return response.content

        return asyncio.run(_chat())

    def create_agent(
        self,
        name: str = "agent",
        provider: str = "ollama",
        model: str | None = None,
        system_prompt: str | None = None,
        tools_enabled: bool = True,
        workspace: str | None = None,
    ) -> Agent:
        config = AgentConfig(
            name=name,
            provider_name=provider,
            model=model,
            system_prompt=system_prompt or "You are a helpful assistant.",
            tools_enabled=tools_enabled,
            workspace=workspace,
        )
        agent = Agent(config=config)
        agent.register_nodes(self.node_registry)
        return agent

    def register_provider(self, name: str, provider: BaseProvider) -> None:
        self.providers.register(name, provider)

    def list_providers(self) -> dict[str, str]:
        return self.providers.list_all()

    def list_nodes(self) -> list[str]:
        return self.node_registry.list_nodes()

    @property
    def executor(self) -> FlowchainExecutor:
        return self._executor

    @executor.setter
    def executor(self, value: FlowchainExecutor) -> None:
        self._executor = value
