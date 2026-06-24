from __future__ import annotations

import json
from typing import Any, AsyncGenerator

import httpx

from gnawbone.core.providers.base import BaseProvider, ProviderCapabilities
from gnawbone.core.providers.message import (
    ChatMessage,
    ChatResponse,
    ModelInfo,
    Role,
    StreamChunk,
)


class OllamaProvider(BaseProvider):
    name = "ollama"
    capabilities = ProviderCapabilities(
        streaming=True, tools=True, function_calling=True
    )

    def __init__(
        self, base_url: str = "http://localhost:11434", timeout: int = 120
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def chat(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> ChatResponse:
        model = model or "llama3.2"

        body: dict[str, Any] = {
            "model": model,
            "messages": [m.to_dict() for m in messages],
            "stream": False,
        }
        if temperature is not None:
            body["temperature"] = temperature
        if max_tokens is not None:
            body["num_predict"] = max_tokens

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/chat",
                json=body,
            )
            response.raise_for_status()
            data = response.json()

        return ChatResponse(
            content=data.get("message", {}).get("content", ""),
            input_tokens=data.get("prompt_eval_count"),
            output_tokens=data.get("eval_count"),
            finish_reason="stop" if not data.get("done") else None,
        )

    async def chat_stream(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AsyncGenerator[StreamChunk, None]:
        model = model or "llama3.2"

        body: dict[str, Any] = {
            "model": model,
            "messages": [m.to_dict() for m in messages],
            "stream": True,
        }
        if temperature is not None:
            body["temperature"] = temperature
        if max_tokens is not None:
            body["num_predict"] = max_tokens

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/api/chat",
                json=body,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    content = data.get("message", {}).get("content", "")
                    done = data.get("done", False)
                    yield StreamChunk(
                        content=content,
                        done=done,
                        finish_reason="stop" if done else None,
                    )
                    if done:
                        break

    async def list_models(self) -> list[ModelInfo]:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                f"{self.base_url}/api/tags"
            )
            response.raise_for_status()
            data = response.json()

        models: list[ModelInfo] = []
        for m in data.get("models", []):
            name = m.get("name", "unknown")
            models.append(
                ModelInfo(
                    id=name,
                    provider="ollama",
                    name=name,
                    context_length=m.get("details", {}).get(
                        "context_length", 4096
                    ),
                    capabilities={"chat"},
                )
            )
        return models

    async def pull_model(self, model: str) -> bool:
        async with httpx.AsyncClient(timeout=600) as client:
            response = await client.post(
                f"{self.base_url}/api/pull",
                json={"name": model, "stream": False},
            )
            return response.is_success
