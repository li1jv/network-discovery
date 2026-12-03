from networkx import MultiDiGraph

from domain.observations import (
    DnsObservation,
    HostNetworkObservation,
    NeighborsObservation,
    Observation,
)

from . import observation_handlers as handlers


def observation_to_graph(observation: Observation) -> MultiDiGraph[str]:
    graph: MultiDiGraph[str] = MultiDiGraph()
    # TODO : passer à un Command Pattern pour plus d'extensibilité ...
    match observation:
        case DnsObservation():
            handlers.dns_request_handler(observation, graph)
        case NeighborsObservation():
            handlers.neighbors_handler(observation, graph)
        case HostNetworkObservation():
            handlers.host_network_handler(observation, graph)
        case _:
            raise NotImplementedError(f"Unsupported observation : {observation}")
    return graph
