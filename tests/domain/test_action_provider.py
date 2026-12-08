from networkx import MultiDiGraph

from domain.acion_provider import ActionProvider
from domain.credentials.ssh_credentials_repository import SshCredentialsRepository


def test_empty():
    graph = MultiDiGraph()
    credentials_repository = SshCredentialsRepository()
    action_provider = ActionProvider(credentials_repository)
    action_provider.update(graph)
    output = action_provider.get()
    assert output == []
