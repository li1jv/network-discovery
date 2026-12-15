import re
import sys

from networkx import MultiDiGraph

from domain.acion_provider import ActionProvider
from domain.credentials.ssh_credentials import SshCredentials
from domain.credentials.ssh_credentials_repository import SshCredentialsRepository
from domain.merge_graph import merge_graphs
from domain.observation_to_graph import observation_to_graph
from domain.observations.observation import Observation
from infrastructure.save_graph.save_graph import save_graph
from infrastructure.save_logs.save_logs import save_logs
from infrastructure.visualisation.plot_graph import plot_graph
from presentation.cli_renderer import ConsoleCli


class DiscoverySession:
    def __init__(
        self,
        action_provider: ActionProvider,
        ssh_credentials_repository: SshCredentialsRepository,
        main_graph: MultiDiGraph[str] | None = None,
    ) -> None:
        self._action_provider: ActionProvider = action_provider
        self._history: list[Observation] = []
        self._main_graph: MultiDiGraph[str] = (
            main_graph if main_graph is not None else MultiDiGraph()
        )
        plot_graph(
            self._main_graph,
            "Situation initiale : on s interesse au domaine app.example.com",
        )
        self._console_cli = ConsoleCli()
        self._ssh_credentials_repository = ssh_credentials_repository

    def run(self) -> None:

        print("resolve_dns app.example.com")
        print("93.184.216.34")
        print("93.184.216.35")

        while True:
            self._action_provider.update(self._main_graph)
            actions = self._action_provider.getList()
            self._console_cli.print_actions(actions)
            command = self._console_cli.render_prompt(actions)

            if command == "exit":
                log_filename = save_logs(self._history)
                graph_filename = save_graph(self._main_graph)

                self._console_cli.print("data saved in " + log_filename)
                self._console_cli.print("graph saved in " + graph_filename)
                self._console_cli.print_observation_table(
                    self._history, "Récapitulatif"
                )
                sys.exit(0)
            elif match := re.fullmatch(
                r"add_credentials\s+(\S+)\s+(\S+)\s+(\S+)", command
            ):
                ip, login, password = match.groups()
                if ip and login and password:
                    self._ssh_credentials_repository.add(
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
                    self._ssh_credentials_repository.connect_with_rebound(
                        host, target, login, password
                    )
                else:
                    print("ip, login, and password must be defined")
            else:
                try:
                    observation = self._action_provider.getAction(command).run()
                    self._history.append(observation)
                    dns_graph = observation_to_graph(observation)
                    self._main_graph = merge_graphs(self._main_graph, dns_graph)
                    plot_graph(
                        self._main_graph, "On fait la résolution DNS de app.example.com"
                    )

                    self._console_cli.print_observation_table(
                        [observation], "Observation"
                    )
                except ValueError as e:
                    print(e)
