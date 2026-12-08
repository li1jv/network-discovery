from networkx import MultiDiGraph

from domain.observations import NeighborsObservation
from domain.types import NodeType, RelationshipType


def neighbors_handler(
    observation: NeighborsObservation, graph: MultiDiGraph[str]
) -> None:
    graph.add_node(observation.cidr, kind=NodeType.NETWORK)
    for host in observation.hosts:
        graph.add_node(host.ip_address, kind=NodeType.IP_ADDRESS)
        graph.add_edge(
            host.ip_address, observation.cidr, kind=RelationshipType.BELONGS_TO
        )
