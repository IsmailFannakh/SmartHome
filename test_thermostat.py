
import json
import paho.mqtt.client as mqtt

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

client.connect("localhost", 1883, 60)

message = {
    "device_id": "thermostat_01",
    "command": "set_target",
    "value": 25
}

client.publish(
    "home/chambre/thermostat/cmd",
    json.dumps(message)
)

client.disconnect()

print("Target temperature updated!")
