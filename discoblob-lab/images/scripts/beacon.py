"""Balise de démonstration : garde une connexion TCP ouverte vers le faux C2 du lab.

Elle n'envoie qu'un battement de cœur texte et n'exécute rien de ce qu'elle reçoit.
Seul but : qu'une connexion sortante vers un port typique de C2 soit visible dans `ss`.
"""

import socket
import time

C2 = ("10.10.0.66", 4444)

while True:
    try:
        with socket.create_connection(C2, timeout=10) as s:
            s.settimeout(None)
            while True:
                s.sendall(b"beacon web01\n")
                time.sleep(30)
    except OSError:
        time.sleep(10)
