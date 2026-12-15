import xml.etree.ElementTree as ET
from typing import Any

from domain.observations.neighbors_observation import (
    DiscoveredHost,
    NeighborsObservation,
)

# TODO : create a runner type


class ScanNeighbors:
    def __init__(self, ip: str, cidr: str, runner: Any) -> None:
        self._ip = ip
        self._cidr = cidr
        self._runner = runner

    def __str__(self) -> str:
        return "discover_hosts " + self._ip + " " + self._cidr

    def run(self) -> NeighborsObservation:
        output = self._runner.scan(self._ip, self._cidr)
        root = ET.fromstring(output)
        observation = NeighborsObservation(
            command=self.__str__(), output=output, cidr=self._cidr
        )
        for host in root.findall("./host"):
            ip_address = None
            for address in host.findall("./address"):
                if address.get("addrtype") == "ipv4":
                    ip_address = address.get("addr")
            if ip_address == None:
                break
            current_observation_data = DiscoveredHost(ip_address=ip_address)
            current_observation_data.status = (
                s.get("state") if (s := host.find("status")) is not None else None
            )
            for hostname in host.findall("./hostnames/hostname"):
                if hostname.get("type") == "PTR":
                    current_observation_data.hostname = hostname.get("name")
            observation.hosts.append(current_observation_data)
        return observation
