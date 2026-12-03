from __future__ import annotations

from collections.abc import Hashable, Mapping

from networkx import MultiDiGraph


def merge_graphs(
    base_graph: MultiDiGraph[str], merged_graph: MultiDiGraph[str]
) -> MultiDiGraph[str]:
    for node, attributes in merged_graph.nodes(data=True):
        base_graph.add_node(node, **attributes)
    for source, target, key, attributes in merged_graph.edges(keys=True, data=True):
        edges: Mapping[Hashable, Mapping[str, object]] = base_graph.get_edge_data(
            source, target, default={}
        )

        if not any(
            existing.get("kind") == attributes.get("kind")
            for existing in edges.values()
        ):
            base_graph.add_edge(source, target, **attributes)
    return base_graph
