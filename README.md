# SmartHome IoT

## 1. Présentation du projet

SmartHome est un projet IoT qui permet de simuler, surveiller et contrôler les appareils connectés d'une maison intelligente à travers une interface centralisée.

Les équipements communiquent à l'aide du protocole MQTT. Les messages sont reçus et traités par un MQTT Gateway, puis transmis à la plateforme pour leur stockage et leur consultation. Une interface Node-RED permet de visualiser les états des appareils et d'envoyer certaines commandes.

Le déploiement des différents services est organisé avec Docker Compose.

## 2. Objectifs

- Simuler des appareils IoT.
- Collecter les données des capteurs.
- Contrôler certains appareils à distance.
- Centraliser les informations dans un tableau de bord.
- Sécuriser les échanges MQTT par authentification et contrôle d'accès.
- Traiter et normaliser les messages au niveau du Gateway.
- Stocker les données et permettre leur consultation via une API.
- Faciliter le déploiement avec Docker Compose.

## 3. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Simulation des appareils et développement du Gateway et des composants de la plateforme |
| MQTT | Communication entre les composants IoT |
| Eclipse Mosquitto | Broker MQTT |
| Paho-MQTT | Communication MQTT depuis Python |
| Node-RED | Réception des messages et transmission de commandes |
| Node-RED Dashboard 2.0 | Interface de visualisation et de contrôle |
| SQLite | Stockage des données des équipements |
| FastAPI | Exposition des données à travers une API REST |
| Grafana | Visualisation et monitoring des données IoT depuis SQLite |
| Docker | Conteneurisation des services |
| Docker Compose | Orchestration des services |
| Git et GitHub | Gestion des versions et partage du code |

## 4. Architecture du système

```mermaid
flowchart LR
    A[Lampe] <--> B[Broker MQTT Mosquitto]
    C[Thermostat] <--> B
    D[Porte] <--> B
    E[Capteur de mouvement] <--> B
    B <--> F[MQTT Gateway]
    F <--> G[Node-RED]
    G <--> H[Dashboard 2.0]
    F --> I[Platform]
    I --> J[(SQLite)]
    J --> K[API FastAPI]
    J --> L[Grafana]
```

Les équipements publient leurs états et événements sur le broker MQTT. Le Gateway reçoit les messages, les valide, applique les traitements prévus et publie les données normalisées. La plateforme assure leur traitement et leur stockage dans SQLite. L'API permet de consulter les données enregistrées. Node-RED communique avec le broker pour la visualisation et le contrôle des équipements.

## 5. Appareils connectés

| Appareil | Fonctionnalité principale |
|---|---|
| Lampe (`lamp_01`) | État ON/OFF et commande à distance |
| Thermostat (`thermostat_01`) | Mesure de température et réglage de la température souhaitée |
| Porte (`door_01`) | Détection de l'ouverture et de la fermeture |
| Capteur de mouvement (`motion_01`) | Détection de mouvement |

## 6. Prérequis

- Docker Desktop avec Docker Compose.
- Git.
- Un navigateur web.

## 7. Installation et lancement

### 7.1. Récupérer le projet

```bash
git clone https://github.com/IsmailFannakh/SmartHome.git
cd SmartHome
```

### 7.2. Préparer la configuration

Si le fichier `.env.example` est présent, créer le fichier local `.env` :

```powershell
Copy-Item .env.example .env
```

Compléter les variables nécessaires en respectant les noms d'utilisateurs et les paramètres définis dans la configuration MQTT du projet. Les identifiants doivent correspondre aux comptes déclarés dans le fichier ACL et à la configuration des services.

Le fichier `.env` contient des informations de configuration sensibles : il ne doit pas être publié sur GitHub ni transmis avec les livrables. Utiliser uniquement les fichiers d'exemple sans secrets pour documenter la configuration.

### 7.3. Démarrer les services

Depuis le dossier principal du projet :

```bash
docker compose up -d --build
```

### 7.4. Vérifier les conteneurs

```bash
docker compose ps
```

Pour consulter les journaux :

```bash
docker compose logs
```

Pour consulter les journaux du Gateway :

```bash
docker compose logs gateway
```

Pour consulter les journaux de Node-RED :

```bash
docker compose logs node-red
```

## 8. Accès aux interfaces et à l'API

| Service | Adresse |
|---|---|
| Éditeur Node-RED | http://localhost:1881/ |
| Dashboard SmartHome | http://localhost:1881/dashboard/ |
| API FastAPI | http://localhost:8000/ |
| Documentation interactive de l'API | http://localhost:8000/docs |
| Grafana - Monitoring | http://localhost:3000 |
| Broker MQTT | `localhost:1883` |

Les ports indiqués correspondent à la configuration Docker Compose utilisée pour les tests d'intégration.

## 9. Communication MQTT

La communication repose sur le modèle Publish/Subscribe. Les équipements publient leurs états et événements sur des topics dédiés. Les composants abonnés reçoivent les messages correspondants à leurs besoins.

Exemples de topics utilisés :

| Topic | Description |
|---|---|
| `home/chambre/lamp/state` | État de la lampe |
| `home/chambre/lamp/cmd` | Commande de la lampe |
| `home/chambre/thermostat/state` | État du thermostat |
| `home/chambre/thermostat/cmd` | Commande ou réglage du thermostat |
| `home/chambre/door/state` | État de la porte |
| `home/chambre/door/event` | Événements de la porte |
| `home/chambre/motion/state` | État du détecteur de mouvement |
| `home/chambre/motion/event` | Événements du détecteur de mouvement |
| `home/gateway/normalized` | Messages normalisés publiés par le Gateway |
| `home/gateway/command` | Commandes reçues par le Gateway |

