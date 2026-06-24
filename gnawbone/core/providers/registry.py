from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from gnawbone.core.providers.base import BaseProvider


class ProviderRegistry:
    _instance: ProviderRegistry | None = None

    def __init__(self) -> None:
        self._providers: dict[str, BaseProvider] = {}
        self._factories: dict[str, type[BaseProvider]] = {}
        self._active: str | None = None

    @classmethod
    def get_instance(cls) -> ProviderRegistry:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def register(self, name: str, provider: BaseProvider) -> None:
        self._providers[name] = provider
        if self._active is None:
            self._active = name

    def register_factory(
        self, name: str, factory: type[BaseProvider]
    ) -> None:
        self._factories[name] = factory

    def get(self, name: str) -> BaseProvider | None:
        provider = self._providers.get(name)
        if provider is not None:
            return provider

        factory = self._factories.get(name)
        if factory is not None:
            instance = factory()
            self._providers[name] = instance
            return instance

        return None

    def set_active(self, name: str) -> None:
        if name in self._providers or name in self._factories:
            self._active = name

    def get_active(self) -> BaseProvider | None:
        if self._active is None:
            return None
        return self.get(self._active)

    def list_all(self) -> dict[str, str]:
        result: dict[str, str] = {}
        for name in self._providers:
            result[name] = "connected"
        for name in self._factories:
            if name not in result:
                result[name] = "available"
        return result

    def remove(self, name: str) -> None:
        self._providers.pop(name, None)
        self._factories.pop(name, None)
        if self._active == name:
            self._active = next(iter(self._providers), None)
