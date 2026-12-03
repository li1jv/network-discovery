from dataclasses import dataclass

from domain.types import NodeType


@dataclass(frozen=True)
class NodeStyle:
    color: str
    size_ratio: float


NODE_STYLES: dict[NodeType, NodeStyle] = {
    NodeType.HOST: NodeStyle("#FB4934", 1.25),
    NodeType.DOMAIN: NodeStyle("#B16286", 1.00),
    NodeType.NETWORK: NodeStyle("#458588", 1.00),
    NodeType.SERVICE: NodeStyle("#98971A", 1.00),
    NodeType.IP_ADDRESS: NodeStyle("#83A598", 0.75),
    NodeType.NETWORK_INTERFACE: NodeStyle("#689D6A", 0.55),
}


def get_node_style(node_type: NodeType) -> NodeStyle:
    return NODE_STYLES[node_type]
