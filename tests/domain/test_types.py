from domain.types import NodeType, RelationshipType


def test_node_type_values():
    assert NodeType.DOMAIN == "domain"
    assert NodeType.IP_ADDRESS == "ip_address"


def test_relationship_type_values():
    assert RelationshipType.RESOLVES_TO == "resolves_to"
    assert RelationshipType.EXPOSES == "exposes"
