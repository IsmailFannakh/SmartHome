# B5 - Command Relay Tests

## 1. Objective

The objective of B5 is to implement and test the command relay mechanism between the platform, the gateway, and the simulated devices.

The gateway receives commands from the platform, validates them, and forwards them to the corresponding device through MQTT.

## 2. Architecture

The command flow is:

Platform
    |
    v
home/gateway/command
    |
    v
Gateway
    |
    +----> home/chambre/lamp/cmd
    |
    +----> home/chambre/door/cmd

After executing a command, the device publishes its updated state. The gateway receives this state and normalizes it.

## 3. Supported Commands

| Device | Device ID | Command | Value |
|---|---|---|---|
| Lamp | lamp_01 | set_power | Boolean |
| Door | door_01 | set_open | Boolean |

The gateway checks the device ID, supported command, and Boolean value before forwarding a command.

## 4. Tests Performed

### Test 1 - Lamp control

- Device: lamp_01
- Command: set_power
- Value: false
- Platform topic: home/gateway/command
- Destination topic: home/chambre/lamp/cmd

Result:
The gateway successfully forwarded the command to the lamp. The lamp published its updated state with power set to false.

### Test 2 - Door control

- Device: door_01
- Command: set_open
- Value: true
- Platform topic: home/gateway/command
- Destination topic: home/chambre/door/cmd

Result:
The gateway successfully forwarded the command to the door. The door changed to OPEN and published a door_state_changed event and its updated state with door_open set to true.

## 5. Validation

The gateway validates incoming commands before forwarding them:
- The device ID must be valid and registered.
- The command must be supported by the target device.
- The value must be Boolean.
- Unknown devices and unsupported commands are rejected.

## 6. Conclusion

The command relay mechanism was successfully implemented and tested with two controllable devices: the lamp and the door.

The gateway acts as an intermediary between the platform and the devices, ensuring that commands are validated and routed to the correct MQTT topics.
