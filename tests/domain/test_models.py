from domain.models import Edge, Node
from domain.observations import Observation
from domain.types import NodeType, RelationshipType


def test_nodes_receive_distinct_stable_ids():
    first = Node(type=NodeType.IP_ADDRESS)
    second = Node(type=NodeType.IP_ADDRESS)

    assert first.id != second.id

    original_id = first.id
    first.attributes["address"] = "192.0.2.10"

    assert first.id == original_id


def test_edge_references_nodes_by_id():
    source = Node(type=NodeType.DOMAIN)
    target = Node(type=NodeType.IP_ADDRESS)

    edge = Edge(
        source_id=source.id,
        target_id=target.id,
        type=RelationshipType.RESOLVES_TO,
    )

    assert edge.source_id == source.id
    assert edge.target_id == target.id


def test_observations_receive_distinct_ids():
    first = Observation(command="command", output="output")
    second = Observation(command="command", output="output")

    assert first.id != second.id
    assert first.observed_at.tzinfo is not None
