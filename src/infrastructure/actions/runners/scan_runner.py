import paramiko

from domain.credentials.ssh_credentials_repository import SshCredentialsRepository


class ScanRunner:
    def __init__(self, credentials_repository: SshCredentialsRepository):
        self._credentials_repository: SshCredentialsRepository = credentials_repository

    def scan(self, ip: str, cidr: str) -> str:
        credentials = self._credentials_repository.get(ip)
        if credentials is None:
            raise ValueError("No credentials for ip " + ip)
        login = credentials.login
        password = credentials.password
        with paramiko.SSHClient() as client:
            client.load_system_host_keys()

            client.connect(
                hostname=ip,
                username=login,
                password=password,
                timeout=10,
                look_for_keys=False,
                allow_agent=False,
            )

            command = "nmap -sn -oX - " + cidr

            _, stdout, stderr = client.exec_command(command)

            output = stdout.read().decode("utf-8")
            error = stderr.read().decode("utf-8")
            exit_code = stdout.channel.recv_exit_status()

            if exit_code != 0:
                raise RuntimeError(error)

            return output
