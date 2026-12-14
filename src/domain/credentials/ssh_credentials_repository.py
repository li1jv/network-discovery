import paramiko

from domain.credentials.ssh_credentials import SshCredentials


class SshCredentialsRepository:
    def __init__(self) -> None:
        self._credentials: dict[str, SshCredentials] = {}

    def add(self, credential: SshCredentials) -> None:
        # Attention : le repo ne gère pas le cas ou on a différents crédentials pour la même ip
        self._credentials[credential.ip] = credential

    def get(self, ip: str) -> SshCredentials | None:
        return self._credentials.get(ip)

    def connect_with_rebound(
        self, host_ip: str, target_ip: str, target_login: str, target_password: str
    ) -> None:
        credentials = self.get(host_ip)
        if credentials is None:
            raise ValueError("No credentials for ip " + host_ip)
        host_login = credentials.login
        host_password = credentials.password
        with paramiko.SSHClient() as client:
            client.load_system_host_keys()

            client.connect(
                hostname=host_ip,
                username=host_login,
                password=host_password,
                timeout=10,
                look_for_keys=False,
                allow_agent=False,
            )

            transport = client.get_transport()
            if transport is None:
                raise ConnectionError("Nope. Cant do dat")

            channel = transport.open_channel(
                "direct-tcpip", dest_addr=(target_ip, 22), src_addr=("127.0.0.1", 0)
            )

            client2 = paramiko.SSHClient()
            client2.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            client2.load_system_host_keys()
            client2.connect(
                hostname=target_ip,
                username=target_login,
                password=target_password,
                timeout=10,
                look_for_keys=False,
                allow_agent=False,
                sock=channel,
            )

            command = "id"

            _, stdout, _ = client2.exec_command(command)

            output = stdout.read().decode("utf-8")
            exit_code = stdout.channel.recv_exit_status()

            if exit_code != 0:
                print("connection attempt failed")
                return

            print("connection success connected as " + output)
