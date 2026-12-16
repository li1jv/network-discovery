#!/bin/bash
# Démarrage d'un nœud SSH du lab : clé publique, clés d'hôte, services du rôle, puis sshd au premier plan.
set -euo pipefail

if [ ! -s /run/lab/authorized_keys ]; then
    echo "ERREUR : clé publique absente. Lancer d'abord : ssh-keygen -t ed25519 -N '' -f keys/lab_ed25519" >&2
    exit 1
fi
install -d -m 700 -o lab -g lab /home/lab/.ssh
install -m 600 -o lab -g lab /run/lab/authorized_keys /home/lab/.ssh/authorized_keys

ssh-keygen -A >/dev/null          # clés d'hôte propres à chaque conteneur
mkdir -p /run/sshd

if [ -x /opt/lab/role.sh ]; then
    /opt/lab/role.sh
fi

exec /usr/sbin/sshd -D -e
