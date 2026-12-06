# B6 - MQTT Security: Authentication and ACL

## 1. Objective

Secure the MQTT broker using username/password authentication and Access Control Lists (ACL).

The objective is to prevent anonymous access and restrict each MQTT client to the topics required for its role.

## 2. Authentication

The Mosquitto broker is configured with:

- `allow_anonymous false`
- `password_file /mosquitto/config/passwordfile`
- `acl_file /mosquitto/config/acl`

Seven MQTT accounts were created:

- mqtt_lamp
- mqtt_thermostat
- mqtt_motion
- mqtt_door
- mqtt_gateway
- mqtt_nodered
- mqtt_health

Passwords are stored locally in `.env`. The password file contains hashed passwords and is excluded from Git.

## 3. ACL permissions

Each client has restricted permissions:

| Client | Permissions |
|---|---|
| Lamp | Publish lamp state, subscribe to lamp commands |
| Thermostat | Publish thermostat state, subscribe to thermostat commands |
| Motion | Publish motion state and events |
| Door | Publish door state and events, subscribe to door commands |
| Gateway | Read device states/events, read platform commands, publish normalized messages and actuator commands |
| Node-RED | Read normalized messages, publish platform commands |
| Healthcheck | Publish healthcheck messages |

## 4. Tests performed

### Test 1 - Anonymous access

Command executed without credentials:

`mosquitto_sub -h localhost -p 1883 -t "home/#" -C 1`

Expected result: connection rejected.

Actual result:

`Connection Refused: not authorised`

Status: PASSED.

### Test 2 - Unauthorized subscription

The Lamp account attempted to subscribe to:

`home/chambre/thermostat/state`

Actual result:

`Connection Refused: not authorised`

Status: PASSED.

### Test 3 - Authorized publication

The Lamp account published to:

`home/chambre/lamp/state`

Actual result:

`CONNACK (0)` followed by a successful PUBLISH.

Status: PASSED.

### Test 4 - Unauthorized publication

The Lamp account attempted to publish to:

`home/chambre/thermostat/state`

Actual result:

`CONNACK (5) - Connection Refused: not authorised`

Status: PASSED.

## 5. Integration verification

The following components were verified after enabling authentication:

- Mosquitto broker: healthy.
- Lamp, thermostat, motion and door: running and publishing successfully.
- Gateway: authenticated successfully and subscribed with QoS 1.
- Gateway normalization and edge processing: operational.
- Node-RED: connected and receiving normalized messages.

## 6. Secret management

- `.env` contains real credentials and must never be committed.
- `passwordfile` contains hashed passwords and must never be committed.
- `.env.example` provides placeholder values for configuration.
- The ACL and Mosquitto configuration files contain no plaintext passwords.

## 7. Conclusion

MQTT authentication and topic-based access control were implemented and tested successfully.

Anonymous connections and unauthorized topic access are rejected, while authorized clients can perform their assigned operations.
