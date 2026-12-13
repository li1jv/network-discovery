from typing import Any

from infrastructure.actions.scan_neighbors import ScanNeighbors


class ScanNeighborsFactory:
    def __init__(self, runner: Any = None) -> None:
        self._runner = runner

    def get(self, ip: str, cidr: str) -> ScanNeighbors:
        return ScanNeighbors(ip, cidr, self._runner)
