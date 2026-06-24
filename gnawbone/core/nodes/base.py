from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from gnawbone.core.types import NodeInput, NodeOutput, NodeResult


class BaseNode(ABC):
    node_id: str = ""
    node_type: str = ""
    category: str = ""
    description: str = ""
    version: str = "1.0.0"

    @abstractmethod
    def execute(self, data: NodeInput) -> NodeOutput:
        ...

    def validate_input(self, data: NodeInput) -> None:
        pass

    def validate_output(self, output: NodeOutput) -> None:
        pass

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if not cls.node_id:
            cls.node_id = cls.__name__.lower()
        if not cls.node_type:
            cls.node_type = cls.node_id
        if not cls.category:
            cls.category = "general"
