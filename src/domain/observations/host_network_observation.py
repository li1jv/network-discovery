from dataclasses import dataclass, field

from domain.observations.observation import Observation


@dataclass(frozen=True, kw_only=True)
class InterfaceAdress:
    ip_address: str
    prefix_length: int
    broadcast: str


@dataclass(frozen=True, kw_only=True)
class NetworkInterface:
    name: str
    adresses: list[InterfaceAdress] = field(default_factory=list)


@dataclass(frozen=True, kw_only=True)
class HostNetworkObservation(Observation):
    host_ip_address: str
    interfaces: list[NetworkInterface] = field(default_factory=list)

    def appendToNetworkInterfaces(
        self, name: str, interface_adress: InterfaceAdress
    ) -> None:
        for interface in self.interfaces:
            if interface.name == name:
                interface.adresses.append(interface_adress)
                return
        self.interfaces.append(NetworkInterface(name=name, adresses=[interface_adress]))
