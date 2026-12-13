from unittest.mock import Mock

from domain.observations import DiscoveredHost
from infrastructure.actions.scan_neighbors import ScanNeighbors


def test_scan_ports():

    neighbors_nmap_runner = Mock()
    neighbors_nmap_runner.scan.return_value = """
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
    <address addr="192.168.1.10" addrtype="ipv4"/>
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

    action = ScanNeighbors("192.0.0.10", "192.168.1.0/24", runner=neighbors_nmap_runner)
    observation = action.run()

    neighbors_nmap_runner.scan.assert_called_once_with("192.0.0.10", "192.168.1.0/24")

    assert observation.hosts == [
        DiscoveredHost(
            status="up",
            ip_address="192.168.1.1",  # TODO : we could have multiple adresses ...
            hostname="gateway.local",  # TODO : we could have multiple hostnames
            # TODO : we could use the MAC Adress to determine the NIC Model
        ),
        DiscoveredHost(
            status="up",
            ip_address="192.168.1.10",  # TODO : we could have multiple adresses ...
            hostname="workstation.local",  # TODO : we could have multiple hostnames
        ),
    ]
