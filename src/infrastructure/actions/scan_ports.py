import xml.etree.ElementTree as ET
from typing import Any

from domain.observations import OpenPort, PortsObservation


class ScanPorts:
    def __init__(self, ip: str, runner: Any) -> None:
        self._ip: str = ip
        self._runner: Any = runner

    def __str__(self) -> str:
        return "scan_ports " + self._ip

    def run(self) -> PortsObservation:
        if self._runner == None:
            print("TODO")
            # TODO
            # Execute Nmap -oX and return the process's stdout
        output = self._runner.scan(self._ip)
        root = ET.fromstring(output)
        host = root.find("host")
        if host is None:
            raise ValueError("scan_ports : unable to parse host element")
        address = host.find("address")
        if address is None:
            raise ValueError("scan_ports : unable to parse address element")
        address_value = address.get("addr")
        if address_value is None:
            raise ValueError("scan_ports : unable to parse address string")
        observation = PortsObservation(
            command=self.__str__(), output=output, address=address_value, ports=[]
        )
        for port in host.findall("./ports/port"):
            service_value = None
            product_value = None
            version_value = None

            port_id_value = int(p) if (p := port.get("portid")) is not None else None

            protocol_value = port.get("protocol")

            state_value = (
                s.get("state") if (s := port.find("state")) is not None else None
            )

            service = port.find("service")
            if service != None:
                service_value = service.get("name")
                product_value = service.get("product")
                version_value = service.get("version")
            observation.ports.append(
                OpenPort(
                    number=port_id_value,
                    protocol=protocol_value,
                    state=state_value,
                    service=service_value,
                    product=product_value,
                    version=version_value,
                )
            )
        return observation
