# syntax=docker/dockerfile:1
# Nœuds du lab DiscoBlob : images maison sur la base officielle debian:trixie-slim (seule image tierce).
# Une cible par nœud. Chaque nœud géré a : sshd, un utilisateur « lab » (sudo), Python 3 et les
# bibliothèques dont l'agent a besoin, installées depuis Debian, car le lab n'a PAS d'accès Internet
# (pas de pip possible une fois lancé).
#
#   cible     nœud              ajouté au socle
#   bastion   bastion           sshd seul (point d'entrée SSH depuis l'hôte)
#   srv       srv               FastAPI, Uvicorn, NetworkX, openssl, curl (pour le serveur DiscoBlob)
#   web01     web01             nginx, client PostgreSQL, openssl, curl
#   db01      db01              PostgreSQL, Redis, iptables, curl
#   sonde     sonde01           nmap, Scapy, tcpdump
#   leurre    intrus, leurre    Python 3 seul, pas de SSH (accessoires du scénario)

ARG DEBIAN_TAG=trixie-slim

# ------------------------------------------------------------------ accessoires (sans SSH)
FROM debian:${DEBIAN_TAG} AS leurre
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends python3 \
    && rm -rf /var/lib/apt/lists/* \
    && python3 --version
COPY scripts/fake_services.py scripts/docker_api_decoy.py /opt/lab/

# ------------------------------------------------------------------ socle d'un nœud SSH
FROM debian:${DEBIAN_TAG} AS ssh-node
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends \
        openssh-server sudo iproute2 procps iputils-ping ca-certificates \
        python3 python3-httpx python3-pydantic python3-psutil \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 1000 --shell /bin/bash lab \
    && usermod -p '*' lab \
    && echo 'lab ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/lab && chmod 440 /etc/sudoers.d/lab \
    && rm -f /etc/ssh/ssh_host_*
COPY scripts/sshd_lab.conf /etc/ssh/sshd_config.d/lab.conf
COPY --chmod=755 scripts/node-entrypoint.sh /usr/local/sbin/node-entrypoint
EXPOSE 22
ENTRYPOINT ["/usr/local/sbin/node-entrypoint"]

FROM ssh-node AS bastion
RUN echo "AllowTcpForwarding yes" > /etc/ssh/sshd_config.d/bastion.conf

FROM ssh-node AS srv
RUN apt-get update && apt-get install -y --no-install-recommends \
        python3-fastapi python3-uvicorn python3-networkx openssl curl \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -c "import fastapi, uvicorn, networkx, pydantic, httpx, psutil; print('srv: dépendances Python OK')"

FROM ssh-node AS web01
RUN apt-get update && apt-get install -y --no-install-recommends \
        nginx postgresql-client openssl curl \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -c "import httpx, pydantic, psutil; print('web01: dépendances agent OK')"
COPY --chmod=755 scripts/role-web01.sh /opt/lab/role.sh
COPY scripts/beacon.py scripts/web01-nginx.conf /opt/lab/

FROM ssh-node AS db01
RUN apt-get update && apt-get install -y --no-install-recommends \
        postgresql redis-server iptables curl \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -c "import httpx, pydantic, psutil; print('db01: dépendances agent OK')"
COPY --chmod=755 scripts/role-db01.sh /opt/lab/role.sh

FROM ssh-node AS sonde
RUN apt-get update && apt-get install -y --no-install-recommends \
        nmap tcpdump python3-scapy \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -c "import httpx, pydantic, psutil, scapy; print('sonde: dépendances agent + scapy OK')"
