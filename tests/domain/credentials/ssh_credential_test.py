from domain.credentials.ssh_credentials import SshCredentials


def test1():
    credential = SshCredentials(ip="127.0.0.1", login="login", password="password")
    assert credential.ip == "127.0.0.1"
    assert credential.login == "login"
    assert credential.password == "password"
