from __future__ import annotations

from collections.abc import Hashable, Mapping

from networkx import MultiDiGraph

from domain.node_relationships import get_ips_from_host
from domain.types import NodeType


def find_equivalent_host(
    base_graph: MultiDiGraph[str],
    incoming_graph: MultiDiGraph[str],
    host: str,
) -> str | None:
    incoming_ips = set(get_ips_from_host(incoming_graph, host))

    if not incoming_ips:
        return None

    kind: NodeType | None

    for node, kind in base_graph.nodes(data="kind"):
        if kind != NodeType.HOST:
            continue

        existing_ips = set(get_ips_from_host(base_graph, node))

        if incoming_ips == existing_ips:
            return node

    return None


def merge_graphs(
    base_graph: MultiDiGraph[str], merged_graph: MultiDiGraph[str]
) -> MultiDiGraph[str]:

    node_mapping: dict[str, str] = {}

    for node, attributes in merged_graph.nodes(data=True):
        equivalent_node = None

        if attributes.get("kind") == NodeType.HOST:
            equivalent_node = find_equivalent_host(base_graph, merged_graph, node)

        node_mapping[node] = equivalent_node if equivalent_node is not None else node

    for node, attributes in merged_graph.nodes(data=True):
        target_node = node_mapping[node]

        target_status = "unexpected"
        if target_node in base_graph:
            target_status = "confirmed"

        base_graph.add_node(target_node, **attributes)
        base_graph.nodes[target_node]["observation_status"] = target_status
    for source, target, key, attributes in merged_graph.edges(keys=True, data=True):
        source = node_mapping[source]
        target = node_mapping[target]

        edges: Mapping[Hashable, Mapping[str, object]] = base_graph.get_edge_data(
            source, target, default={}
        )

        if not any(
            existing.get("kind") == attributes.get("kind")
            for existing in edges.values()
        ):
            base_graph.add_edge(source, target, **attributes)
    return base_graph
