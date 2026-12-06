import os
import json
import paho.mqtt.client as mqtt
from dotenv import load_dotenv

load_dotenv()

MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)

client.connect("localhost", 1883, 60)
client.loop_start()

message = {
    "device_id": "thermostat_01",
    "command": "set_target",
    "value": 25
}

result = client.publish(
    "home/chambre/thermostat/cmd",
    json.dumps(message),
    qos=1
)

result.wait_for_publish()

client.disconnect()
client.loop_stop()
print("Target temperature command sent!")