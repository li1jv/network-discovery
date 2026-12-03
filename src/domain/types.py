from enum import StrEnum


class NodeType(StrEnum):
    DOMAIN = "domain"
    IP_ADDRESS = "ip_address"
    NETWORK_INTERFACE = "network_interface"
    HOST = "host"
    NETWORK = "network"
    SERVICE = "service"


class RelationshipType(StrEnum):
    RESOLVES_TO = "resolves_to"
    HAS_INTERFACE = "has_interface"
    HAS_ADDRESS = "has_address"
    BELONGS_TO = "belongs_to"
    EXPOSES = "exposes"
