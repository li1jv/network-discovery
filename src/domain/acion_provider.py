from networkx import MultiDiGraph

from domain.credentials.ssh_credentials_repository import SshCredentialsRepository
from domain.node_relationships import get_network, resolves_to_ip
from domain.types import NodeType


def action_provider(
    graph: MultiDiGraph[str], credentials_repository: SshCredentialsRepository
) -> list[str]:
    possible_actions: list[str] = []
    node_type: NodeType | None
    for node, node_type in graph.nodes(data="kind"):
        match node_type:
            case NodeType.IP_ADDRESS:
                if credentials_repository.get(node) is not None:
                    network: str = get_network(graph, node)
                    if network is not None:
                        possible_actions.append(
                            "NEIGHBOUR_SCAN SUBNETWORK FROM " + node
                        )
                    possible_actions.append("SCAN NETWORK FOR " + node)
            case NodeType.DOMAIN:
                if not resolves_to_ip(graph, node):
                    possible_actions.append("RESOLVE DNS FOR " + node)

    return possible_actions
