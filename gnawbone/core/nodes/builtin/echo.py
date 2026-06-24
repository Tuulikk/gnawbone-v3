from gnawbone.core.nodes.base import BaseNode
from gnawbone.core.types import NodeInput, NodeOutput


class EchoNode(BaseNode):
    node_id = "builtin.echo"
    node_type = "echo"
    category = "test"
    description = "Returns input unchanged. Useful for debugging and testing flowchains."

    def execute(self, data: NodeInput) -> NodeOutput:
        return data
