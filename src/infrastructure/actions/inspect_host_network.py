import json
from typing import Any

from domain.observations.host_network_observation import (
    HostNetworkObservation,
    InterfaceAdress,
)

# TODO : type ip_a_runner


class InspectHostNetwork:
    def __init__(self, ip: str, ip_a_runner: Any) -> None:
        self._ip: str = ip
        self._ip_a_runner: Any = ip_a_runner

    def __str__(self) -> str:
        return "inspect_host_network " + self._ip

    def run(self) -> HostNetworkObservation:
        output = self._ip_a_runner.execute(self._ip)
        observation = HostNetworkObservation(
            command=self.__str__(), output=output, host_ip_address=self._ip
        )
        interfaces = json.loads(output)

        # TODO : considérer les addresses autres que IPV4
        # TODO : vérifier la possibilité d'avoir plus d'une adresse sur une même interface

        print(interfaces)
        for interface in interfaces:
            if interface["link_type"] == "ether":
                for address in interface["addr_info"]:
                    if address["scope"] == "global" and address["family"] == "inet":
                        interface_adress = InterfaceAdress(
                            ip_address=address["local"],
                            prefix_length=address["prefixlen"],
                            broadcast=address["broadcast"],
                        )
                        observation.appendToNetworkInterfaces(
                            name=interface["ifname"], interface_adress=interface_adress
                        )
        return observation
