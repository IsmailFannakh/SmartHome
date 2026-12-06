
from edge_processing import process_edge_message
from edge_processing import (
    process_edge_message,
    temperature_windows,
    last_sent_temperature,
    last_sent_other_values
)

def test_message(temp, heating=True):
    return {
        "gateway_id": "smart_home_gateway",
        "device_id": "thermostat_01",
        "timestamp": "2026-12-03T20:00:00+00:00",
        "message_type": "state",
        "data": {
            "temperature": temp,
            "target_temperature": 22.0,
            "heating": heating
        },
        "source_topic": "home/salon/thermostat/state"
    }


print("\n--- TEST 1: Normal temperature ---")
print(process_edge_message(test_message(20.0)))

print("\n--- TEST 2: Small change ---")
print(process_edge_message(test_message(20.1)))

print("\n--- TEST 3: Outlier ---")
print(process_edge_message(test_message(85.0)))

print("\n--- TEST 4: Heating state change ---")
print(process_edge_message(test_message(20.1, heating=False)))

# Reset test data to isolate Sliding Window test
temperature_windows.clear()
last_sent_temperature.clear()
last_sent_other_values.clear()
print("\n--- TEST 5: Sliding Window ---")

for temp in [21.0, 21.5, 22.0, 22.5, 23.0, 23.5]:
    result = process_edge_message(test_message(temp))
    print("Input:", temp, "| Output:", result)


print("\n--- TEST 6: Target temperature change ---")

temperature_windows.clear()
last_sent_temperature.clear()
last_sent_other_values.clear()

message = test_message(21.0)
message["device_id"] = "thermostat_target_test"

print("First target: 22°C")
print(process_edge_message(message))

message["data"]["target_temperature"] = 24.0

print("New target: 24°C")
print(process_edge_message(message))
