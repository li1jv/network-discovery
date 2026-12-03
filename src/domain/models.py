from dataclasses import dataclass, field
from typing import Any
from uuid import UUID, uuid4

from domain.types import NodeType, RelationshipType


@dataclass
class Node:
    type: NodeType
    attributes: dict[str, Any] = field(default_factory=dict)
    id: UUID = field(default_factory=uuid4)


@dataclass
class Edge:
    source_id: UUID
    target_id: UUID
    type: RelationshipType
    attributes: dict[str, Any] = field(default_factory=dict)
    id: UUID = field(default_factory=uuid4)
