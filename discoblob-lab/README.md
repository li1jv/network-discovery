# Lab local DiscoBlob : premiers essais

Un petit réseau de conteneurs Debian, **isolé**, où chaque nœud est joignable en **SSH** pour y déposer
et lancer à la main l'agent (et le serveur) DiscoBlob. Le lab reproduit le scénario de démonstration :
un port non documenté, une balise vers un faux C2, un port vu au scan mais absent de la conf, un intrus,
et une machine attendue mais absente.

> ⚠️ **Rappel légal : n'utiliser ce lab qu'en environnement isolé.**
> - Le réseau `lab` est un réseau Docker **interne** : aucune route vers Internet, plages RFC 1918 uniquement.
>   Seul le bastion SSH est publié, et seulement sur `127.0.0.1` de votre machine.
> - Ne scannez que le périmètre du fichier d'autorisation (`config/authorization.lab.json` : `10.10.0.0/25`).
>   Scanner un système sans autorisation est une infraction (art. 323-1 et suivants du Code pénal).
> - Les « menaces » sont des **leurres inoffensifs** : faux telnet, faux C2 qui ne fait que recevoir,
>   faux démon Docker en lecture seule. Rien n'est exploité, rien ne se propage.

## Contenu de l'archive

```
discoblob-lab/
  docker-compose.yml          topologie, réseaux internes, IP et MAC fixes
  images/Dockerfile           images maison sur debian:trixie-slim, une cible par nœud
  images/scripts/             démarrage SSH, services de chaque nœud, leurres
  ssh_config                  accès SSH prêt à l'emploi (rebond par le bastion)
  config/reference.lab.json   référentiel attendu (CMDB du lab) à charger dans le serveur
  config/authorization.lab.json  autorisation de scan pour la sonde
  keys/                       votre clé SSH du lab (à générer, voir plus bas)
  docs/lab-partie-connue.drawio  schéma draw.io de la partie CONNUE du lab (ce que dit le référentiel)
```

Le schéma `docs/lab-partie-connue.drawio` (à ouvrir dans draw.io / diagrams.net) ne montre que ce qui est
documenté : les cinq actifs et les flux de `config/reference.lab.json`. L'intrus, le leurre, le port 8080 et le
bastion n'y figurent volontairement pas : c'est à DiscoBlob de les découvrir.

## Les nœuds

| Nœud | IP | SSH | Rôle dans le scénario | Référencé ? |
|---|---|---|---|---|
| `bastion` | 10.10.0.250, et `127.0.0.1:2222` sur l'hôte | oui | point d'entrée SSH unique | – |
| `srv` | 10.10.0.5 | oui | où déposer le **serveur** DiscoBlob | oui |
| `web01` | 10.10.0.10 | oui | sshd 22, nginx 443 ; **8080 non documenté** ; **connexion permanente vers 10.10.0.66:4444** (faux C2) ; session PostgreSQL vers db01 | oui |
| `db01` | 10.10.0.20 | oui | sshd 22, PostgreSQL 5432, Redis sur 127.0.0.1 ; **2375 visible au scan mais absent de la conf** (redirigé vers un leurre) | oui |
| `sonde01` | 10.10.0.200 | oui | où lancer l'agent en mode **sonde** (ARP + nmap) | oui |
| `files01` | 10.10.0.30 | – | **n'existe pas** : attendu, jamais observé | oui |
| `intrus` | 10.10.0.66 | non | faux telnet 23, faux C2 4444 ; à découvrir, pas à gérer | **non** |
| `leurre` | 172.30.20.3 (réseau privé de db01) | non | faux démon Docker derrière le DNAT de db01 | – |

Sur chaque nœud SSH : utilisateur **`lab`**, **sudo sans mot de passe**, connexion **par clé uniquement**.

### Python sur les nœuds

Python 3 n'est pas présent sur une Debian slim de base : il est **installé explicitement** dans chaque image, et le
build **échoue** si un import manque. Comme le lab n'a pas d'accès Internet, `pip install` est impossible une fois
lancé ; les bibliothèques de l'agent DiscoBlob sont donc installées depuis les paquets Debian :

