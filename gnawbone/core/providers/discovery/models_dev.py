from __future__ import annotations

from typing import Any

import httpx

from gnawbone.core.providers.message import ModelInfo

MODELS_DEV_API = "https://models.dev/api"


class ModelsDevDiscovery:
    def __init__(self, base_url: str = MODELS_DEV_API):
        self.base_url = base_url.rstrip("/")

    async def fetch_providers(self) -> list[dict[str, Any]]:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(
                f"{self.base_url}/providers"
            )
            if not response.is_success:
                return []
            data = response.json()
            return data if isinstance(data, list) else data.get("providers", [])

    async def fetch_models(
        self, provider: str | None = None
    ) -> list[dict[str, Any]]:
        url = f"{self.base_url}/models"
        if provider:
            url = f"{self.base_url}/providers/{provider}/models"

        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(url)
            if not response.is_success:
                return []
            data = response.json()
            return data if isinstance(data, list) else data.get("models", [])

    async def discover_all(
        self,
    ) -> dict[str, list[ModelInfo]]:
        providers = await self.fetch_providers()
        result: dict[str, list[ModelInfo]] = {}

        for p in providers:
            pname = p.get("name", p.get("id", "unknown"))
            models_data = await self.fetch_models(pname)

            models: list[ModelInfo] = []
            for m in models_data:
                mid = m.get("id", m.get("name", "unknown"))
                models.append(
                    ModelInfo(
                        id=mid,
                        provider=pname,
                        name=m.get("name", mid),
                        description=m.get("description", ""),
                        context_length=m.get("context_length", 0),
                        capabilities=set(
                            m.get("capabilities", ["chat"])
                        ),
                        category=m.get("category", "general"),
                    )
                )
            result[pname] = models

        return result
