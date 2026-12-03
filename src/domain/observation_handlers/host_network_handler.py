from ipaddress import ip_network

from networkx import MultiDiGraph

from domain.ip_address import IPAddress
from domain.observations import HostNetworkObservation
from domain.types import NodeType, RelationshipType


def host_network_handler(
    observation: HostNetworkObservation, graph: MultiDiGraph[str]
) -> None:
    graph.add_node(
        "host" + observation.host_ip_address, kind=NodeType.HOST
    )  # TODO Non, ce n'est pas une bonne idee ...
    # Il peut y avoir plusieurs ip sur un host : il faut trouver autre chose !
    for network_interface in observation.interfaces:
        graph.add_node(network_interface.name, kind=NodeType.NETWORK_INTERFACE)
        graph.add_edge(
            "host" + observation.host_ip_address,
            network_interface.name,
            kind=RelationshipType.HAS_INTERFACE,
        )
        for interface_adress in network_interface.adresses:
            ip_net = ip_network(
                interface_adress.ip_address + "/" + str(interface_adress.prefix_length),
                strict=False,
            )
            ip_class = IPAddress.from_string(interface_adress.ip_address)
            graph.add_node(interface_adress.ip_address, kind=NodeType.IP_ADDRESS)
            graph.add_edge(
                network_interface.name,
                interface_adress.ip_address,
                kind=RelationshipType.HAS_ADDRESS,
            )
            if not ip_class.is_public:  # TODO : factoriser avec 1
                if not graph.has_node(str(ip_net)):
                    graph.add_node(str(ip_net), kind=NodeType.NETWORK)
                graph.add_edge(
                    interface_adress.ip_address,
                    str(ip_net),
                    kind=RelationshipType.BELONGS_TO,
                )
