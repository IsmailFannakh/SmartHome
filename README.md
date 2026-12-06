# SmartHome IoT

## 1. Présentation du projet

SmartHome est un projet IoT permettant de simuler, surveiller et contrôler les appareils connectés d'une maison intelligente à travers une interface centralisée.

Le système repose sur le protocole MQTT pour assurer la communication entre les appareils et utilise Docker Compose pour faciliter le déploiement des services.

## 2. Objectifs

- Simuler des appareils IoT.
- Collecter les données des capteurs en temps réel.
- Contrôler les appareils à distance.
- Centraliser les informations dans un tableau de bord.
- Sécuriser les connexions MQTT par authentification.
- Automatiser le déploiement avec Docker Compose.

## 3. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Simulation des appareils IoT |
| MQTT | Communication entre les composants |
| Eclipse Mosquitto | Broker MQTT |
| Node-RED | Traitement des messages et commandes |
| Dashboard 2.0 | Interface utilisateur |
| Docker | Conteneurisation |
| Docker Compose | Orchestration des services |
| Git et GitHub | Gestion des versions |

## 4. Architecture

```mermaid
flowchart LR
    A[Lampe] <--> E[Broker MQTT]
    B[Thermostat] <--> E
    C[Porte] --> E
    D[Capteur de mouvement] --> E
    E <--> F[Node-RED]
    F <--> G[Dashboard SmartHome]
```

Cette architecture représente le périmètre des appareils simulés et du tableau de bord.

## 5. Appareils connectés

| Appareil | Fonctionnalité |
|---|---|
| Lampe | Allumage et extinction |
| Thermostat | Mesure et réglage de la température |
| Porte | Détection de l'ouverture et de la fermeture |
| Capteur de mouvement | Détection de présence |

## 6. Prérequis

- Docker Desktop
- Docker Compose
- Git
- Un navigateur web

## 7. Installation

### Cloner le dépôt

```bash
git clone https://github.com/IsmailFannakh/SmartHome.git
cd SmartHome
```

### Configurer les variables d'environnement

Sous PowerShell :

```powershell
Copy-Item .env.example .env
```

Modifier le fichier `.env` :

```env
MQTT_BROKER=broker
MQTT_PORT=1883
ROOM=chambre
MQTT_USERNAME=smarthome
MQTT_PASSWORD=CHANGE_ME
```

Remplacer `CHANGE_ME` par un mot de passe personnel.

### Créer le fichier d'authentification Mosquitto

Depuis la racine du projet, sous PowerShell :

```powershell
docker run --rm -it --entrypoint mosquitto_passwd -v "${PWD}/mosquitto/config:/mosquitto/config" eclipse-mosquitto:2 -c /mosquitto/config/passwd smarthome
```

Saisir le même mot de passe que celui défini dans `.env`.

### Démarrer le projet

```bash
docker compose up -d --build
```

### Vérifier les services

```bash
docker compose ps
```

## 8. Accès à l'interface

| Service | Adresse |
|---|---|
| Éditeur Node-RED | http://localhost:1880 |
| Dashboard SmartHome | http://localhost:1880/dashboard/page2 |
| Broker MQTT | localhost:1883 |

Lors de la première installation, ouvrir l'éditeur Node-RED et renseigner les identifiants MQTT dans la configuration du broker :

- Serveur : `broker`
- Port : `1883`
- Nom d'utilisateur : valeur de `MQTT_USERNAME`
- Mot de passe : valeur de `MQTT_PASSWORD`

Enregistrer la configuration et cliquer sur Déployer.

## 9. Topics MQTT

| Topic | Description |
|---|---|
| `home/chambre/lamp/state` | État de la lampe |
| `home/chambre/lamp/cmd` | Commande de la lampe |
| `home/chambre/thermostat/state` | État du thermostat |
| `home/chambre/thermostat/cmd` | Réglage du thermostat |
| `home/chambre/door/state` | État de la porte |
| `home/chambre/motion/state` | Détection de mouvement |

## 10. Dashboard

Le tableau de bord contient deux sections principales :

### Interface SmartHome

![Dashboard SmartHome](docs/images/dashboard.png)

### Flux Node-RED

![Flux Node-RED](docs/images/node-red-flows.png)


### État des appareils

- Température actuelle.
- État de la lampe.
- État de la porte.
- Détection de mouvement.

### Commandes des appareils

- Interrupteur pour allumer ou éteindre la lampe.
- Curseur pour régler la température souhaitée entre 10 et 30 °C.

## 11. Sécurité

Le projet intègre les mécanismes suivants :

- Authentification MQTT par identifiant et mot de passe.
- Désactivation des connexions MQTT anonymes.
- Gestion des variables d'environnement.
- Exclusion des fichiers sensibles du dépôt Git.
- Chiffrement local des identifiants enregistrés par Node-RED.

Limites actuelles : TLS et l'authentification de l'éditeur Node-RED ne sont pas configurés. Le projet est destiné à un environnement local de démonstration.

## 12. Tests et maintenance

Afficher les journaux :

```bash
docker compose logs
```

Afficher les journaux de Node-RED :

```bash
docker compose logs node-red
```

Redémarrer les services :

```bash
docker compose restart
```

Arrêter le projet :

```bash
docker compose down
```

Attention : ne pas utiliser `docker compose down -v` si les données enregistrées doivent être conservées.

## 13. Répartition des responsabilités

| Rôle | Responsabilité |
|---|---|
| A | Simulation des appareils IoT |
| B | Edge Gateway, MQTT et Device Shadow |
| C | Plateforme, règles et base de données |
| D | Dashboard, Docker, sécurité, documentation et tests |

## 14. Perspectives d'amélioration

- Sécurisation des communications avec TLS.
- Authentification des utilisateurs du Dashboard.
- Historique et visualisation des données.
- Notifications et alertes automatiques.
- Amélioration de l'automatisation des appareils.

## 15. Conclusion

SmartHome illustre le fonctionnement d'un système IoT à travers la simulation d'appareils connectés, la communication MQTT, la supervision en temps réel et le déploiement conteneurisé.
