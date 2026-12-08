from unittest.mock import Mock

import networkx as nx

from domain.merge_graph import merge_graphs
from domain.observation_to_graph import observation_to_graph
from domain.types import NodeType
from infrastructure.actions.resolve_dns import ResolveDns


def test_from_dns_resolution_to_graph_integration():
    base_graph = nx.MultiDiGraph()
    resolver = Mock()
    resolver.resolve.return_value = [
        Mock(to_text=Mock(return_value="192.0.0.10")),
        Mock(to_text=Mock(return_value="192.0.0.11")),
    ]
    action = ResolveDns("app.example.com", resolver=resolver)
    observation = action.run()
    resolver.resolve.assert_called_once_with("app.example.com", "A")
    graph = observation_to_graph(observation)
    base_graph = merge_graphs(base_graph, graph)

    assert base_graph.number_of_nodes() == 4
    assert base_graph.nodes["192.0.0.10"]["kind"] == NodeType.IP_ADDRESS
    assert base_graph.nodes["192.0.0.11"]["kind"] == NodeType.IP_ADDRESS
    assert base_graph.nodes["app.example.com"]["kind"] == NodeType.DOMAIN

    # TODO Ajouter la vérification du public internet
