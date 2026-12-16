#!/bin/bash
# web01 : frontal web.
#   documenté : 22 (sshd), 443 (nginx), flux vers db01:5432
#   écart     : 8080 (appli non documentée), connexion sortante vers le faux C2 10.10.0.66:4444
set -euo pipefail

mkdir -p /etc/nginx/lab /srv/www /srv/app
openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=web01" \
    -keyout /etc/nginx/lab/web.key -out /etc/nginx/lab/web.crt 2>/dev/null
echo "<h1>web01 - frontal du lab DiscoBlob</h1>" > /srv/www/index.html
cp /opt/lab/web01-nginx.conf /etc/nginx/sites-enabled/default
nginx

echo "<h1>appli interne non documentee</h1>" > /srv/app/index.html
nohup python3 -m http.server 8080 --directory /srv/app >/dev/null 2>&1 &

# Session PostgreSQL longue vers db01 (flux documenté), reconnectée si elle tombe.
nohup bash -c 'while true; do
    PGPASSWORD=lab psql "host=10.10.0.20 user=app dbname=app connect_timeout=5" -c "select pg_sleep(86400)" >/dev/null 2>&1
    sleep 5
done' >/dev/null 2>&1 &

# Balise inoffensive vers le faux C2 interne.
nohup python3 /opt/lab/beacon.py >/dev/null 2>&1 &
