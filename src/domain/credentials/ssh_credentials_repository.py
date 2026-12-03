from domain.credentials.ssh_credentials import SshCredentials


class SshCredentialsRepository:
    def __init__(self) -> None:
        self._credentials: dict[str, SshCredentials] = {}

    def add(self, credential: SshCredentials) -> None:
        # Attention : le repo ne gère pas le cas ou on a différents crédentials pour la même ip
        self._credentials[credential.ip] = credential

    def get(self, ip: str) -> SshCredentials | None:
        return self._credentials.get(ip)
