
import json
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

DEVICE_ID = os.getenv("DEVICE_ID", "door_01")
ROOM = os.getenv("ROOM", "chambre")

MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

STATE_TOPIC = f"home/{ROOM}/door/state"
EVENT_TOPIC = f"home/{ROOM}/door/event"
CMD_TOPIC = f"home/{ROOM}/door/cmd"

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

    client.publish(STATE_TOPIC, json.dumps(message), qos=1)
    print("Published state:", message)


def publish_event(client):
    message = {
        "device_id": DEVICE_ID,
        "ts": datetime.now(timezone.utc).isoformat(),
        "event": "door_state_changed",
        "value": door_open
    }

    client.publish(EVENT_TOPIC, json.dumps(message), qos=1)
    print("Published event:", message)


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT Broker!")

        result, mid = client.subscribe(CMD_TOPIC, qos=1)
        print("Subscribed to:", CMD_TOPIC)

        publish_state(client)
    else:
        print("Connection failed:", reason_code)


def on_message(client, userdata, msg):
    global door_open

    try:
        command_data = json.loads(msg.payload.decode("utf-8"))

        if not isinstance(command_data, dict):
            raise ValueError("Command must be a JSON object")

        if command_data.get("device_id") != DEVICE_ID:
            raise ValueError("Wrong device_id")

        if command_data.get("command") != "set_open":
            raise ValueError("Unsupported command")

        value = command_data.get("value")

        if not isinstance(value, bool):
            raise ValueError("Value must be a boolean")

        if value != door_open:
            door_open = value

            print("Door is OPEN!" if door_open else "Door is CLOSED!")

            publish_event(client)
            publish_state(client)
        else:
            print("Door already has this state.")

    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
        print("Invalid door command:", error)


client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id=DEVICE_ID
)
client.username_pw_set(
    MQTT_USERNAME,
    MQTT_PASSWORD
)

client.on_connect = on_connect
client.on_message = on_message
client.reconnect_delay_set(min_delay=1, max_delay=30)

print("Connecting Door to MQTT Broker...")

try:
    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.connect(BROKER, PORT, 60)
    client.loop_forever()

except KeyboardInterrupt:
    print("Stopping Door Sensor...")

finally:
    client.disconnect()
    print("Door disconnected.")
