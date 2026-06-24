from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from gnawbone.core.providers.message import ChatMessage


@dataclass
class Conversation:
    messages: list[ChatMessage] = field(default_factory=list)
    max_messages: int = 50

    def add_user(self, content: str) -> None:
        self.messages.append(ChatMessage.user(content))
        self._trim()

    def add_assistant(self, content: str) -> None:
        self.messages.append(ChatMessage.assistant(content))
        self._trim()

    def add_system(self, content: str) -> None:
        self.messages.insert(0, ChatMessage.system(content))
        self._trim()

    def _trim(self) -> None:
        while len(self.messages) > self.max_messages:
            self.messages.pop(0)

    def to_list(self) -> list[dict[str, Any]]:
        return [m.to_dict() for m in self.messages]

    def clear(self) -> None:
        self.messages.clear()

    def __len__(self) -> int:
        return len(self.messages)
