from networkx import MultiDiGraph

from domain.observations import NeighborsObservation
from domain.types import NodeType


def neighbors_handler(
    observation: NeighborsObservation, graph: MultiDiGraph[str]
) -> None:
    for host in observation.hosts:
        graph.add_node(host.ip_address, kind=NodeType.IP_ADDRESS)
