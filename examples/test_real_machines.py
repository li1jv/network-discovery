import sys

from networkx import MultiDiGraph

from application.discovery_session import DiscoverySession
from domain.acion_provider import ActionProvider
from domain.credentials.ssh_credentials import SshCredentials
from domain.credentials.ssh_credentials_repository import SshCredentialsRepository
from domain.types import NodeType
from infrastructure.actions.inspect_host_network_factory import (
    InspectHostNetworkFactory,
)
from infrastructure.actions.resolve_dns_factory import ResolveDnsFactory
from infrastructure.actions.runners.ip_a_runner import IpARunner
from infrastructure.actions.runners.scan_runner import ScanRunner
from infrastructure.actions.scan_neighbors_factory import ScanNeighborsFactory
from infrastructure.save_graph.save_graph import upload

# Initialisation
ssh_credentials_repository = SshCredentialsRepository()
ssh_credentials_repository.add(
    SshCredentials(ip="10.0.0.10", login="login1", password="password1")
)

# ---------------------------------------------------------------------------------------

action_provider = ActionProvider(
    ssh_credentials_repository,
    ResolveDnsFactory(),
    InspectHostNetworkFactory(IpARunner(ssh_credentials_repository)),
    ScanNeighborsFactory(ScanRunner(ssh_credentials_repository)),
)
# Création du domaine étudié

first_argument = sys.argv[1] if len(sys.argv) > 1 else None
if first_argument is not None:
    main_graph = upload(first_argument)
    color_mode = "observation_status"
else:
    main_graph: MultiDiGraph[str] = MultiDiGraph()
    main_graph.add_node("app.example.com", kind=NodeType.DOMAIN)
    color_mode = "kind"

discovery_session = DiscoverySession(
    action_provider, ssh_credentials_repository, color_mode
)
discovery_session.run()
# Scénario de test-------------------------------------------------------------
"""
resolve_dns app.example.com
add_credentials 93.184.216.34 login password
inspect_host_network 93.184.216.34
#TODO : si on est connecté à un HOTE via une IP, on a accès à toutes les IPs
# de l'hôte. => modifier action_provider en conséquence
add_credentials 10.2.4.25 login password
discover_hosts 10.2.4.25 10.2.4.0/24
"""