Le projet utilise notamment QoS 1 pour des échanges nécessitant une livraison au moins une fois. Retain est utilisé pour conserver certains états publiés.

## 10. Gateway et traitement des données

Le MQTT Gateway, développé en Python avec Paho-MQTT, assure les fonctions suivantes :

- Connexion au broker et abonnement aux topics des équipements.
- Validation des messages reçus.
- Normalisation des données dans une structure commune.
- Publication des données normalisées.
- Relais des commandes vers les équipements concernés.
- Gestion des erreurs et reconnexion au broker.

Un traitement Edge Processing est appliqué aux données du thermostat : moyenne mobile, filtrage de valeurs aberrantes et filtrage de changements non significatifs.

Un mécanisme Device Shadow est également utilisé pour la lampe et la porte afin de suivre l'état souhaité et l'état réel.

## 11. Sécurité MQTT

La configuration MQTT utilise l'authentification des clients et des règles ACL (Access Control List) pour limiter les droits de lecture et d'écriture sur les topics.

L'accès anonyme est désactivé. Les comptes MQTT sont séparés selon les composants, par exemple pour les équipements, le Gateway et Node-RED.

Les fichiers contenant des mots de passe ou des identifiants locaux, notamment `.env` et les fichiers de credentials Node-RED, ne doivent pas être partagés dans les livrables. Le fichier ACL et les fichiers de configuration non sensibles peuvent être fournis avec le code selon les consignes du projet.

## 12. Base de données et API

Les données reçues par la plateforme sont enregistrées dans une base SQLite. L'API FastAPI permet notamment de consulter les données récentes, l'historique d'un équipement et les statistiques de la porte.

| Méthode | Endpoint | Description |
|---|---|---|
| GET | `/` | Vérifier que l'API fonctionne |
| GET | `/devices/latest` | Consulter les dernières données reçues |
| GET | `/devices/{device_id}/history` | Consulter l'historique d'un équipement |
| GET | `/devices/door_01/statistics` | Consulter les statistiques de la porte |

La documentation interactive de l'API est accessible à l'adresse `http://localhost:8000/docs` lorsque le service API est démarré.

## 13. Dashboard

Le Dashboard Node-RED Dashboard 2.0 permet de visualiser les informations des équipements et d'effectuer certaines commandes.

Les éléments testés comprennent notamment :

- Affichage de la température.
- Affichage de l'état de la lampe.
- Commande ON/OFF de la lampe.
- Réglage de la température souhaitée.
- Affichage de l'état de la porte.
- Affichage des informations du détecteur de mouvement.

Les scénarios d'automatisation de présence et d'absence ont été développés et testés pendant le projet. Ils sont désactivés dans la configuration utilisée lors des dernières vérifications.

### Monitoring avec Grafana

Grafana complète le Dashboard Node-RED avec des tableaux de bord dédiés au suivi et à l'analyse des données enregistrées dans SQLite. La base de données est montée dans le conteneur Grafana en lecture seule.

Trois dashboards sont disponibles :
- **Temperature Evolution** : évolution de la température dans le temps.
- **Current Temperature** : consultation de la température actuelle.
- **Messages per Device** : répartition des messages par appareil.

Les dashboards et la source de données SQLite sont configurés par provisioning à partir des fichiers du dossier `grafana/`.

Pour accéder à Grafana après le démarrage des services Docker Compose, ouvrir : `http://localhost:3000`.

## 14. Tests réalisés

Les tests d'intégration ont notamment porté sur :

- La connexion des équipements au broker MQTT.
- La réception et la normalisation des messages par le Gateway.
- Le filtrage Edge Processing.
- L'authentification MQTT et les permissions ACL.
- Le relais des commandes et le Device Shadow.
- La reconnexion du Gateway après une interruption du broker.
- Le contrôle de la lampe et le réglage du thermostat depuis le Dashboard.
- L'enregistrement des données dans SQLite et leur consultation via l'API.

La consultation de `/devices/latest` a confirmé la présence des quatre équipements : `lamp_01`, `thermostat_01`, `motion_01` et `door_01`.

## 15. Répartition des responsabilités

| Membre | Nom | Responsabilités principales |
|---|---|---|
| A | Ismail | Simulation des appareils IoT |
| B | Ikhlasse | Communication MQTT, Gateway, Edge Processing et Device Shadow |
| C | Riame | Plateforme, règles de traitement et base de données / API |
| D | Nouhaila | Dashboard, intégration Docker, sécurité et documentation / tests |

## 16. Perspectives d'amélioration

- Sécurisation des communications avec TLS.
- Mise en place d'une authentification des utilisateurs du Dashboard.
- Amélioration de l'historique et de la visualisation des données.
- Ajout de notifications et d'alertes automatiques.
- Extension des scénarios d'automatisation.

## 17. Conclusion

SmartHome illustre la mise en œuvre d'un système IoT intégrant la simulation d'appareils connectés, la communication MQTT, le traitement des données, le stockage, la visualisation et le contrôle à distance. L'utilisation de Docker Compose facilite le lancement et l'intégration des différents services.
