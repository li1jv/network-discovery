Le réseau est décrit par les nodes suivants 
DOMAIN, IP, NETWORK, NETWORK_INTERFACE, SERVER, SERVICE_INSTANCE, SERVICE_TYPE, NETWORK_ENDPOINT, APPLICATION, DATABASE, 

Ainsi que les edges suivants :
RESOLVES_TO, HAS_SUBDOMAIN, BELONGS_TO, HAS_INTERFACE, HAS_ADDRESS, INSTANCE_OF, LISTENS_ON, EXPOSED_ON, BOUND_TO, IMPLEMENTS, SERVES, DEPLOYED_ON, USES, EXPOSES, HANDLED_BY, IS_A, SUBTYPE_OF, HOSTS

# On va créer un DSL (Domain Specific Language )  permettant l'exploration du réseau. Un ensemble de commands minimal est  :

resolve_dns app.fr
scan_ports ip_publique
fingerprint_web_application endpoint_1
inspect_host_network host 
discover_hosts 10.0.0.0/24

# On veut dans un premier temps implémenter les users stories suivantes :
## User story 1 : je peux créer le noeud correspondant à un domain

```
I have : DOMAIN : 'app.fr'
Create node :
DOMAIN : 'app.fr'
```

## User story 2 : je peux scanner un domaine, et les IPs résultantes sont intégrées dans le réseau de connaissance

```
resolve_dns app.fr
Create node :
IP : ip_publique
Create vertex :
DOMAIN app.fr RESOLVES TO IP ip_publique
```

## User story 3 : je peux scanner une IP, et les enpoints obtenus sont intégrés dans le Knowledge Graph

```
scan_ports ip_publique
Create node :
ENDPOINT endpoint_1 (port 80, protocol tcp, ip ip_publique)
SERVICE_INSTANCE web_server
Create vertex :
SERVICE_INSTANCE web_server EXPOSED_ON endpoint_1 
# TODO : link to IP ?
```

## User story 4 : je peux fingerprint une application web.

```
fingerprint_web_application endpoint_1
Create node :
APPLICATION_INSTANCE app
APPLICATION_TYPE wordpress
Create vertex :
APPLICATION_INSTANCE app INSTANCE_OF wordpress
```

# User story 5 : Supposant que j'ai un accès console à un host, je peux en inspecter le voisinage réseau

# assume we have local access to the host of wordpress
# and confirmed it indeed is the host

Create Node
HOST host

# we can then do the two following actions :
inspect_host_network host 
Create Node
NETWORK 10.0.0.0/24
INTERFACE eth0
INTERFACE eth1
IP 10.0.0.1
HOST host CONNECTED_TONETWORK 10.0.0.0/24
HOST host HAS_INTERFACE INTERFACE eth0
HOST host HAS_INTERFACE INTERFACE eth1
INTERFACE eth0 HAS_ADDRESS IP 10.0.0.1
INTERFACE eth1 HAS_ADDRESS IP ip_publique

## User story 6 : Supposant que j'ai un accès console à un host, je peux en découvrir le voisinage réseau


discover_hosts 10.0.0.0/24
Create nodes
IP 10.0.0.2

# Knowledge Update must be idempotent
# New observation should add observation to existing vertex, not replace it.
# implement a centralized identity policy per NodeType, and make update_node the only normal way to resolve or create graph entities
