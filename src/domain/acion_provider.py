from networkx import MultiDiGraph

from domain.credentials.ssh_credentials_repository import SshCredentialsRepository
from domain.node_relationships import (
    get_ips_from_host,
    get_network,
    get_related_host_from_ip,
    resolves_to_ip,
)
from domain.types import NodeType
from infrastructure.actions.inspect_host_network import InspectHostNetwork
from infrastructure.actions.inspect_host_network_factory import (
    InspectHostNetworkFactory,
)
from infrastructure.actions.resolve_dns import ResolveDns
from infrastructure.actions.resolve_dns_factory import ResolveDnsFactory
from infrastructure.actions.runners.ip_a_runner import IpARunner
from infrastructure.actions.scan_neighbors import ScanNeighbors
from infrastructure.actions.scan_neighbors_factory import ScanNeighborsFactory

type Action = ResolveDns | ScanNeighbors | InspectHostNetwork


class ActionProvider:
    def __init__(
        self,
        credentials_repository: SshCredentialsRepository,
        resolve_dns_factory: ResolveDnsFactory | None = None,
        inspect_host_network_factory: InspectHostNetworkFactory | None = None,
        scan_neighbors_factory: ScanNeighborsFactory | None = None,
    ) -> None:
        self._possible_actions: list[Action] = []
        self._credentials_repository: SshCredentialsRepository = credentials_repository
        self._inspect_host_network_factory = (
            inspect_host_network_factory
            or InspectHostNetworkFactory(IpARunner(credentials_repository))
        )
        self._resolve_dns_factory = resolve_dns_factory or ResolveDnsFactory()
        self._scan_neighbors_factory = scan_neighbors_factory or ScanNeighborsFactory()

    def update(self, graph: MultiDiGraph[str]) -> None:
        self._possible_actions = []
        node_type: NodeType | None
        for node, node_type in graph.nodes(data="kind"):
            match node_type:
                case NodeType.IP_ADDRESS:
                    if self._credentials_repository.get(node) is not None:
                        # TODO : permettre de scanner TOUS les réseaux accessibles depuis cette ip si connus.
                        # 1 : récupérer l'host
                        host_related_to_ip = get_related_host_from_ip(graph, node)
                        # 2 : récupérer toutes les ips associées à l'host s'il existe, sinon on ne considère
                        # que l'ip accessible
                        ips_to_scan = (
                            get_ips_from_host(graph, host_related_to_ip)
                            if host_related_to_ip is not None
                            else [node]
                        )
                        # 3 : pour chaque ip, faire l'action suivante :
                        for ip_to_scan in ips_to_scan:
                            network: str = get_network(graph, ip_to_scan)
                            if network is not None and network != "public_internet":
                                self._possible_actions.append(
                                    self._scan_neighbors_factory.get(
                                        ip_to_scan, network
                                    )
                                )
                        print("DEBUG :" + node)
                        self._possible_actions.append(
                            self._inspect_host_network_factory.get(node)
                        )
                case NodeType.DOMAIN:
                    if not resolves_to_ip(graph, node):
                        self._possible_actions.append(
                            self._resolve_dns_factory.get(node)
                        )

    def get(self) -> list[Action]:
        return self._possible_actions

    def getList(self) -> list[str]:
        return [str(action) for action in self.get()]

    def __str__(self) -> str:
        return "POSSIBLE ACTIONS : " + ",".join(str(action) for action in self.get())

    def getAction(self, command: str) -> Action:
        for action in self._possible_actions:
            if str(action) == command:
                return action
        raise ValueError("action " + command + " inconnue")
