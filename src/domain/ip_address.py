# domain/value_objects/ip_address.py

from dataclasses import dataclass
from ipaddress import IPv4Address, IPv6Address, ip_address


@dataclass(frozen=True)
class IPAddress:
    value: IPv4Address | IPv6Address

    @classmethod
    def from_string(cls, address: str) -> "IPAddress":
        return cls(ip_address(address))

    @property
    def is_public(self) -> bool:
        return self.value.is_global

    @property
    def is_private(self) -> bool:
        return self.value.is_private
