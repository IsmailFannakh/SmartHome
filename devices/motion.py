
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
MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

DEVICE_ID = os.getenv("DEVICE_ID", "motion_01")
ROOM = os.getenv("ROOM", "chambre")

MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

STATE_TOPIC = f"home/{ROOM}/motion/state"
EVENT_TOPIC = f"home/{ROOM}/motion/event"

# Initial state
motion_detected = False


def publish_state(client):
    message = {
        "device_id": DEVICE_ID,
        "ts": datetime.now(timezone.utc).isoformat(),
        "values": {
            "motion_detected": motion_detected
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
        "event": "motion_detected",
        "value": motion_detected
    }

    client.publish(EVENT_TOPIC, json.dumps(message))
    print("Published event:", message)


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT Broker!")
        publish_state(client)
    else:
        print("Connection failed:", reason_code)


def simulate_motion(client):
    global motion_detected

    new_motion = random.choice([True, False])

    if new_motion != motion_detected:
        motion_detected = new_motion

        print(
            "Motion detected!" if motion_detected
            else "No motion detected!"
        )

        publish_event(client)
        publish_state(client)


client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id=DEVICE_ID
)
client.username_pw_set(
    MQTT_USERNAME,
    MQTT_PASSWORD
)

client.on_connect = on_connect
client.reconnect_delay_set(min_delay=1, max_delay=30)

print("Connecting to MQTT Broker...")

try:
    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.connect(BROKER, PORT, 60)
    client.loop_start()

    while True:
        time.sleep(3)
        simulate_motion(client)

except KeyboardInterrupt:
    print("Stopping Motion Detector...")

finally:
    client.loop_stop()
    client.disconnect()
    print("Motion Detector disconnected.")
