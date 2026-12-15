import re
import sys
from unittest.mock import Mock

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
from infrastructure.actions.scan_neighbors_factory import ScanNeighborsFactory
from infrastructure.save_logs.save_logs import save_logs
from infrastructure.visualisation.plot_graph import plot_graph
from presentation.cli_renderer import ConsoleCli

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

console_cli = ConsoleCli()
print("resolve_dns app.example.com")
print("93.184.216.34")
print("93.184.216.35")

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
