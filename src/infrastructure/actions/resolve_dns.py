from typing import Any

import dns.resolver

from domain.observations.dns_observation import DnsObservation


def resolve_dns(domain: str, resolver: Any) -> DnsObservation:
    if resolver is None:
        resolver = dns.resolver.Resolver()
    answers = resolver.resolve(
        domain, "A"
    )  # A	Maps a domain to an IPv4 address	192.0.2.10

    addresses = tuple(answer.to_text() for answer in answers)

    return DnsObservation(domain=domain, addresses=addresses)
