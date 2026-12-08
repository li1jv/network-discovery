# Network Discovery

## Présentation

Network Discovery est un **projet d'école réalisé dans le cadre d'un Mastère en Cybersécurité**.

L'objectif est de concevoir un outil d'exploration progressive d'un réseau informatique, reposant sur la construction et l'enrichissement d'un graphe de connaissances (*Knowledge Graph*).

L'outil vise à centraliser les informations collectées lors d'une phase de reconnaissance, à identifier les relations entre les composants d'un système d'information et à déterminer les actions d'exploration possibles en fonction des connaissances et des accès disponibles.

Ce projet constitue une preuve de concept (PoC) à vocation pédagogique et expérimentale.

## Objectifs

- Modéliser un système d'information sous forme de graphe.
- Collecter et structurer les observations issues des outils de reconnaissance réseau.
- Enrichir progressivement les connaissances disponibles.
- Déterminer dynamiquement les actions réalisables.
- Prendre en compte les points d'accès disponibles, notamment via SSH.
- Faciliter, à terme, l'automatisation de l'exploration réseau.

## Modèle de connaissances

Le réseau est représenté par un graphe orienté permettant de modéliser les entités d'un système d'information ainsi que leurs relations.

### Types de nœuds

| Type | Description |
|---|---|
| `DOMAIN` | Nom de domaine |
| `IP` | Adresse IP |
| `NETWORK` | Sous-réseau |
| `NETWORK_INTERFACE` | Interface réseau |
| `SERVER` | Serveur ou machine |
| `SERVICE_INSTANCE` | Instance d'un service |
| `SERVICE_TYPE` | Type de service |
| `NETWORK_ENDPOINT` | Point d'accès réseau |
| `APPLICATION` | Application |
| `DATABASE` | Base de données |

### Types de relations

Les relations envisagées sont :

- Réseau : `RESOLVES_TO`, `HAS_SUBDOMAIN`, `BELONGS_TO`, `HAS_INTERFACE`, `HAS_ADDRESS`.
- Services : `INSTANCE_OF`, `LISTENS_ON`, `EXPOSED_ON`, `BOUND_TO`, `IMPLEMENTS`, `SERVES`.
- Architecture applicative : `DEPLOYED_ON`, `USES`, `EXPOSES`, `HANDLED_BY`, `HOSTS`.
- Classification : `IS_A`, `SUBTYPE_OF`.

La modélisation réseau s'inspire notamment des RFC 8345, 8346 et 8944.

## Exploration du réseau

Le projet prévoit la définition d'un DSL (*Domain Specific Language*) permettant de formaliser les actions élémentaires d'exploration.

| Commande | Description |
|---|---|
| `resolve_dns app.fr` | Résolution DNS |
| `scan_ports ip_publique` | Découverte des ports et services |
| `inspect_host_network host` | Inspection de la configuration réseau de host |
| `discover_hosts host CIDR` | Découverte des machines du sous-réseau CIDR depuis host |

Chaque action produit une observation susceptible d'enrichir le graphe de connaissances.

Certaines actions nécessitent des préconditions, telles que la connaissance d'un sous-réseau ou la disponibilité d'un accès SSH à une machine.

## Architecture logicielle

L'architecture distingue les mécanismes de collecte des informations de leur interprétation et de leur intégration dans le graphe.

Le fonctionnement repose sur le cycle suivant :

**Knowledge Graph → Actions possibles → Exécution → Observations → Enrichissement du Knowledge Graph**

Les principaux composants sont :

- **Actions** : exécution des opérations de reconnaissance.
- **Observations** : représentation structurée des résultats collectés.
- **Observation Handlers** : transformation des observations en nœuds et relations.
- **ActionProvider** : détermination des actions possibles à partir de l'état du graphe.
- **Action Factories** : instanciation des actions et injection de leurs dépendances.
- **SshCredentialsRepository** : gestion des informations d'accès aux machines.

La séparation entre les actions, les observations et leur traitement permet notamment de tester les mécanismes d'exploration indépendamment des outils réseau sous-jacents.

## Technologies

| Technologie | Utilisation |
|---|---|
| Python | Développement |
| NetworkX | Gestion du graphe de connaissances (`MultiDiGraph`) |
| PyVis | Visualisation interactive du graphe |
| Nmap | Découverte réseau et identification des services |
| dnspython | Résolution DNS |
| SSH | Accès aux points d'exécution distants |
| pytest | Tests unitaires |
| Ruff / mypy | Qualité du code et vérification du typage |

## État d'avancement

Le projet est en cours de développement.

Les premiers travaux portent sur la résolution DNS, la découverte réseau, l'inspection des interfaces, le scan de ports, la gestion des accès SSH et la détermination dynamique des actions possibles.

Les prochaines étapes concernent notamment :

- La formalisation complète du DSL.
- L'exécution des actions depuis des points d'accès distants.
- La centralisation des politiques d'identification des entités.
- La persistance et l'historisation des actions et observations.
- L'identification des applications et des services.
- L'automatisation progressive de l'exploration réseau.

## Cadre d'utilisation

Ce projet est développé exclusivement dans un cadre académique, pédagogique et expérimental.
