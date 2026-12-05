
# B7 - Device Shadow Tests

## 1. Objective

The objective of this task is to implement a Device Shadow mechanism using MQTT.

The Device Shadow stores:
- **Desired state:** the state requested by the platform.
- **Reported state:** the actual state reported by the device.
- **Delta:** the difference between desired and reported states.
- **Status:** synchronization status (`pending`, `synced` or `unknown`).

The Gateway manages the shadows and publishes their updates using retained MQTT messages with QoS 1.

## 2. Supported Devices

| Device | Shadow Topic | Property |
|---|---|---|
| Lamp | `home/chambre/lamp/shadow` | `power` |
| Door | `home/chambre/door/shadow` | `door_open` |

## 3. Implementation

The implementation is located in `gateway/gateway.py`.

Main functions:
- `update_device_shadow()`: calculates the delta and publishes the shadow.
- `update_reported_shadow()`: updates the reported state after receiving device feedback.
- `handle_platform_command()`: updates the desired state and forwards commands to devices.

Shadow messages are published with:
- QoS: 1
- Retain: True

## 4. Tests and Results

### Test 1 - Gateway Subscription

**Objective:** Verify that the Gateway subscribes to device state, event, command and shadow topics.

**Result:** PASS

The Gateway successfully subscribed to the required MQTT topics.

### Test 2 - Lamp Shadow Synchronization

**Objective:** Send a command to turn the lamp OFF and verify the shadow update.

**Command:**
```json
{
  "device_id": "lamp_01",
  "command": "set_power",
  "value": false
}
```

**Observed result:**
- Desired power: `false`
- Reported power: `false`
- Delta: `{}`
- Status: `synced`

**Result:** PASS

### Test 3 - Door Initial Reported State

**Objective:** Verify that the Gateway receives the door's initial state.

**Observed result:**
- Device ID: `door_01`
- Reported door state: `false`
- Shadow topic: `home/chambre/door/shadow`
- Status: `unknown`

**Result:** PASS

### Test 4 - Door Command and Shadow Update

**Objective:** Open the simulated door through Node-RED and verify synchronization.

**Command:**
```json
{
  "device_id": "door_01",
  "command": "set_open",
  "value": true
}
```

**Observed sequence:**

1. The Gateway receives the platform command.
2. Desired state becomes `true`.
3. Reported state is initially `false`.
4. Delta becomes `{"door_open": true}`.
5. Status becomes `pending`.
6. The command is forwarded to the simulated door.
7. The door publishes its new state.
8. The Gateway updates the reported state to `true`.
9. Delta becomes `{}` and status becomes `synced`.

**Result:** PASS

### Test 5 - Retained Shadow Message

**Objective:** Verify that the shadow is available through its MQTT topic.

**Observed result:**

The Gateway successfully received the retained shadow message from:

`home/chambre/door/shadow`

The message contained the desired and reported states.

**Result:** PASS

## 5. Conclusion

The Device Shadow mechanism was successfully implemented and tested for the simulated lamp and door.

The Gateway can:
- Store desired and reported states.
- Calculate the delta between both states.
- Forward commands to simulated devices.
- Update the shadow after receiving device feedback.
- Publish retained shadow messages using MQTT QoS 1.

The synchronization process was verified successfully for both devices.
