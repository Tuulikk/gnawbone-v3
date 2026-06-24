from gnawbone.core.nodes.base import BaseNode
from gnawbone.core.types import NodeInput, NodeOutput


class LoopNode(BaseNode):
    node_id = "builtin.flow.loop"
    node_type = "loop"
    category = "flow"
    description = "Iterates over items and applies a sub-node to each."

    def execute(self, data: NodeInput) -> NodeOutput:
        items = data.get("items", [])
        step_template = data.get("step", {})

        if not isinstance(items, list):
            return {"error": "items must be a list", "results": []}

        results = []
        for index, item in enumerate(items):
            step_data = {
                k: (v.replace("$item", str(item)) if isinstance(v, str) else v)
                for k, v in step_template.items()
            }
            step_data["_index"] = index
            step_data["_item"] = item
            results.append(step_data)

        return {"results": results, "count": len(results)}
