from domain.credentials.ssh_credentials import SshCredentials
from domain.credentials.ssh_credentials_repository import SshCredentialsRepository


def test_empty():
    repo = SshCredentialsRepository()
    assert repo.get("127.0.0.1") == None


def test_with_one_ip():
    repo = SshCredentialsRepository()
    credential = SshCredentials(ip="127.0.0.1", login="login", password="password")
    repo.add(credential)
    assert repo.get("127.0.0.1") == credential
    assert repo.get("192.0.0.1") == None
