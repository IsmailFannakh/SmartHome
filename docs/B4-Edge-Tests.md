
# B4 - Edge Processing Tests

## 1. Objective

The objective of this task is to implement edge processing in the Smart Home Gateway.

The Gateway performs local processing before forwarding messages to the platform:
- Reject invalid temperature values.
- Filter temperature outliers.
- Calculate a moving average.
- Detect significant changes.
- Forward only relevant messages.

## 2. Configuration

The following parameters were selected for our implementation:

| Parameter | Value |
|---|---:|
| Minimum temperature | -10 °C |
| Maximum temperature | 60 °C |
| Sliding window size | 5 readings |
| Change threshold | 0.5 °C |

These are implementation choices for our project.

## 3. Unit Tests

The tests were executed using:

```powershell
python .\gateway\test_edge.py
```

### Test 1 - Normal temperature

- Input: 20.0 °C
- Expected result: Accepted.
- Actual result: Accepted.
- Status: PASS

### Test 2 - Small temperature variation

- Input: 20.1 °C after 20.0 °C.
- Moving average: 20.05 °C.
- Expected result: Filtered because the change is below the threshold.
- Actual result: Filtered.
- Status: PASS

### Test 3 - Temperature outlier

- Input: 85 °C.
- Expected result: Rejected because it exceeds the maximum allowed temperature.
- Actual result: Rejected.
- Status: PASS

### Test 4 - Non-temperature state change

- Input: Heating state changes from true to false.
- Expected result: Forwarded even if the temperature variation is small.
- Actual result: Forwarded.
- Status: PASS

### Test 5 - Sliding window

Six temperature readings were tested:

21, 21.5, 22, 22.5, 23, 23.5 °C.

The moving average was calculated using the last five readings.

Expected behavior:
- Calculate the moving average.
- Forward the first reading.
- Filter insignificant changes.
- Forward significant changes.

Actual result: The observed behavior matched the expected results.

- Status: PASS

### Test 6 - Target temperature change

- The target temperature changes from 22 °C to 24 °C.
- The measured temperature remains unchanged.
- Expected result: Forward the message because another state value changed.
- Actual result: Forwarded.
- Status: PASS

## 4. Gateway Integration Test

The Gateway was launched using:

```powershell
python .\gateway\gateway.py
```

The MQTT Broker was started using:

```powershell
docker compose up -d broker thermostat
```

A subscriber was used to monitor normalized messages:

```powershell
docker exec -it smarthome-broker mosquitto_sub -h localhost -t "home/gateway/normalized" -v
```

Messages from the thermostat and lamp were successfully observed on:

`home/gateway/normalized`

The messages contained the normalized structure, including:
- gateway_id
- device_id
- timestamp
- message_type
- data
- source_topic

## 5. Node-RED Integration

Node-RED subscribed to:

`home/gateway/normalized`

The MQTT In node received messages from the Gateway and forwarded them to the Debug node.

Result: Messages successfully received in Node-RED.

- Status: PASS

## 6. Conclusion

The Edge Processing module was implemented and tested successfully.

The tests confirmed:
- Temperature validation and outlier rejection.
- Moving average calculation.
- Significant change detection.
- Forwarding of non-temperature state changes.
- Integration between the Gateway, MQTT Broker, and Node-RED.

The B4 implementation is ready for final code verification.
