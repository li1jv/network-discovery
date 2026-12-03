from dataclasses import dataclass, field

from domain.observations.observation import Observation


@dataclass(frozen=True)
class OpenPort:
    number: int | None = None
    protocol: str | None = None
    service: str | None = None
    product: str | None = None
    version: str | None = None
    state: str | None = None


@dataclass(frozen=True, kw_only=True)
class PortsObservation(Observation):
    address: str
    ports: list[OpenPort] = field(default_factory=list)
