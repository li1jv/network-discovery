from typing import Any

from infrastructure.actions.inspect_host_network import InspectHostNetwork


class InspectHostNetworkFactory:
    def __init__(self, ip_a_runner: Any = None) -> None:
        self._ip_a_runner = ip_a_runner

    def get(self, ip: str) -> InspectHostNetwork:
        return InspectHostNetwork(ip, self._ip_a_runner)
