from networkx import MultiDiGraph

from domain.acion_provider import action_provider
from domain.credentials.ssh_credentials_repository import SshCredentialsRepository


def test_empty():
    graph = MultiDiGraph()
    ssh_repository = SshCredentialsRepository()

    output = action_provider(graph, ssh_repository)

    assert output == []
