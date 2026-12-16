import tempfile

import networkx as nx

from domain.types import NodeType, RelationshipType
from infrastructure.save_graph.save_graph import save, upload


def test_save() -> None:
    graph = nx.MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph.add_node("eth0", kind=NodeType.NETWORK_INTERFACE)
    graph.add_edge("eth0", "192.0.0.10", kind=RelationshipType.HAS_ADDRESS)

    graph.add_node("192.0.0.11", kind=NodeType.IP_ADDRESS)
    graph.add_node("eth1", kind=NodeType.NETWORK_INTERFACE)
    graph.add_edge("eth1", "192.0.0.11", kind=RelationshipType.HAS_ADDRESS)

    graph.add_node("host", kind=NodeType.HOST)

    graph.add_edge("host", "eth0", kind=RelationshipType.HAS_INTERFACE)
    graph.add_edge("host", "eth1", kind=RelationshipType.HAS_INTERFACE)

    with tempfile.NamedTemporaryFile(suffix=".json") as file:
        filename = file.name
        save(graph, filename)
        loaded_graph = upload(filename)

        for node, attributes in loaded_graph.nodes(data=True):
            assert attributes["observation_status"] == "expected"
            attributes.pop("observation_status", None)
        assert nx.utils.graphs_equal(graph, loaded_graph)
