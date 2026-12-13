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


def get_related_interface(graph: MultiDiGraph[str], node: str) -> str | None:
    return next(
        (
            source
            for source, _, edge_data in graph.in_edges(node, data=True)
            if edge_data.get("kind") == RelationshipType.HAS_ADDRESS
            and graph.nodes[source].get("kind") == NodeType.NETWORK_INTERFACE
        ),
        None,
    )


def get_related_host(graph: MultiDiGraph[str], node: str) -> str | None:
    return next(
        (
            source
            for source, _, edge_data in graph.in_edges(node, data=True)
            if edge_data.get("kind") == RelationshipType.HAS_INTERFACE
            and graph.nodes[source].get("kind") == NodeType.HOST
        ),
        None,
    )


def get_related_host_from_ip(graph: MultiDiGraph[str], node: str) -> str | None:
    related_interface = get_related_interface(graph, node)
    if related_interface is None:
        return None
    return get_related_host(graph, related_interface)


def get_interfaces_from_host(graph: MultiDiGraph[str], node: str) -> list[str]:
    return [
        target
        for _, target, edge_data in graph.out_edges(node, data=True)
        if edge_data.get("kind") == RelationshipType.HAS_INTERFACE
        and graph.nodes[target].get("kind") == NodeType.NETWORK_INTERFACE
    ]


def get_ips_from_interface(graph: MultiDiGraph[str], node: str) -> list[str]:
    return [
        target
        for _, target, edge_data in graph.out_edges(node, data=True)
        if edge_data.get("kind") == RelationshipType.HAS_ADDRESS
        and graph.nodes[target].get("kind") == NodeType.IP_ADDRESS
    ]


def get_ips_from_host(graph: MultiDiGraph[str], node: str) -> list[str]:
    ips: list[str] = []
    for interface in get_interfaces_from_host(graph, node):
        ips.extend(get_ips_from_interface(graph, interface))
    return ips