| Nœuds | Python et bibliothèques fournis |
|---|---|
| tous les nœuds SSH | `python3` (3.13), `httpx`, `pydantic`, `psutil` : tout ce dont l'agent a besoin |
| `srv` | en plus `fastapi`, `uvicorn`, `networkx` (serveur), `openssl` et `curl` |
| `sonde01` | en plus `scapy`, `nmap`, `tcpdump` |

Outils réseau natifs utilisés par l'agent : `ip` et `ss` (iproute2) sur tous les nœuds, `iptables` sur db01.

## 1. Démarrer le lab

Prérequis : Linux (ou Docker Desktop), **Docker Engine ≥ 25**, **Docker Compose ≥ 2.24**, un client OpenSSH,
le port 2222 libre, et aucun réseau existant en `10.10.0.0/24`, `172.30.20.0/29` ou `172.30.21.0/29`.
Internet n'est nécessaire **que pendant le build** (image `debian:trixie-slim` et paquets Debian).

```bash
cd discoblob-lab
ssh-keygen -t ed25519 -N '' -C discoblob-lab -f keys/lab_ed25519   # clé SSH du lab, une seule fois
docker compose up -d --build                                      # quelques minutes la première fois
docker compose ps                                                 # tous les services « running »
```

## 2. Se connecter en SSH

Toujours depuis le dossier `discoblob-lab/`, avec le fichier `ssh_config` fourni (il gère le rebond par le bastion) :

```bash
ssh -F ssh_config web01            # idem : srv, db01, sonde01, bastion
```

Sans le fichier `ssh_config`, la commande équivalente est :

```bash
ssh -i keys/lab_ed25519 -J lab@127.0.0.1:2222 lab@10.10.0.10
```

Vérifier Python et les dépendances de l'agent sur tous les nœuds en une fois :

```bash
for n in srv web01 db01 sonde01; do
  ssh -F ssh_config $n 'echo "$(hostname): $(python3 --version)"; python3 -c "import httpx, pydantic, psutil; print(\"  dépendances agent OK\")"'
done
```

## 3. Déposer le serveur et l'agent

Le code est celui du dossier `netdisco-poc/` (on dépose seulement le paquet `netdisco/`, rien à installer).
Le code du POC n'a pas encore été renommé : le paquet Python s'appelle toujours `netdisco`, d'où les commandes
`python3 -m netdisco.agent` et `netdisco.server.app` ci-dessous.
Les exemples supposent que `netdisco-poc/` est à côté de `discoblob-lab/` ; adaptez le chemin sinon.

```bash
for n in srv web01 db01 sonde01; do
  scp -F ssh_config -rq ../netdisco-poc/netdisco $n:
done
```

### Serveur sur srv (HTTP, pour commencer)

```bash
ssh -F ssh_config srv
cd ~ && nohup python3 -m uvicorn netdisco.server.app:app --host 0.0.0.0 --port 8000 > server.log 2>&1 &
curl -s -X POST -H 'Content-Type: application/json' \
     -d @/opt/lab/config/reference.lab.json http://127.0.0.1:8000/api/v1/reference     # charger le référentiel
```

Voir le tableau de bord depuis votre machine, par un tunnel SSH via le bastion :

```bash
ssh -F ssh_config -N -L 8000:10.10.0.5:8000 bastion     # laisser tourner, puis ouvrir http://127.0.0.1:8000/
```

### Agent sur web01 et db01

```bash
ssh -F ssh_config web01
cd ~ && sudo python3 -m netdisco.agent once --out - | head -40             # relevé local, sans réseau
cd ~ && sudo python3 -m netdisco.agent once --server http://10.10.0.5:8000  # relevé envoyé au serveur
```

`sudo` permet à `ss -p` d'afficher les processus. Pour un agent permanent :
`sudo nohup python3 -m netdisco.agent daemon --server http://10.10.0.5:8000 --interval 120 > agent.log 2>&1 &`.

### Sonde sur sonde01

```bash
ssh -F ssh_config sonde01
cd ~ && sudo python3 -m netdisco.agent once --server http://10.10.0.5:8000 --mode self_explore \
    --passive 45 --iface eth0 \
    --active 10.10.0.0/25 --authorization /opt/lab/config/authorization.lab.json
```

