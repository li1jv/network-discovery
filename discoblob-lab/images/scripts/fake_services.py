"""Hôte intrus du lab (10.10.0.66) : faux telnet sur 23 et faux C2 sur 4444.

Les deux services sont des leurres : le telnet affiche une invite et ferme, le « C2 »
accepte les connexions et jette ce qu'il reçoit. Aucune commande n'est jamais envoyée.
"""

import socket
import threading


def telnet(conn: socket.socket) -> None:
    with conn:
        conn.settimeout(15)
        try:
            conn.sendall(b"\r\nDebian GNU/Linux 9 intrus\r\n\r\nintrus login: ")
            conn.recv(256)
            conn.sendall(b"\r\nLogin incorrect\r\n")
        except OSError:
            pass


def c2(conn: socket.socket) -> None:
    with conn:
        try:
            while conn.recv(1024):
                pass
        except OSError:
            pass


def serve(port: int, handler) -> None:  # noqa: ANN001
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", port))
    srv.listen(16)
    while True:
        conn, _ = srv.accept()
        threading.Thread(target=handler, args=(conn,), daemon=True).start()


threading.Thread(target=serve, args=(23, telnet), daemon=True).start()
serve(4444, c2)
