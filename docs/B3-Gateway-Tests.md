# B3 - MQTT Gateway and Message Normalization

## 1. Objective

The Gateway receives MQTT messages from smart home devices, validates and normalizes them, then forwards them to Node-RED.

## 2. MQTT subscriptions

- `home/+/+/state`
- `home/+/+/event`
- QoS 1

## 3. Message normalization

The Gateway:
- Decodes MQTT payloads.
- Parses and validates JSON messages.
- Validates device_id and message structure.
- Adds a UTC timestamp when missing.
- Identifies the message type (state or event).
- Adds gateway ID and source topic.
- Publishes normalized messages to `home/gateway/normalized`.

## 4. Tests performed

### Test 1 - STATE message

A valid lamp state message was received, normalized and forwarded to Node-RED.

**Result: PASS**

### Test 2 - EVENT message

A motion event was received, normalized and forwarded to Node-RED.

**Result: PASS**

### Test 3 - Automatic timestamp

A message without a timestamp was published. The Gateway generated a UTC timestamp.

**Result: PASS**

### Test 4 - Invalid JSON

The payload `not-json` was published. The Gateway detected the JSON parsing error and rejected the message.

**Result: PASS**

### Test 5 - Recovery after invalid message

A valid message was received and forwarded after the invalid message, without restarting the Gateway.

**Result: PASS**

### Test 6 - Node-RED integration

Normalized STATE and EVENT messages appeared in the Node-RED Debug panel.

**Result: PASS**

## 5. Conclusion

The Gateway successfully receives, validates and normalizes MQTT messages, generates missing timestamps, handles invalid JSON and forwards valid messages to Node-RED using QoS 1.