from domain.observation_to_graph import observation_to_graph
from domain.observations import (
    DiscoveredHost,
    DnsObservation,
    HostNetworkObservation,
    InterfaceAdress,
    NeighborsObservation,
    NetworkInterface,
)
from domain.types import NodeType, RelationshipType


def test_dns_observation_can_be_represented_as_graph():
    observation = DnsObservation(
        command="command",
        output="output",
        domain="app.exemple.com",
        addresses=["192.0.0.10"],
    )

    graph = observation_to_graph(observation)

    assert graph.number_of_nodes() == 3
    assert graph.number_of_edges() == 2

    assert graph.nodes["app.exemple.com"]["kind"] == NodeType.DOMAIN
    assert graph.nodes["192.0.0.10"]["kind"] == NodeType.IP_ADDRESS

    assert graph.has_edge("app.exemple.com", "192.0.0.10")
    assert (
        graph.edges["app.exemple.com", "192.0.0.10", 0]["kind"]
        == RelationshipType.RESOLVES_TO
    )

    # TODO vérifier l'insertion de public_internet


def test_scan_neighbor_information_can_be_represented_as_graph():
    observation = NeighborsObservation(
        command="command",
        output="output",
        cidr="192.168.1.0/24",
        hosts=[
            DiscoveredHost(
                status="up",
                ip_address="192.168.1.1",
                hostname="gateway.local",
            ),
            DiscoveredHost(
                status="up",
                ip_address="192.168.1.10",
                hostname="workstation.local",
            ),
        ],
    )

    graph = observation_to_graph(observation)

    assert (
        graph.number_of_nodes() == 3
    )  # TODO : Rajouter le test pour la présence du network

    assert graph.nodes["192.168.1.1"]["kind"] == NodeType.IP_ADDRESS
    assert graph.nodes["192.168.1.10"]["kind"] == NodeType.IP_ADDRESS


def test_inspect_host_network_can_be_represented_as_graph():
    observation = HostNetworkObservation(
        command="command",
        output="output",
        host_ip_address="192.0.0.1",
        interfaces=[
            NetworkInterface(
                name="wlp1s0",
                adresses=[
                    InterfaceAdress(
                        ip_address="10.135.71.120",
                        prefix_length=22,
                        broadcast="10.135.71.255",
                    )
                ],
            )
        ],
    )
    graph = observation_to_graph(observation)

    assert graph.number_of_nodes() == 4
    # TODO : préciser le nouveau node
