import json
import re
import sys
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock

import networkx as nx
from prompt_toolkit import prompt
from prompt_toolkit.completion import WordCompleter
from rich.console import Console
from rich.table import Table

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
from infrastructure.actions.scan_neighbors_factory import ScanNeighborsFactory
from infrastructure.visualisation.plot_graph import plot_graph

# Initialisation
main_graph = nx.MultiDiGraph()
ssh_credentials_repository = SshCredentialsRepository()

ip_a_runner = Mock()
# On mocke la commande ip -j address show
# when execute is called with 93.184.216.34, it will return :
ip_a_runner.execute.return_value = """
[
  {
    "ifindex": 1,
    "ifname": "lo",
    "link_type": "test",
    "flags": ["LOOPBACK", "UP", "LOWER_UP"],
    "mtu": 65536,
    "operstate": "UNKNOWN",
    "addr_info": [
      {
        "family": "inet",
        "local": "127.0.0.1",
        "prefixlen": 8,
        "scope": "host"
      },
      {
        "family": "inet6",
        "local": "::1",
        "prefixlen": 128,
        "scope": "host"
      }
    ]
  },
  {
    "ifindex": 2,
    "ifname": "eth0",
    "link_type": "ether",
    "flags": ["BROADCAST", "MULTICAST", "UP", "LOWER_UP"],
    "mtu": 1500,
    "operstate": "UP",
    "addr_info": [
      {
        "family": "inet",
        "local": "10.2.4.25",
        "prefixlen": 24,
        "broadcast": "10.2.4.255",
        "scope": "global"
      }
    ]
  },
  {
    "ifindex": 3,
    "ifname": "eth1",
    "link_type": "ether",
    "flags": ["BROADCAST", "MULTICAST", "UP", "LOWER_UP"],
    "mtu": 1500,
    "operstate": "UP",
    "addr_info": [
      {
        "family": "inet",
        "local": "93.184.216.34",
        "prefixlen": 24,
        "broadcast": "93.184.216.255",
        "scope": "global"
      }
    ]
  }
]
"""
inspect_host_network_factory = InspectHostNetworkFactory(ip_a_runner)

resolver = Mock()
resolver.resolve.return_value = [
    Mock(to_text=Mock(return_value="93.184.216.34")),
    Mock(to_text=Mock(return_value="93.184.216.35")),
]
resolver_factory = ResolveDnsFactory(resolver)


# ---------------------------------------------------------------------------------------

neighbors_nmap_runner = Mock()
scan_response_10 = """
    <nmaprun scanner="nmap" args="nmap -sn -oX - 192.168.1.0/24" start="1791968400" startstr="Wed Oct 14 10:20:00 2026" version="7.95" xmloutputversion="1.05">
  <scaninfo type="ping" protocol="arp" numservices="0" services=""/>
  <verbose level="0"/>
  <debugging level="0"/>

  <host>
    <status state="up" reason="arp-response" reason_ttl="0"/>
    <address addr="10.2.4.24" addrtype="ipv4"/>
    <address addr="AA:BB:CC:DD:EE:01" addrtype="mac" vendor="Cisco Systems"/>
    <hostnames>
      <hostname name="gateway.local" type="PTR"/>
    </hostnames>
    <times srtt="1200" rttvar="500" to="100000"/>
  </host>

  <host>
    <status state="up" reason="arp-response" reason_ttl="0"/>
    <address addr="10.2.4.23" addrtype="ipv4"/>
    <address addr="AA:BB:CC:DD:EE:10" addrtype="mac" vendor="Dell Inc."/>
    <hostnames>
      <hostname name="workstation.local" type="PTR"/>
    </hostnames>
    <times srtt="1800" rttvar="600" to="100000"/>
  </host>

  <runstats>
    <finished time="1791968402" timestr="Wed Oct 14 10:20:02 2026" summary="Nmap done at Wed Oct 14 10:20:02 2026; 256 IP addresses (2 hosts up) scanned in 2.00 seconds" elapsed="2.00" exit="success"/>
    <hosts up="2" down="254" total="256"/>
  </runstats>
</nmaprun>
    """

