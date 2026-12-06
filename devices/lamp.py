import os
from dotenv import load_dotenv
import json
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt
# Load environment variables
load_dotenv()

# MQTT Configuration from .env
BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")
DEVICE_ID = os.getenv("DEVICE_ID", "lamp_01")
ROOM = os.getenv("ROOM", "salon")

MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

CMD_TOPIC = f"home/{ROOM}/lamp/cmd"
STATE_TOPIC = f"home/{ROOM}/lamp/state"

# Real lamp state
lamp_power = False


# Publish the actual lamp state
def publish_state(client):
    message = {
        "device_id": DEVICE_ID,
        "ts": datetime.now(timezone.utc).isoformat(),
        "values": {
            "power": lamp_power
        }
    }

    result = client.publish(
    STATE_TOPIC,
    json.dumps(message),
    qos=0
    )

    if result.rc == mqtt.MQTT_ERR_SUCCESS:
        print("State published successfully!")
    else:
        print("Failed to publish state:", result.rc)

    print("Published state:", message)


# Called when connected to MQTT broker
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT Broker!")

        client.subscribe(CMD_TOPIC)
        print("Subscribed to:", CMD_TOPIC)

        publish_state(client)
    else:
        print("Connection failed:", reason_code)


# Called when a command arrives
def on_message(client, userdata, msg):
    global lamp_power

    try:
        data = json.loads(msg.payload.decode())

        if data.get("device_id") != DEVICE_ID:
            return

        if data.get("command") == "set_power":
            value = data.get("value")

            if not isinstance(value, bool):
                print("Invalid power value")
                return

            lamp_power = value

            print("Lamp is now:", "ON" if lamp_power else "OFF")

            publish_state(client)

    except (json.JSONDecodeError, UnicodeDecodeError):
        print("Invalid JSON message")


# MQTT Client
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

# Automatic reconnection delay
client.reconnect_delay_set(
    min_delay=1,
    max_delay=30
)

print("Connecting to MQTT Broker...")

try:
    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.connect(BROKER, PORT, 60)
    client.loop_forever()

except KeyboardInterrupt:
    print("Stopping SmartLamp...")

except OSError as error:
    print("MQTT connection error:", error)

finally:
    client.disconnect()
    print("SmartLamp disconnected.")