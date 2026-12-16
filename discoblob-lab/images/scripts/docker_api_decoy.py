"""Leurre d'API Docker (lecture seule) pour le lab DiscoBlob.

Répond comme un démon Docker exposé sans TLS sur 2375 (assez pour que nmap -sV le reconnaisse),
mais n'expose aucune action : toute requête autre que GET reçoit 403.
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer

VERSION = {"Version": "24.0.7", "ApiVersion": "1.43", "Os": "linux", "Arch": "amd64",
           "KernelVersion": "6.1.0-lab", "Components": [{"Name": "Engine", "Version": "24.0.7"}]}


class Handler(BaseHTTPRequestHandler):
    server_version = "Docker/24.0.7 (linux)"
    sys_version = ""

    def _json(self, code: int, body: object) -> None:
        raw = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Api-Version", "1.43")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:  # noqa: N802
        path = self.path.split("?")[0].rstrip("/")
        if path.endswith("/version"):
            self._json(200, VERSION)
        elif path.endswith("/_ping"):
            self._json(200, "OK")
        elif path.endswith("/containers/json"):
            self._json(200, [])
        else:
            self._json(404, {"message": "page not found"})

    def do_POST(self) -> None:  # noqa: N802
        self._json(403, {"message": "lab decoy: read-only"})

    do_PUT = do_DELETE = do_POST

    def log_message(self, *_: object) -> None:
        pass


HTTPServer(("0.0.0.0", 2375), Handler).serve_forever()
