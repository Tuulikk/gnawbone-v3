from gnawbone.core.nodes.base import BaseNode
from gnawbone.core.types import NodeInput, NodeOutput


class IfElseNode(BaseNode):
    node_id = "builtin.logic.if_else"
    node_type = "if_else"
    category = "logic"
    description = "Conditional branching. Returns the evaluated branch data."

    def execute(self, data: NodeInput) -> NodeOutput:
        condition = data.get("condition", False)
        if_true = data.get("if_true", {})
        if_false = data.get("if_false", {})

        branch = if_true if condition else if_false
        return {
            "condition": condition,
            "branch": "if_true" if condition else "if_false",
            "result": branch,
        }
