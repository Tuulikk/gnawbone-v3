from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from gnawbone.core.providers.message import ModelCategory, ModelInfo


@dataclass
class ModelFilter:
    categories: list[ModelCategory] | None = None
    providers: list[str] | None = None
    min_context: int = 0
    query: str = ""
    capabilities: list[str] | None = None


@dataclass
class ModelSelection:
    provider: str = ""
    model: str = ""
    full_id: str = ""

    @property
    def is_set(self) -> bool:
        return bool(self.provider and self.model)


class ModelSelector:
    def __init__(self) -> None:
        self._history: list[ModelSelection] = []
        self._current: ModelSelection | None = None

    def select(
        self, provider: str, model: str
    ) -> ModelSelection:
        sel = ModelSelection(
            provider=provider,
            model=model,
            full_id=f"{provider}/{model}",
        )
        self._current = sel
        self._history.append(sel)
        return sel

    def auto_select(
        self,
        models: list[ModelInfo],
        preferred_provider: str = "ollama",
    ) -> ModelSelection:
        preferred = [
            m for m in models if m.provider == preferred_provider
        ]
        if preferred:
            m = preferred[0]
            return self.select(m.provider, m.id)

        if models:
            m = models[0]
            return self.select(m.provider, m.id)

        return ModelSelection()

    def filter_models(
        self, models: list[ModelInfo], filter: ModelFilter
    ) -> list[ModelInfo]:
        result = models

        if filter.categories:
            result = [
                m
                for m in result
                if any(c.value in m.category for c in filter.categories)
            ]

        if filter.providers:
            result = [
                m for m in result if m.provider in filter.providers
            ]

        if filter.min_context > 0:
            result = [
                m
                for m in result
                if m.context_length >= filter.min_context
            ]

        if filter.query:
            q = filter.query.lower()
            result = [
                m
                for m in result
                if q in m.name.lower() or q in m.id.lower()
            ]

        if filter.capabilities:
            result = [
                m
                for m in result
                if all(c in m.capabilities for c in filter.capabilities)
            ]

        return result

    def get_history(self) -> list[ModelSelection]:
        return self._history.copy()

    @property
    def current(self) -> ModelSelection | None:
        return self._current
