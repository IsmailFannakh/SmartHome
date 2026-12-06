
import json
import os
import paho.mqtt.client as mqtt

from database.db_manager import initialize_database, save_data


BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Platform connected to MQTT Broker!")

        client.subscribe("home/+/+/state")
        client.subscribe("home/+/+/event")
        client.subscribe("home/chambre/lamp/state")

        print("Subscribed to device states and events")


def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())

        print("\nNew MQTT message received")
        print("Topic:", msg.topic)
        print("Data:", payload)

        save_data(msg.topic, payload)

    except (json.JSONDecodeError, UnicodeDecodeError):
        print("Invalid message received:", msg.topic)


client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="smarthome_platform"
)

client.on_connect = on_connect
client.on_message = on_message


def start_mqtt():
    initialize_database()

    print("Connecting platform to MQTT broker...")
    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.connect(BROKER, PORT, 60)
    client.loop_forever()


if __name__ == "__main__":
    start_mqtt()
