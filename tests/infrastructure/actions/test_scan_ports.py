from unittest.mock import Mock

from domain.observations import OpenPort
from infrastructure.actions.scan_ports import ScanPorts


def test_scan_ports():

    nmap_runner = Mock()
    nmap_runner.scan.return_value = """
    <nmaprun>
      <host>
        <address addr="192.0.0.10" addrtype="ipv4"/>
        <ports>
          <port protocol="tcp" portid="80">
            <state state="open"/>
            <service name="http" product="nginx" version="1.24"/>
          </port>
          <port protocol="tcp" portid="443">
            <state state="closed"/>
          </port>
        </ports>
      </host>
    </nmaprun>
    """

    action = ScanPorts("192.0.0.10", runner=nmap_runner)
    observation = action.run()

    nmap_runner.scan.assert_called_once_with("192.0.0.10")

    assert observation.address == "192.0.0.10"
    assert observation.ports == [
        OpenPort(
            number=80,
            protocol="tcp",
            state="open",
            service="http",
            product="nginx",
            version="1.24",
        ),
        OpenPort(
            number=443,
            protocol="tcp",
            state="closed",
            service=None,
            product=None,
            version=None,
        ),
    ]
