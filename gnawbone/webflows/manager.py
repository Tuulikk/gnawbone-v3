from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from gnawbone.webflows.layout import LayoutEngine
from gnawbone.webflows.schema import (
    AreaConfig,
    BackendConfig,
    ComponentConfig,
    LayoutConfig,
    WebflowConfig,
)


class WebflowManager:
    def __init__(self, webflow_dir: str | None = None):
        self.webflow_dir = Path(webflow_dir) if webflow_dir else None
        self.layout_engine = LayoutEngine()
        self._cache: dict[str, WebflowConfig] = {}

    def load(self, path: str | Path) -> WebflowConfig:
        path = Path(path)
        if str(path) in self._cache:
            return self._cache[str(path)]

        with open(path) as f:
            raw = json.load(f)

        meta = raw.get("meta", raw.get("webflow_metadata", {}))
        layout_raw = raw.get("layout", raw.get("ui_definition", {})).get(
            "layout_config", {}
        )
        backend_raw = raw.get("backend", raw.get("backend_integration", {}))

        areas_raw = layout_raw.get("areas", {})
        areas: dict[str, AreaConfig] = {}
        for name, area in areas_raw.items():
            comps_raw = area.get("components", [])
            comps = [
                ComponentConfig(
                    type=c.get("type", "unknown"),
                    id=c.get("id", ""),
                    config=c.get("config", {}),
                )
                for c in comps_raw
            ]
            areas[name] = AreaConfig(
                components=comps,
                css_classes=area.get("css_classes", []),
            )

        config = WebflowConfig(
            meta=meta,
            layout=LayoutConfig(
                template=layout_raw.get(
                    "template", layout_raw.get("base_template", "default")
                ),
                areas=areas,
                css_variables=layout_raw.get("css_variables", {}),
            ),
            backend=BackendConfig(
                foundation_nodes=backend_raw.get("foundation_nodes", []),
                api=backend_raw.get("api", backend_raw.get("api_endpoints", {})),
            ),
        )

        self._cache[str(path)] = config
        return config

    def render(
        self,
        config: WebflowConfig,
        context: dict[str, Any] | None = None,
    ) -> str:
        return self.layout_engine.render_full_page(
            config.layout,
            title=config.meta.get("title", "Gnawbone Webflow"),
            context=context,
        )

    def list_webflows(self) -> list[dict[str, Any]]:
        if not self.webflow_dir or not self.webflow_dir.exists():
            return []

        results: list[dict[str, Any]] = []
        for f in sorted(self.webflow_dir.rglob("*.json")):
            try:
                config = self.load(f)
                results.append(
                    {
                        "path": str(f),
                        "title": config.meta.get("title", f.stem),
                        "type": config.meta.get("type", "unknown"),
                    }
                )
            except Exception:
                continue
        return results



