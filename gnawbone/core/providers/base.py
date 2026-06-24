from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, AsyncGenerator

from gnawbone.core.providers.message import (
    ChatMessage,
    ChatResponse,
    ModelInfo,
    StreamChunk,
)


@dataclass
class ProviderCapabilities:
    streaming: bool = False
    tools: bool = False
    vision: bool = False
    embeddings: bool = False
    function_calling: bool = False


class BaseProvider(ABC):
    name: str = ""
    capabilities: ProviderCapabilities = field(
        default_factory=ProviderCapabilities
    )

    @abstractmethod
    async def chat(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> ChatResponse:
        ...

    @abstractmethod
    async def chat_stream(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AsyncGenerator[StreamChunk, None]:
        ...
        yield StreamChunk(done=True)

    async def list_models(self) -> list[ModelInfo]:
        return []

    async def validate(self) -> bool:
        try:
            response = await self.chat(
                [ChatMessage.user("hi")],
                max_tokens=1,
            )
            return bool(response.content)
        except Exception:
            return False

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if not cls.name:
            cls.name = cls.__name__.lower().replace("provider", "")
