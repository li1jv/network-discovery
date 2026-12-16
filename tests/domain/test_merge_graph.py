import networkx as nx

from domain.merge_graph import merge_graphs
from domain.types import NodeType, RelationshipType


def test_merge_node_on_empty_graph():
    empty_graph = nx.MultiDiGraph()

    graph_with_one_node = nx.MultiDiGraph()
    graph_with_one_node.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)

    merged_graph = merge_graphs(empty_graph, graph_with_one_node)

    assert merged_graph.number_of_nodes() == 1
    assert merged_graph.nodes["192.0.0.10"]["kind"] == NodeType.IP_ADDRESS


def test_merge_two_nodes_with_edge_on_empty_graph():
    empty_graph = nx.MultiDiGraph()

    graph_with_two_nodes = nx.MultiDiGraph()
    graph_with_two_nodes.add_node("example.fr", kind=NodeType.DOMAIN)
    graph_with_two_nodes.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph_with_two_nodes.add_edge(
        "example.fr", "192.0.0.10", kind=RelationshipType.RESOLVES_TO
    )

    merged_graph = merge_graphs(empty_graph, graph_with_two_nodes)

    assert merged_graph.number_of_nodes() == 2
    assert merged_graph.nodes["192.0.0.10"]["kind"] == NodeType.IP_ADDRESS
    assert merged_graph.nodes["example.fr"]["kind"] == NodeType.DOMAIN
    assert (
        merged_graph.edges["example.fr", "192.0.0.10", 0]["kind"]
        == RelationshipType.RESOLVES_TO
    )


def test_merge_similar_nodes():
    graph = nx.MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)

    similar_graph = nx.MultiDiGraph()
    similar_graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    merged_graph = merge_graphs(graph, similar_graph)

    assert merged_graph.number_of_nodes() == 1
    assert merged_graph.nodes["192.0.0.10"]["kind"] == NodeType.IP_ADDRESS


def test_merge_two_similar_nodes_with_same_edge():
    graph_with_two_nodes = nx.MultiDiGraph()
    graph_with_two_nodes.add_node("example.fr", kind=NodeType.DOMAIN)
    graph_with_two_nodes.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph_with_two_nodes.add_edge(
        "example.fr", "192.0.0.10", kind=RelationshipType.RESOLVES_TO
    )

    graph_with_two_nodes_clone = nx.MultiDiGraph()
    graph_with_two_nodes_clone.add_node("example.fr", kind=NodeType.DOMAIN)
    graph_with_two_nodes_clone.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph_with_two_nodes_clone.add_edge(
        "example.fr", "192.0.0.10", kind=RelationshipType.RESOLVES_TO
    )
    merged_graph = merge_graphs(graph_with_two_nodes, graph_with_two_nodes_clone)

    assert merged_graph.number_of_nodes() == 2
    assert merged_graph.number_of_edges() == 1
    assert merged_graph.nodes["192.0.0.10"]["kind"] == NodeType.IP_ADDRESS
    assert merged_graph.nodes["example.fr"]["kind"] == NodeType.DOMAIN
    assert (
        merged_graph.edges["example.fr", "192.0.0.10", 0]["kind"]
        == RelationshipType.RESOLVES_TO
    )


def test_merge_two_similar_nodes_with_different_edge():
    graph_with_two_nodes = nx.MultiDiGraph()
    graph_with_two_nodes.add_node("example.fr", kind=NodeType.DOMAIN)
    graph_with_two_nodes.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph_with_two_nodes.add_edge(
        "example.fr", "192.0.0.10", kind=RelationshipType.RESOLVES_TO
    )

    graph_with_two_nodes_clone = nx.MultiDiGraph()
    graph_with_two_nodes_clone.add_node("example.fr", kind=NodeType.DOMAIN)
    graph_with_two_nodes_clone.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph_with_two_nodes_clone.add_edge(
        "example.fr", "192.0.0.10", kind=RelationshipType.BELONGS_TO
    )
    merged_graph = merge_graphs(graph_with_two_nodes, graph_with_two_nodes_clone)

    assert merged_graph.number_of_nodes() == 2
    assert merged_graph.number_of_edges() == 2
    assert merged_graph.nodes["192.0.0.10"]["kind"] == NodeType.IP_ADDRESS
    assert merged_graph.nodes["example.fr"]["kind"] == NodeType.DOMAIN
    assert (
        merged_graph.edges["example.fr", "192.0.0.10", 0]["kind"]
        == RelationshipType.RESOLVES_TO
    )


def test_observation_status():
    graph = nx.MultiDiGraph()
    graph.add_node("10.0.0.1", observation_status="expected")
    graph.add_node("10.0.0.2", observation_status="expected")

    graph_to_merge = nx.MultiDiGraph()
    graph_to_merge.add_node("10.0.0.2")
    graph_to_merge.add_node("10.0.0.3")

    resulting_graph = merge_graphs(graph, graph_to_merge)

    assert resulting_graph.nodes["10.0.0.1"]["observation_status"] == "expected"
    assert resulting_graph.nodes["10.0.0.2"]["observation_status"] == "confirmed"
    assert resulting_graph.nodes["10.0.0.3"]["observation_status"] == "unexpected"


def test_merge_different_nodes():
    graph = nx.MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)

    similar_graph = nx.MultiDiGraph()
    similar_graph.add_node("192.0.0.11", kind=NodeType.IP_ADDRESS)
    merged_graph = merge_graphs(graph, similar_graph)

    assert merged_graph.number_of_nodes() == 2
    assert merged_graph.nodes["192.0.0.10"]["kind"] == NodeType.IP_ADDRESS
    assert merged_graph.nodes["192.0.0.11"]["kind"] == NodeType.IP_ADDRESS


def test_merge_same_host_with_different_names():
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

    graph2 = nx.MultiDiGraph()
    graph2.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph2.add_node("eth0", kind=NodeType.NETWORK_INTERFACE)
    graph2.add_edge("eth0", "192.0.0.10", kind=RelationshipType.HAS_ADDRESS)

    graph2.add_node("192.0.0.11", kind=NodeType.IP_ADDRESS)
    graph2.add_node("eth1", kind=NodeType.NETWORK_INTERFACE)
    graph2.add_edge("eth1", "192.0.0.11", kind=RelationshipType.HAS_ADDRESS)

    graph2.add_node("host2", kind=NodeType.HOST)

    graph2.add_edge("host2", "eth0", kind=RelationshipType.HAS_INTERFACE)
    graph2.add_edge("host2", "eth1", kind=RelationshipType.HAS_INTERFACE)

    merged_graph = merge_graphs(graph, graph2)
    assert merged_graph.number_of_nodes() == 5
