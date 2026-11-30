import json
import paho.mqtt.client as mqtt

client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2
)

client.connect("localhost", 1883, 60)

message = {
    "device_id": "lamp_01",
    "command": "set_power",
    "value": False
}

client.publish(
    "home/chambre/lamp/cmd",
    json.dumps(message)
)

client.disconnect()

print("ON command sent!")