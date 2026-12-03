from networkx import MultiDiGraph

from domain.ip_address import IPAddress
from domain.observations import DnsObservation
from domain.types import NodeType, RelationshipType


def dns_request_handler(observation: DnsObservation, graph: MultiDiGraph[str]) -> None:
    graph.add_node(observation.domain, kind=NodeType.DOMAIN)
    for adress in observation.addresses:
        graph.add_node(adress, kind=NodeType.IP_ADDRESS)
        graph.add_edge(observation.domain, adress, kind=RelationshipType.RESOLVES_TO)
        ip_class = IPAddress.from_string(adress)
        if ip_class.is_public:  # TODO : factoriser (1)
            if not graph.has_node("public_internet"):
                graph.add_node("public_internet", kind=NodeType.NETWORK)
            graph.add_edge(adress, "public_internet", kind=RelationshipType.BELONGS_TO)
