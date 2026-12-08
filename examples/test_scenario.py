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
action_provider.update(main_graph)
print(action_provider)
print("resolve_dns de app.example.com")
print("93.184.216.34")
print("93.184.216.35")

observation = action_provider.getAction("dnsresolve de app.example.com").run()

dns_graph = observation_to_graph(observation)
main_graph = merge_graphs(main_graph, dns_graph)
plot_graph(main_graph, "On fait la résolution DNS de app.example.com")
# Scan du réseau à partir de 93.184.216.34-------------------------------------------------------------

ssh_credentials_repository.add(
    SshCredentials(ip="93.184.216.34", login="login", password="password")
)
action_provider.update(main_graph)
print(action_provider)
observation = action_provider.getAction("inspecthost_network de 93.184.216.34").run()
dns_graph = observation_to_graph(observation)
main_graph = merge_graphs(main_graph, dns_graph)
plot_graph(main_graph, "Scan du réseau à partir de 93.184.216.34")

# Scan de voisins à a partir de 192.0.0.10------------------------------------------------------------
print("scan_neighbors 192.0.0.10")
# Il faut arriver à considérer que si on a accès à une ip, on a accès à toutes les ips de l'hôte
ssh_credentials_repository.add(
    SshCredentials(ip="10.2.4.25", login="login", password="password")
)
action_provider.update(main_graph)
print(action_provider)
print(neighbors_nmap_runner.scan.return_value)

observation = action_provider.getAction("SCAN_NEIGHBORS FROM 10.2.4.25").run()
dns_graph = observation_to_graph(observation)
main_graph = merge_graphs(main_graph, dns_graph)
plot_graph(main_graph, "After neighbor scan")

# Ajout de
# Scan de voisins à a partir de 192.0.0.11------------------------------------------------------------
"""print("scan_neighbors 192.0.0.11")
ssh_credentials_repository.add(SshCredentials(ip="10.2.4.23",login="login",password="password"))
action_provider.update(main_graph)
print(action_provider)
print(neighbors_nmap_runner.scan.return_value)

observation = action_provider.getAction("SCAN_NEIGHBORS FROM 10.2.4.23")
dns_graph = observation_to_graph(observation)
main_graph = merge_graphs(main_graph, dns_graph)
plot_graph(main_graph, "After neighbor scan")"""
