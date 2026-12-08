from networkx import MultiDiGraph

from domain.types import NodeType, RelationshipType


def get_network(graph: MultiDiGraph[str], node: str) -> str | None:
    return next(
        (
            target
            for _, target, edge_data in graph.out_edges(node, data=True)
            if edge_data.get("kind") == RelationshipType.BELONGS_TO
            and graph.nodes[target].get("kind") == NodeType.NETWORK
        ),
        None,
    )


def resolves_to_ip(graph: MultiDiGraph[str], node: str) -> bool:
    return any(
        edge_data.get("kind") == RelationshipType.RESOLVES_TO
        and graph.nodes[target].get("kind") == NodeType.IP_ADDRESS
        for _, target, edge_data in graph.out_edges(node, data=True)
    )
