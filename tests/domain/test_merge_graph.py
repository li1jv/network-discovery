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


def test_merge_different_nodes():
    graph = nx.MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)

    similar_graph = nx.MultiDiGraph()
    similar_graph.add_node("192.0.0.11", kind=NodeType.IP_ADDRESS)
    merged_graph = merge_graphs(graph, similar_graph)

    assert merged_graph.number_of_nodes() == 2
    assert merged_graph.nodes["192.0.0.10"]["kind"] == NodeType.IP_ADDRESS
    assert merged_graph.nodes["192.0.0.11"]["kind"] == NodeType.IP_ADDRESS