L'autorisation utilise le profil nmap **`lab`** (liste de ports explicite incluant 2375, 4444 et 5432, absents du
top 100). Il faut donc la version de `netdisco-poc` qui contient ce profil (`netdisco/agent/collectors/probe.py`).
Toute cible hors de `10.10.0.0/25` est refusée, ce qui exclut la passerelle `10.10.0.254`, c'est-à-dire votre machine.
Si l'interface ne s'appelle pas `eth0`, la trouver avec `ip -br addr`.

## 4. Résultat attendu

Une fois le référentiel chargé, les deux agents et la sonde passés :

| Cible | Niveau | Pourquoi |
|---|---|---|
| web01, db01 et leurs services 22, 443, 5432 | 🟢 | doc + conf + scan alignés |
| flux web01 → db01:5432 | 🟢 | documenté et vu dans la conf |
| db01 6379 (Redis) | 🟢 | n'écoute que sur 127.0.0.1 |
| web01 8080 | 🟠 | conf + scan alignés, doc absente |
| hôte 10.10.0.66 | 🟠 | machine observée absente du référentiel |
| **db01 2375 (API Docker)** | 🔴 | vu au scan mais **absent de la conf locale** (DNAT vers le leurre) |
| **files01** | 🔴 | attendu, critique, jamais observé |
| **10.10.0.66 : 23 et 4444** | 🔴 | ports sensibles ou de backdoor, sans trace doc ni conf |
| **flux web01 → 10.10.0.66:4444** | 🔴 | flux non documenté vers un port de C2 |

Quelques lignes vertes en plus sont normales : le DNS interne de Docker écoute dans chaque conteneur sur
`127.0.0.11`, et l'agent le remonte comme des services locaux.

## 5. Aller plus loin : mTLS

Sur srv, générer la PKI de lab avec le script du POC (déposez aussi `scripts/`), en ajoutant l'IP du serveur :

```bash
scp -F ssh_config -rq ../netdisco-poc/scripts srv:
ssh -F ssh_config srv 'SERVER_SAN_EXTRA="IP:10.10.0.5" bash scripts/gen_certs.sh certs'
ssh -F ssh_config srv 'cd ~ && nohup python3 -m uvicorn netdisco.server.app:app --host 0.0.0.0 --port 8443 \
    --ssl-certfile certs/server.crt --ssl-keyfile certs/server.key --ssl-ca-certs certs/ca.crt --ssl-cert-reqs 2 \
    > server-tls.log 2>&1 &'
scp -F ssh_config srv:certs/{ca.crt,agent.crt,agent.key} /tmp/ && \
  for n in web01 db01 sonde01; do scp -F ssh_config -q /tmp/{ca.crt,agent.crt,agent.key} $n:; done
ssh -F ssh_config web01 'cd ~ && sudo python3 -m netdisco.agent once --server https://10.10.0.5:8443 \
    --cert agent.crt --key agent.key --ca ca.crt'
```

`SERVER_SAN_EXTRA` est pris en charge par la version actuelle de `netdisco-poc/scripts/gen_certs.sh` ; avec une version plus ancienne,
visez `https://localhost:8443` via un tunnel ou régénérez le certificat avec l'IP. Supprimez ensuite les copies dans `/tmp`.

## Arrêter et nettoyer

```bash
docker compose down            # arrête le lab (ce qui a été déposé sur les nœuds est perdu)
docker compose down --rmi local   # supprime aussi les images du lab
```

## Dépannage

- **`ERREUR : clé publique absente`** ou un service qui refuse de démarrer : la clé `keys/lab_ed25519.pub` n'existe
  pas. La générer (étape 1) puis `docker compose up -d`.
- **`Permission denied (publickey)`** : lancer `ssh` depuis le dossier `discoblob-lab/` (les chemins de `ssh_config`
  sont relatifs), et vérifier les droits : `chmod 600 keys/lab_ed25519`.
- **Avertissement de clé d'hôte** : les clés d'hôte changent à chaque recréation des conteneurs ; `ssh_config` ne les
  mémorise pas. Sans ce fichier, ajoutez `-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null`.
- **`Pool overlaps with other one on this address space`** : une plage du lab est déjà utilisée sur votre machine ;
  changez-la dans `docker-compose.yml`, `ssh_config` et les deux fichiers de `config/`.
- **Pas d'Internet sur les nœuds** : c'est voulu. Tout ce qui est nécessaire est dans les images.
