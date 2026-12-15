from typing import Any

import dns.resolver

from domain.observations.dns_observation import DnsObservation


class ResolveDns:
    def __init__(self, domain: str, resolver: Any | None = None):
        if resolver is None:
            self._resolver = dns.resolver.Resolver()
        else:
            self._resolver = resolver
        self._domain = domain

    def __str__(self) -> str:
        return "resolve_dns " + self._domain

    def run(self) -> DnsObservation:
        answers = self._resolver.resolve(
            self._domain, "A"
        )  # A	Maps a domain to an IPv4 address	192.0.2.10

        addresses = tuple(answer.to_text() for answer in answers)

        return DnsObservation(
            command=self.__str__(),
            output=str(answers),
            domain=self._domain,
            addresses=addresses,
        )
