from networkx import MultiDiGraph

from domain.node_relationships import (
    get_interfaces_from_host,
    get_ips_from_host,
    get_ips_from_interface,
    get_network,
    get_related_host,
    get_related_host_from_ip,
    get_related_interface,
    resolves_to_ip,
)
from domain.types import NodeType, RelationshipType


def test_node_with_network():
    graph = MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph.add_node("192.0.0.0/24", kind=NodeType.NETWORK)
    graph.add_edge("192.0.0.10", "192.0.0.0/24", kind=RelationshipType.BELONGS_TO)
    assert get_network(graph, "192.0.0.10") == "192.0.0.0/24"


def test_node_without_network():
    graph = MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    assert get_network(graph, "192.0.0.10") == None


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


def test_get_related_interface():
    graph = MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph.add_node("eth0", kind=NodeType.NETWORK_INTERFACE)
    graph.add_edge("eth0", "192.0.0.10", kind=RelationshipType.HAS_ADDRESS)

    assert get_related_interface(graph, "192.0.0.10") == "eth0"


def test_get_no_related_interface():
    graph = MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)

    assert get_related_interface(graph, "192.0.0.10") == None


def test_get_related_host():
    graph = MultiDiGraph()
    graph.add_node("eth0", kind=NodeType.NETWORK_INTERFACE)
    graph.add_node("host", kind=NodeType.HOST)
    graph.add_edge("host", "eth0", kind=RelationshipType.HAS_INTERFACE)

    assert get_related_host(graph, "eth0") == "host"


def test_get_no_related_host():
    graph = MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    assert get_related_host(graph, "192.0.0.10") == None


def test_get_related_host_from_ip():
    graph = MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph.add_node("eth0", kind=NodeType.NETWORK_INTERFACE)
    graph.add_edge("eth0", "192.0.0.10", kind=RelationshipType.HAS_ADDRESS)

    graph.add_node("192.0.0.11", kind=NodeType.IP_ADDRESS)
    graph.add_node("eth1", kind=NodeType.NETWORK_INTERFACE)
    graph.add_edge("eth1", "192.0.0.11", kind=RelationshipType.HAS_ADDRESS)

    graph.add_node("host", kind=NodeType.HOST)

    graph.add_edge("host", "eth0", kind=RelationshipType.HAS_INTERFACE)
    graph.add_edge("host", "eth1", kind=RelationshipType.HAS_INTERFACE)

    assert get_related_host_from_ip(graph, "192.0.0.10") == "host"


def test_get_interfaces_from_host():
    graph = MultiDiGraph()
    graph.add_node("eth0", kind=NodeType.NETWORK_INTERFACE)

    graph.add_node("eth1", kind=NodeType.NETWORK_INTERFACE)

    graph.add_node("host", kind=NodeType.HOST)

    graph.add_edge("host", "eth0", kind=RelationshipType.HAS_INTERFACE)
    graph.add_edge("host", "eth1", kind=RelationshipType.HAS_INTERFACE)

    assert get_interfaces_from_host(graph, "host") == ["eth0", "eth1"]


def test_get_ip_from_interface():
    graph = MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph.add_node("eth0", kind=NodeType.NETWORK_INTERFACE)
    graph.add_edge("eth0", "192.0.0.10", kind=RelationshipType.HAS_ADDRESS)

    assert get_ips_from_interface(graph, "eth0") == ["192.0.0.10"]


def test_get_ips_from_host():
    graph = MultiDiGraph()
    graph.add_node("192.0.0.10", kind=NodeType.IP_ADDRESS)
    graph.add_node("eth0", kind=NodeType.NETWORK_INTERFACE)
    graph.add_edge("eth0", "192.0.0.10", kind=RelationshipType.HAS_ADDRESS)

    graph.add_node("192.0.0.11", kind=NodeType.IP_ADDRESS)
    graph.add_node("eth1", kind=NodeType.NETWORK_INTERFACE)
    graph.add_edge("eth1", "192.0.0.11", kind=RelationshipType.HAS_ADDRESS)

    graph.add_node("host", kind=NodeType.HOST)

    graph.add_edge("host", "eth0", kind=RelationshipType.HAS_INTERFACE)
    graph.add_edge("host", "eth1", kind=RelationshipType.HAS_INTERFACE)

    assert get_ips_from_host(graph, "host") == ["192.0.0.10", "192.0.0.11"]
