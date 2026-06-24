from __future__ import annotations

import json
from typing import Any, AsyncGenerator

import httpx

from gnawbone.core.providers.base import BaseProvider, ProviderCapabilities
from gnawbone.core.providers.message import (
    ChatMessage,
    ChatResponse,
    ModelInfo,
    StreamChunk,
)

OPENAI_DEFAULT_MODEL = "gpt-4o-mini"
LMSTUDIO_DEFAULT_MODEL = "local-model"
ZAI_DEFAULT_MODEL = "GLM-4.6"


class OpenAIProvider(BaseProvider):
    name = "openai"
    capabilities = ProviderCapabilities(
        streaming=True, tools=True, vision=True, embeddings=True, function_calling=True
    )

    def __init__(
        self,
        name: str = "openai",
        base_url: str = "https://api.openai.com/v1",
        api_key: str = "",
        default_model: str = "gpt-4o-mini",
        timeout: int = 120,
    ):
        self._name = name
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.default_model = default_model
        self.timeout = timeout

    @property
    def name(self) -> str:
        return self._name

    def _headers(self) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    async def chat(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> ChatResponse:
        model = model or self.default_model

        body: dict[str, Any] = {
            "model": model,
            "messages": [m.to_dict() for m in messages],
        }
        if temperature is not None:
            body["temperature"] = temperature
        if max_tokens is not None:
            body["max_tokens"] = max_tokens

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json=body,
            )
            response.raise_for_status()
            data = response.json()

        choice = data["choices"][0]
        msg = choice.get("message", {})
        usage = data.get("usage", {})

        return ChatResponse(
            content=msg.get("content", "") or "",
            finish_reason=choice.get("finish_reason"),
            input_tokens=usage.get("prompt_tokens"),
            output_tokens=usage.get("completion_tokens"),
            tool_calls=msg.get("tool_calls"),
        )

    async def chat_stream(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AsyncGenerator[StreamChunk, None]:
        model = model or self.default_model

        body: dict[str, Any] = {
            "model": model,
            "messages": [m.to_dict() for m in messages],
            "stream": True,
        }
        if temperature is not None:
            body["temperature"] = temperature
        if max_tokens is not None:
            body["max_tokens"] = max_tokens

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json=body,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    if line.startswith("data: "):
                        data_str = line[6:]
                        if data_str.strip() == "[DONE]":
                            yield StreamChunk(done=True)
                            return
                        try:
                            data = json.loads(data_str)
                        except json.JSONDecodeError:
                            continue

                        choice = data.get("choices", [{}])[0]
                        delta = choice.get("delta", {})
                        content = delta.get("content", "")
                        finish = choice.get("finish_reason")

                        if content:
                            yield StreamChunk(content=content)
                        if finish:
                            yield StreamChunk(
                                done=True, finish_reason=finish
                            )
                            return

    async def list_models(self) -> list[ModelInfo]:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                f"{self.base_url}/models",
                headers=self._headers(),
            )
            if not response.is_success:
                return []
            data = response.json()

        models: list[ModelInfo] = []
        for m in data.get("data", []):
            mid = m.get("id", "unknown")
            models.append(
                ModelInfo(
                    id=mid,
                    provider=self.name,
                    name=mid,
                    capabilities={"chat"},
                )
            )
        return models


# Factory functions


def create_openai_provider(
    api_key: str,
    model: str = "gpt-4o-mini",
) -> OpenAIProvider:
    return OpenAIProvider(
        name="openai",
        base_url="https://api.openai.com/v1",
        api_key=api_key,
        default_model=model,
    )


def create_lmstudio_provider(
    base_url: str = "http://localhost:1234",
    model: str = "local-model",
) -> OpenAIProvider:
    return OpenAIProvider(
        name="lmstudio",
        base_url=f"{base_url}/v1",
        api_key="not-needed",
        default_model=model,
    )


def create_azure_openai_provider(
    resource: str,
    deployment: str,
    api_key: str,
) -> OpenAIProvider:
    return OpenAIProvider(
        name="azure",
        base_url=f"https://{resource}.openai.azure.com/openai/deployments/{deployment}",
        api_key=api_key,
        default_model=deployment,
    )


def create_custom_openai_provider(
    name: str,
    base_url: str,
    api_key: str = "",
    default_model: str = "default",
) -> OpenAIProvider:
    return OpenAIProvider(
        name=name,
        base_url=base_url,
        api_key=api_key,
        default_model=default_model,
    )
