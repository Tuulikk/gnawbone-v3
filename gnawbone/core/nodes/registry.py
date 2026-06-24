from __future__ import annotations

import importlib
import os
import sys
import traceback
from typing import Any

from gnawbone.core.nodes.base import BaseNode
from gnawbone.core.types import NodeInput, NodeOutput


class NodeRegistry:
    def __init__(self, base_path: str | None = None):
        self.base_path = base_path or os.path.join(
            os.path.dirname(__file__), "builtin"
        )
        self._nodes: dict[str, type[BaseNode]] = {}
        self._discovered = False

    def register(self, node_class: type[BaseNode]) -> None:
        node_id = getattr(node_class, "node_id", None) or node_class.__name__
        self._nodes[node_id] = node_class

    def register_multiple(self, node_classes: list[type[BaseNode]]) -> None:
        for cls in node_classes:
            self.register(cls)

    def get(self, node_id: str) -> type[BaseNode] | None:
        if not self._discovered:
            self.discover_all()
        return self._nodes.get(node_id)

    def has(self, node_id: str) -> bool:
        if not self._discovered:
            self.discover_all()
        return node_id in self._nodes

    def list_nodes(self) -> list[str]:
        if not self._discovered:
            self.discover_all()
        return list(self._nodes.keys())

    def list_by_category(self) -> dict[str, list[str]]:
        if not self._discovered:
            self.discover_all()
        by_category: dict[str, list[str]] = {}
        for node_id, cls in self._nodes.items():
            cat = getattr(cls, "category", "general")
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(node_id)
        return by_category

    def discover_all(self) -> None:
        self._discovered = True
        self._discover_builtin()

    def _discover_builtin(self) -> None:
        if not os.path.exists(self.base_path):
            return

        sys.path.insert(0, os.path.dirname(self.base_path))

        for root, _dirs, files in os.walk(self.base_path):
            for file in files:
                if not file.endswith(".py") or file.startswith("__"):
                    continue

                rel_path = os.path.relpath(
                    os.path.join(root, file), os.path.dirname(self.base_path)
                )
                module_name = rel_path.replace(os.sep, ".")[:-3]

                try:
                    module = importlib.import_module(module_name)
                except Exception:
                    continue

                for attr_name in dir(module):
                    attr = getattr(module, attr_name)
                    if (
                        isinstance(attr, type)
                        and issubclass(attr, BaseNode)
                        and attr is not BaseNode
                    ):
                        self.register(attr)

    def execute_node(self, node_id: str, data: NodeInput) -> NodeOutput:
        cls = self.get(node_id)
        if cls is None:
            msg = f"Node not found: {node_id}"
            raise RuntimeError(msg)

        try:
            instance = cls()
            instance.validate_input(data)
            output = instance.execute(data)
            instance.validate_output(output)
            return output
        except Exception as e:
            traceback.print_exc()
            msg = f"Node {node_id} execution failed: {e}"
            raise RuntimeError(msg) from e

    def get_node_info(self, node_id: str) -> dict[str, Any] | None:
        cls = self.get(node_id)
        if cls is None:
            return None
        return {
            "node_id": cls.node_id,
            "node_type": cls.node_type,
            "category": cls.category,
            "description": cls.description,
            "version": cls.version,
        }
