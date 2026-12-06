# B2 – Tests des fonctionnalités MQTT

## 1. Objectif

Cette partie consiste à tester les mécanismes de communication MQTT avec le broker Mosquitto :

- QoS 0, QoS 1 et QoS 2.
- Retain.
- Last Will and Testament (LWT).

Les tests ont été réalisés avec Docker et Mosquitto.

## 2. Tests QoS

### 2.1 QoS 0 – At most once

**Objectif :** tester l'envoi d'un message sans accusé de réception MQTT.

Abonné :

```powershell
docker exec -it smarthome-broker mosquitto_sub -h localhost -t home/test/qos0 -q 0 -v -d
```

Éditeur :

```powershell
docker exec smarthome-broker mosquitto_pub -h localhost -t home/test/qos0 -m "QoS 0 test" -q 0 -d
```

**Résultat observé :**

Le message a été reçu par l'abonné. Aucun accusé de réception PUBACK n'est échangé avec QoS 0.

### 2.2 QoS 1 – At least once

**Objectif :** vérifier la réception du message avec accusé de réception.

Abonné :

```powershell
docker exec -it smarthome-broker mosquitto_sub -h localhost -t home/test/qos -q 1 -v -d
```

Éditeur :

```powershell
docker exec smarthome-broker mosquitto_pub -h localhost -t home/test/qos -m "Temperature is 25 C" -q 1 -d
```

**Résultat observé :**

Le message a été reçu. Les logs ont montré l'échange PUBACK entre l'éditeur et le broker, puis entre le broker et l'abonné.

### 2.3 QoS 2 – Exactly once

**Objectif :** tester le niveau de livraison offrant les garanties les plus élevées de MQTT.

Abonné :

```powershell
docker exec -it smarthome-broker mosquitto_sub -h localhost -t home/test/qos2 -q 2 -v -d
```

Éditeur :

```powershell
docker exec smarthome-broker mosquitto_pub -h localhost -t home/test/qos2 -m "QoS 2 test" -q 2 -d
```

**Résultat observé :**

Le message a été reçu. Les logs ont montré les étapes du protocole :

- PUBLISH
- PUBREC
- PUBREL
- PUBCOMP

La livraison QoS 2 garantit une livraison unique au niveau du protocole MQTT.

## 3. Test Retain

**Objectif :** vérifier que le broker conserve le dernier message publié avec l'option Retain.

Publication :

```powershell
docker exec smarthome-broker mosquitto_pub -h localhost -t home/chambre/temperature/state -m '{"temperature":25}' -q 1 -r
```

Un nouvel abonné a ensuite été connecté :

```powershell
docker exec -it smarthome-broker mosquitto_sub -h localhost -t home/chambre/temperature/state -v
```

**Résultat observé :**

L'abonné a reçu le message conservé par le broker dès sa connexion.

Cela confirme le fonctionnement de Retain.

Pour supprimer le message retenu, une publication avec un payload vide a été utilisée :

```powershell
docker exec smarthome-broker mosquitto_pub -h localhost -t home/chambre/temperature/state -r -n
```

## 4. Test Last Will and Testament (LWT)

**Objectif :** vérifier que le broker publie un message de disponibilité lorsqu'un client MQTT perd sa connexion de manière inattendue.

Un client de test a été lancé dans un conteneur Docker :

```powershell
docker run -it --name thermostat-test --network smarthome-equipe_default eclipse-mosquitto:2 mosquitto_sub -h smarthome-broker -t home/chambre/thermostat/status -i thermostat_test -q 1 --will-topic home/chambre/thermostat/status --will-payload offline --will-qos 1
```

Le client a ensuite été arrêté brutalement :

```powershell
docker kill thermostat-test
```

**Résultat observé :**

Le broker a publié le message :

```text
home/chambre/thermostat/status offline
```

Cela confirme le fonctionnement du mécanisme Last Will.

## 5. Conclusion

Les tests ont permis de vérifier les fonctionnalités suivantes :

| Fonctionnalité | Résultat |
|---|---|
| QoS 0 | Réception testée |
| QoS 1 | Réception et PUBACK vérifiés |
| QoS 2 | Échange PUBREC, PUBREL et PUBCOMP vérifié |
| Retain | Message conservé et transmis au nouvel abonné |
| LWT | Publication du statut offline vérifiée |

Les mécanismes MQTT nécessaires à la gestion de la qualité de service et de la disponibilité des équipements ont été testés avec succès.