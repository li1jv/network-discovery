from dataclasses import dataclass, field

from .observation import Observation


@dataclass(kw_only=True)
class DiscoveredHost:
    ip_address: str
    hostname: str | None = None
    status: str | None = None


@dataclass(frozen=True, kw_only=True)
class NeighborsObservation(Observation):
    hosts: list[DiscoveredHost] = field(default_factory=list)
    cidr: str
