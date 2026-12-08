from networkx import MultiDiGraph

from domain.credentials.ssh_credentials_repository import SshCredentialsRepository
from domain.node_relationships import get_network, resolves_to_ip
from domain.types import NodeType
from infrastructure.actions.inspect_host_network import InspectHostNetwork
from infrastructure.actions.resolve_dns import ResolveDns
from infrastructure.actions.scan_neighbors import ScanNeighbors

type Action = ResolveDns | ScanNeighbors | InspectHostNetwork


class ActionProvider:
    def __init__(self, credentials_repository: SshCredentialsRepository) -> None:
        self._possible_actions: list[Action] = []
        self._credentials_repository: SshCredentialsRepository = credentials_repository

    def update(self, graph: MultiDiGraph[str]) -> None:
        self._possible_actions = []
        node_type: NodeType | None
        for node, node_type in graph.nodes(data="kind"):
            match node_type:
                case NodeType.IP_ADDRESS:
                    if self._credentials_repository.get(node) is not None:
                        network: str = get_network(graph, node)
                        if network is not None:
                            self._possible_actions.append(ScanNeighbors(node))
                        self._possible_actions.append(InspectHostNetwork(node))
                case NodeType.DOMAIN:
                    if not resolves_to_ip(graph, node):
                        self._possible_actions.append(ResolveDns(node))

    def get(self) -> list[Action]:
        return self._possible_actions

    def __str__(self) -> str:
        return "POSSIBLE ACTIONS : " + ",".join(str(action) for action in self.get())
