import re
import sys

import networkx as nx
from prompt_toolkit import prompt
from prompt_toolkit.completion import WordCompleter

from domain.acion_provider import ActionProvider
from domain.credentials.ssh_credentials import SshCredentials
from domain.credentials.ssh_credentials_repository import SshCredentialsRepository
from domain.merge_graph import merge_graphs
from domain.observation_to_graph import observation_to_graph
from domain.types import NodeType
from infrastructure.actions.inspect_host_network_factory import (
    InspectHostNetworkFactory,
)
from infrastructure.actions.resolve_dns_factory import ResolveDnsFactory
from infrastructure.actions.runners.ip_a_runner import IpARunner
from infrastructure.actions.runners.scan_runner import ScanRunner
from infrastructure.actions.scan_neighbors_factory import ScanNeighborsFactory
from infrastructure.visualisation.plot_graph import plot_graph

# Initialisation
main_graph = nx.MultiDiGraph()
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
main_graph.add_node("10.0.0.10", kind=NodeType.IP_ADDRESS)
plot_graph(main_graph, "Situation initiale : on s interesse au domaine app.example.com")

# Résolution DNS--------------------------------------------------------------------------------------

while True:
    action_provider.update(main_graph)
    print(action_provider)
    completer = WordCompleter(
        action_provider.getList() + ["exit", "add_credentials"], sentence=True
    )

    command = prompt(
        "> ",
        completer=completer,
        complete_while_typing=True,
    )
    if command == "exit":
        sys.exit(0)
    elif match := re.fullmatch(r"add_credentials\s+(\S+)\s+(\S+)\s+(\S+)", command):
        ip, login, password = match.groups()
        if ip and login and password:
            ssh_credentials_repository.add(
                SshCredentials(ip=ip, login=login, password=password)
            )
        else:
            print("ip, login, and password must be defined")
    elif match := re.fullmatch(
        r"test_credentials\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)", command
    ):
        host, target, login, password = match.groups()
        if host and target and login and password:
            # DOING-------------------------------------------------------------------------
            ssh_credentials_repository.connect_with_rebound(
                host, target, login, password
            )
        else:
            print("ip, login, and password must be defined")
    else:
        try:
            observation = action_provider.getAction(command).run()
            dns_graph = observation_to_graph(observation)
            main_graph = merge_graphs(main_graph, dns_graph)
            plot_graph(main_graph, "On fait la résolution DNS de app.example.com")
        except ValueError as e:
            print(e)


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
