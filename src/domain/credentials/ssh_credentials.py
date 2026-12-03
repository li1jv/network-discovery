from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class SshCredentials:
    ip: str
    login: str
    password: str
