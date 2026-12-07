from networkx import MultiDiGraph

from domain.node_relationships import belongs_to_network, resolves_to_ip
from domain.types import NodeType, RelationshipType


def test_node_with_network():
    graph = MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph.add_node("192.0.0.0/24", kind=NodeType.NETWORK)
    graph.add_edge("192.0.0.10", "192.0.0.0/24", kind=RelationshipType.BELONGS_TO)
    assert belongs_to_network(graph, "192.0.0.10") == True


def test_node_without_network():
    graph = MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    assert belongs_to_network(graph, "192.0.0.10") == False


def test_domain_with_ip():
    graph = MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph.add_node("example.com", kind=NodeType.DOMAIN)
    graph.add_edge("example.com", "192.0.0.10", kind=RelationshipType.RESOLVES_TO)
    assert resolves_to_ip(graph, "example.com") == True


def test_domain_without_ip():
    graph = MultiDiGraph()
    graph.add_node("example.com", kind=NodeType.DOMAIN)
    assert resolves_to_ip(graph, "example.com") == False
