from dataclasses import dataclass

from domain.observations.observation import Observation


@dataclass(frozen=True, kw_only=True)
class DnsObservation(Observation):
    domain: str
    addresses: tuple[str, ...]