scan_response_11 = """
    <nmaprun scanner="nmap" args="nmap -sn -oX - 192.168.1.0/24" start="1791968400" startstr="Wed Oct 14 10:20:00 2026" version="7.95" xmloutputversion="1.05">
  <scaninfo type="ping" protocol="arp" numservices="0" services=""/>
  <verbose level="0"/>
  <debugging level="0"/>

  <host>
    <status state="up" reason="arp-response" reason_ttl="0"/>
    <address addr="192.168.1.1" addrtype="ipv4"/>
    <address addr="AA:BB:CC:DD:EE:01" addrtype="mac" vendor="Cisco Systems"/>
    <hostnames>
      <hostname name="gateway.local" type="PTR"/>
    </hostnames>
    <times srtt="1200" rttvar="500" to="100000"/>
  </host>

  <host>
    <status state="up" reason="arp-response" reason_ttl="0"/>
    <address addr="192.168.1.11" addrtype="ipv4"/>
    <address addr="AA:BB:CC:DD:EE:10" addrtype="mac" vendor="Dell Inc."/>
    <hostnames>
      <hostname name="workstation.local" type="PTR"/>
    </hostnames>
    <times srtt="1800" rttvar="600" to="100000"/>
  </host>

  <runstats>
    <finished time="1791968402" timestr="Wed Oct 14 10:20:02 2026" summary="Nmap done at Wed Oct 14 10:20:02 2026; 256 IP addresses (2 hosts up) scanned in 2.00 seconds" elapsed="2.00" exit="success"/>
    <hosts up="2" down="254" total="256"/>
  </runstats>
</nmaprun>
    """

scan_responses = {"10.2.4.25": scan_response_10, "10.2.4.23": scan_response_11}

neighbors_nmap_runner.scan.side_effect = lambda ip: scan_responses[ip]

scan_neighbors_factory = ScanNeighborsFactory(neighbors_nmap_runner)

action_provider = ActionProvider(
    ssh_credentials_repository,
    resolver_factory,
    inspect_host_network_factory,
    scan_neighbors_factory,
)
# Création du domaine étudié
main_graph.add_node("app.example.com", kind=NodeType.DOMAIN)
plot_graph(main_graph, "Situation initiale : on s interesse au domaine app.example.com")

# Résolution DNS--------------------------------------------------------------------------------------
history = []

console = Console()
print("resolve_dns app.example.com")
print("93.184.216.34")
print("93.184.216.35")

while True:
    action_provider.update(main_graph)

    actions = action_provider.getList()

    console.print()
    console.rule(
        f"[bold cyan]Available actions ({len(actions)})",
        align="left",
        style="cyan",
    )

    if actions:
        for index, action in enumerate(actions, start=1):
            console.print(f"  [dim]{index:02}[/dim]  {action}")
    else:
        console.print("  [dim]No available actions[/dim]")

    console.print("\n[dim]Tab: autocomplete · exit: quit[/dim]")
    completer = WordCompleter(
        action_provider.getList() + ["exit", "add_credentials"], sentence=True
    )

    command = prompt(
        "> ",
        completer=completer,
        complete_while_typing=True,
    )
    if command == "exit":
        table = Table(title="Recapitulatif")

        table.add_column("ID", style="cyan")
        table.add_column("Observed at", style="green")
        table.add_column("Command", style="yellow")
        table.add_column("Output", max_width=60, overflow="ellipsis", no_wrap=True)

        for element in history:
            table.add_row(
                str(element.id),
                str(element.observed_at),
                str(element.command),
                str(element.output).replace("\n", " "),
            )

        console.print(table)
        directory = Path("saved_outputs")
        directory.mkdir(parents=True, exist_ok=True)

        filename = directory / f"history_{datetime.now():%Y%m%d_%H%M%S_%f}.json"

        console.print("data saved in {filename.absolute()}")
        data = [
            {
                "id": str(element.id),
                "observed_at": str(element.observed_at),
                "command": str(element.command),
                "output": str(element.output),
            }
            for element in history
        ]

        with filename.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        sys.exit(0)
    elif match := re.fullmatch(r"add_credentials\s+(\S+)\s+(\S+)\s+(\S+)", command):
        ip, login, password = match.groups()
        if ip and login and password:
            ssh_credentials_repository.add(
                SshCredentials(ip=ip, login=login, password=password)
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

            table = Table(title="Observations")

            table.add_column("ID", style="cyan")
            table.add_column("Observed at", style="green")
            table.add_column("Command", style="yellow")
            table.add_column("Output", max_width=60, overflow="ellipsis", no_wrap=True)

            table.add_row(
                str(observation.id),
                str(observation.observed_at),
                str(observation.command),
                str(observation.output).replace("\n", " "),
            )

            console.print(table)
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
