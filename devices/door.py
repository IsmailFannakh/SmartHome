
import json
import time
import random
import os
from datetime import datetime, timezone

import paho.mqtt.client as mqtt
from dotenv import load_dotenv

load_dotenv()

# MQTT configuration
BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))

DEVICE_ID = os.getenv("DEVICE_ID", "door_01")
ROOM = os.getenv("ROOM", "chambre")

MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

STATE_TOPIC = f"home/{ROOM}/door/state"
EVENT_TOPIC = f"home/{ROOM}/door/event"

# Initial state
door_open = False


def publish_state(client):
    message = {
        "device_id": DEVICE_ID,
        "ts": datetime.now(timezone.utc).isoformat(),
        "values": {
            "door_open": door_open
        }
    }

    result = client.publish(STATE_TOPIC, json.dumps(message))

    if result.rc == mqtt.MQTT_ERR_SUCCESS:
        print("State published successfully!")
    else:
        print("Failed to publish state:", result.rc)
    print("Published state:", message)


def publish_event(client):
    message = {
        "device_id": DEVICE_ID,
        "ts": datetime.now(timezone.utc).isoformat(),
        "event": "door_state_changed",
        "value": door_open
    }

    client.publish(EVENT_TOPIC, json.dumps(message))
    print("Published event:", message)


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT Broker!")
        publish_state(client)
    else:
        print("Connection failed:", reason_code)


def simulate_door(client):
    global door_open

    new_state = random.choice([True, False])

    if new_state != door_open:
        door_open = new_state

        print(
            "Door is OPEN!" if door_open
            else "Door is CLOSED!"
        )

        publish_event(client)
        publish_state(client)


client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id=DEVICE_ID
)

client.on_connect = on_connect
client.reconnect_delay_set(min_delay=1, max_delay=30)

print("Connecting to MQTT Broker...")

try:
    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.connect(BROKER, PORT, 60)
    client.loop_start()

    while True:
        time.sleep(4)
        simulate_door(client)

except KeyboardInterrupt:
    print("Stopping Door Sensor...")

finally:
    client.loop_stop()
    client.disconnect()
    print("Door Sensor disconnected.")
