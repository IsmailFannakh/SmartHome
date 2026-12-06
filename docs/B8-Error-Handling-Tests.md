# B8 – Error Handling Tests

## Objective
Verify that the Gateway handles invalid messages without crashing and reconnects automatically when the MQTT Broker becomes unavailable.

## 1. Invalid Message Handling

**Test:** Publish invalid JSON to `home/gateway/command`.

**Payload:**
`{invalid-json`

**Observed output:**
`Invalid platform command: Expecting property name enclosed in double quotes...`

**Result:** PASS

The Gateway detected the malformed JSON and continued processing valid device messages.

## 2. MQTT Broker Unavailable – Automatic Reconnection

**Test procedure:**
1. Stop the Broker using `docker stop smarthome-broker`.
2. Keep the Gateway process running.
3. Restart the Broker using `docker start smarthome-broker`.
4. Observe the existing Gateway process.

**Observed output after restart:**
`Gateway connected to MQTT Broker!`

`Subscribe result: MQTTErrorCode.MQTT_ERR_SUCCESS`

`Subscription confirmed: Granted QoS 1`

**Result:** PASS

The existing Gateway process reconnected automatically, restored its subscriptions, and resumed receiving device messages.

## Conclusion

Both B8 tests passed:
- Invalid JSON handling without crashing.
- Automatic reconnection after Broker restart.
