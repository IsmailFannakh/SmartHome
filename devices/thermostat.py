
import json
import time
import os
from datetime import datetime, timezone

import paho.mqtt.client as mqtt
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# MQTT Configuration
BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

DEVICE_ID = os.getenv("DEVICE_ID", "thermostat_01")
ROOM = os.getenv("ROOM", "salon")

MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

CMD_TOPIC = f"home/{ROOM}/thermostat/cmd"
STATE_TOPIC = f"home/{ROOM}/thermostat/state"

# Thermostat initial values
temperature = 18.0
target_temperature = 22.0
heating = False

# Publish thermostat state
def publish_state(client):
    message = {
        "device_id": DEVICE_ID,
        "ts": datetime.now(timezone.utc).isoformat(),
        "values": {
            "temperature": temperature,
            "target_temperature": target_temperature,
            "heating": heating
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


# MQTT connection callback
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT Broker!")

        client.subscribe(CMD_TOPIC)
        print("Subscribed to:", CMD_TOPIC)

        publish_state(client)

    else:
        print("Connection failed:", reason_code)


# Receive commands
def on_message(client, userdata, msg):
    global target_temperature

    try:
        data = json.loads(msg.payload.decode())

        if data.get("device_id") != DEVICE_ID:
            return

        if data.get("command") == "set_target":
            value = data.get("value")

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not 10 <= value <= 30
            ):
                print("Invalid target temperature")
                return

            target_temperature = float(value)

            print("New target temperature:", target_temperature)

    except (json.JSONDecodeError, UnicodeDecodeError):
        print("Invalid JSON message")


# Automatic temperature simulation
def simulate_temperature(client):
    global temperature, heating

    if temperature <= target_temperature - 0.5:
        heating = True

    elif temperature >= target_temperature:
        heating = False

    if heating:
        temperature = min(temperature + 0.5, target_temperature)
    else:
        temperature = max(temperature - 0.1, 18.0)

    temperature = round(temperature, 1)
    publish_state(client)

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

client.reconnect_delay_set(
    min_delay=1,
    max_delay=30
)

print("Connecting to MQTT Broker...")

try:
    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.connect(BROKER, PORT, 60)
    client.loop_start()

    while True:
        time.sleep(3)
        simulate_temperature(client)

except KeyboardInterrupt:
    print("Stopping Thermostat...")

finally:
    client.loop_stop()
    client.disconnect()
    print("Thermostat disconnected.")
