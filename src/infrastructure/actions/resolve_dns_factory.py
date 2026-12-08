from typing import Any

from infrastructure.actions.resolve_dns import ResolveDns


class ResolveDnsFactory:
    def __init__(self, resolver: Any | None = None):
        self._resolver = resolver

    def get(self, domain: str) -> ResolveDns:
        return ResolveDns(domain, self._resolver)
