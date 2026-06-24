from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ComponentConfig:
    type: str
    id: str = ""
    config: dict[str, Any] = field(default_factory=dict)


@dataclass
class AreaConfig:
    components: list[ComponentConfig] = field(default_factory=list)
    css_classes: list[str] = field(default_factory=list)


@dataclass
class LayoutConfig:
    template: str = "default"
    areas: dict[str, AreaConfig] = field(default_factory=dict)
    css_variables: dict[str, str] = field(default_factory=dict)


@dataclass
class BackendConfig:
    foundation_nodes: list[dict[str, Any]] = field(default_factory=list)
    api: dict[str, Any] = field(default_factory=dict)


@dataclass
class WebflowConfig:
    meta: dict[str, Any] = field(default_factory=dict)
    layout: LayoutConfig = field(default_factory=LayoutConfig)
    backend: BackendConfig = field(default_factory=BackendConfig)
