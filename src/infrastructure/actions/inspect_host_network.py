import json
from typing import Any

from domain.observations.host_network_observation import (
    HostNetworkObservation,
    InterfaceAdress,
)


# TODO : type ip_a_runner
def inspect_host_network(ip: str, ip_a_runner: Any) -> HostNetworkObservation:
    observation = HostNetworkObservation(host_ip_address=ip)
    interfaces = json.loads(ip_a_runner.execute(ip))

    # TODO : considérer les addresses autres que IPV4
    # TODO : vérifier la possibilité d'avoir plus d'une adresse sur une même interface
    for interface in interfaces:
        if interface["link_type"] == "ether":
            for address in interface["addr_info"]:
                if address["scope"] == "global":
                    interface_adress = InterfaceAdress(
                        ip_address=address["local"],
                        prefix_length=address["prefixlen"],
                        broadcast=address["broadcast"],
                    )
                    observation.appendToNetworkInterfaces(
                        name=interface["ifname"], interface_adress=interface_adress
                    )
    return observation
