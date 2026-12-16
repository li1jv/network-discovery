from dataclasses import dataclass
from typing import Any

from domain.types import NodeType


@dataclass(frozen=True)
class NodeStyle:
    color: str
    size_ratio: float


NODE_COLORS_BY_KIND: dict[str, str] = {
    NodeType.HOST: "#FB4934",
    NodeType.DOMAIN: "#B16286",
    NodeType.NETWORK: "#458588",
    NodeType.SERVICE: "#98971A",
    NodeType.IP_ADDRESS: "#83A598",
    NodeType.NETWORK_INTERFACE: "#689D6A",
}

NODE_COLORS_BY_STATUS: dict[str, str] = {
    "expected": "#E9B949",  # Amber
    "confirmed": "#2DA44E",  # Green
    "unexpected": "#E5534B",  # Red
    "not_watched": "#8B949E",  # Neutral gray
}

NODE_SIZE_BY_KIND: dict[str, float] = {
    NodeType.HOST: 1.25,
    NodeType.DOMAIN: 1.00,
    NodeType.NETWORK: 1.00,
    NodeType.SERVICE: 1.00,
    NodeType.IP_ADDRESS: 0.75,
    NodeType.NETWORK_INTERFACE: 0.55,
}


def get_node_color(node: dict[str, Any], colorMode: str = "kind") -> str:
    if colorMode == "kind":
        return NODE_COLORS_BY_KIND[node["kind"]]
    else:
        return NODE_COLORS_BY_STATUS[node["observation_status"]]


def get_node_size(node: dict[str, Any]) -> float:
    return NODE_SIZE_BY_KIND[node["kind"]]
