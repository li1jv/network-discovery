#!/bin/bash
# db01 : base PostgreSQL.
#   documenté : 22 (sshd), 5432 (PostgreSQL)
#   local     : 6379 (Redis sur 127.0.0.1)
#   écart     : 2375 (leurre d'API Docker) visible au scan mais ABSENT de la conf locale :
#               le port est redirigé (DNAT) vers le conteneur « leurre » sur un réseau privé,
#               aucun processus de db01 n'écoute dessus, donc `ss` ne le montre pas.
set -euo pipefail

redis-server --bind 127.0.0.1 --port 6379 --protected-mode yes --daemonize yes >/dev/null

PGVER="$(ls /etc/postgresql | sort -n | tail -1)"
PGCONF="/etc/postgresql/$PGVER/main"
grep -q "^listen_addresses = '\*'" "$PGCONF/postgresql.conf" || echo "listen_addresses = '*'" >> "$PGCONF/postgresql.conf"
grep -q "10.10.0.10/32" "$PGCONF/pg_hba.conf" || echo "host app app 10.10.0.10/32 scram-sha-256" >> "$PGCONF/pg_hba.conf"
pg_ctlcluster "$PGVER" main start
su postgres -c "psql -qtc \"select 1 from pg_roles where rolname='app'\" | grep -q 1 || psql -qc \"create role app login password 'lab'\""
su postgres -c "psql -qtc \"select 1 from pg_database where datname='app'\" | grep -q 1 || createdb -O app app"

iface_of() { ip -o -4 addr show | awk -v ip="$1" '{split($4, a, "/"); if (a[1] == ip) print $2}'; }
LAB_IF="$(iface_of 10.10.0.20)"
BACK_IF="$(iface_of 172.30.20.2)"
iptables -t nat -C PREROUTING -i "$LAB_IF" -p tcp --dport 2375 -j DNAT --to-destination 172.30.20.3:2375 2>/dev/null \
  || iptables -t nat -A PREROUTING -i "$LAB_IF" -p tcp --dport 2375 -j DNAT --to-destination 172.30.20.3:2375
iptables -t nat -C POSTROUTING -o "$BACK_IF" -p tcp -d 172.30.20.3 --dport 2375 -j MASQUERADE 2>/dev/null \
  || iptables -t nat -A POSTROUTING -o "$BACK_IF" -p tcp -d 172.30.20.3 --dport 2375 -j MASQUERADE
