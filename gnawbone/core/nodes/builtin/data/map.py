from gnawbone.core.nodes.base import BaseNode
from gnawbone.core.types import NodeInput, NodeOutput


class MapFieldsNode(BaseNode):
    node_id = "builtin.data.map"
    node_type = "map_fields"
    category = "data"
    description = "Maps fields from source to target keys."

    def execute(self, data: NodeInput) -> NodeOutput:
        source = data.get("source", {})
        mapping = data.get("mapping", {})

        if not isinstance(source, dict):
            return {"error": "source must be a dict"}

        result = {}
        for target_key, source_key in mapping.items():
            result[target_key] = source.get(source_key)

        return {"mapped": result}
