import re
import sys

import networkx as nx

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
from infrastructure.save_logs.save_logs import save_logs
from infrastructure.visualisation.plot_graph import plot_graph
from presentation.cli_renderer import ConsoleCli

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
history = []
console_cli = ConsoleCli()
while True:
    action_provider.update(main_graph)
    actions = action_provider.getList()
    console_cli.print_actions(actions)
    command = console_cli.render_prompt(actions)

    if command == "exit":
        filename = save_logs(history)
        console_cli.print("data saved in {filename}")
        console_cli.print_observation_table(history, "Récapitulatif")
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
            history.append(observation)
            dns_graph = observation_to_graph(observation)
            main_graph = merge_graphs(main_graph, dns_graph)
            plot_graph(main_graph, "On fait la résolution DNS de app.example.com")
            console_cli.print_observation_table([observation], "Observation")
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
