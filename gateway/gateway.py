
import os
import json
from datetime import datetime, timezone
from edge_processing import process_edge_message
import paho.mqtt.client as mqtt
from dotenv import load_dotenv


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("MQTT_GATEWAY_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_GATEWAY_PASSWORD")
GATEWAY_ID = "smart_home_gateway"

# Topics received from devices
STATE_TOPIC = "home/+/+/state"
EVENT_TOPIC = "home/+/+/event"

# Topic used to forward normalized messages to Node-RED
PLATFORM_TOPIC = "home/gateway/normalized"
# Topic used by Node-RED to send commands
PLATFORM_COMMAND_TOPIC = "home/gateway/command"

# Allowed device command destinations
DEVICE_COMMAND_TOPICS = {
    "lamp_01": "home/chambre/lamp/cmd",
    "door_01": "home/chambre/door/cmd"
} 

# ==========================================
# 2. CONNECTION TO MQTT BROKER
# ==========================================

def on_connect(client, userdata, flags, reason_code, properties):

    if reason_code == 0:

        print("Gateway connected to MQTT Broker!")

        result, mid = client.subscribe([
        (STATE_TOPIC, 1),
        (EVENT_TOPIC, 1),
        (PLATFORM_COMMAND_TOPIC, 1)
    ])
        print("Subscribe result:", result)
        print("Subscription MID:", mid)

    else:
        print("Connection failed:", reason_code)


def on_subscribe(client, userdata, mid, reason_code_list, properties):

    print("Subscription confirmed:", reason_code_list)


# ==========================================
# 3. PLATFORM COMMAND HANDLING
# ==========================================

def handle_platform_command(client, msg):

    try:
        # 1. Decode and parse JSON
        payload = msg.payload.decode("utf-8")
        command_data = json.loads(payload)

        if not isinstance(command_data, dict):
            raise ValueError("Command must be a JSON object")

        # 2. Validate device_id
        device_id = command_data.get("device_id")

        if not isinstance(device_id, str) or not device_id.strip():
            raise ValueError("Missing or invalid device_id")

        # 3. Validate target device
        target_topic = DEVICE_COMMAND_TOPICS.get(device_id)

        if target_topic is None:
            raise ValueError("Unknown or unauthorized target device")

        # 4. Validate command name
        command = command_data.get("command")

        allowed_commands = {
            "lamp_01": "set_power",
            "door_01": "set_open"
        }

        if command != allowed_commands.get(device_id):
            raise ValueError("Unsupported command")

        value = command_data.get("value")
        if not isinstance(value, bool):
            raise ValueError("Command value must be a boolean")

        # 6. Forward validated command to device
        result = client.publish(
            target_topic,
            json.dumps(command_data),
            qos=1
        )

        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            print("Command forwarded successfully!")
            print("Device:", device_id)
            print("Destination:", target_topic)
            print("Value:", value)
        else:
            print("Failed to forward command:", result.rc)

    except (
        UnicodeDecodeError,
        json.JSONDecodeError,
        ValueError
    ) as error:

        print("Invalid platform command:", error)

    except Exception as error:

        print("Unexpected command handling error:", error)

# ==========================================
# 3. MESSAGE NORMALIZATION
# ==========================================

def normalize_message(message_type, data, source_topic):

    if message_type == "state":

        normalized_data = data["values"]

    elif message_type == "event":

        normalized_data = {
            "event": data["event"],
            "value": data["value"]
        }

    else:
        raise ValueError("Unknown message type")

    normalized_message = {
        "gateway_id": GATEWAY_ID,
        "device_id": data["device_id"],
        "timestamp": data["ts"],
        "message_type": message_type,
        "data": normalized_data,
        "source_topic": source_topic
    }

    return normalized_message


# ==========================================
# 4. MESSAGE RECEPTION AND VALIDATION
# ==========================================

def on_message(client, userdata, msg):

    print("\nMessage received!")
    print("Topic:", msg.topic)

    # Handle commands coming from the platform
    if msg.topic == PLATFORM_COMMAND_TOPIC:
        handle_platform_command(client, msg)
        return

    try:

        # 1. Decode MQTT payload
        payload = msg.payload.decode("utf-8")

        print("Raw payload:", repr(payload))

        # 2. Ignore empty messages
        if not payload.strip():

            print("Empty message ignored.")
            return

        # 3. Parse JSON
        data = json.loads(payload)

        if not isinstance(data, dict):

            raise ValueError("Message must be a JSON object")

        # 4. Validate device_id
        if (
            not isinstance(data.get("device_id"), str)
            or not data["device_id"].strip()
        ):

            raise ValueError("Missing or invalid device_id")

        # 5. Add timestamp if missing
        if not data.get("ts"):

            data["ts"] = datetime.now(timezone.utc).isoformat()

        # 6. Validate according to topic type
        if msg.topic.endswith("/state"):

            if not isinstance(data.get("values"), dict):

                raise ValueError(
                    "Invalid state: values must be a dictionary"
                )

            message_type = "state"

        elif msg.topic.endswith("/event"):

            if (
                not isinstance(data.get("event"), str)
                or not data["event"].strip()
            ):

                raise ValueError(
                    "Invalid event: missing or invalid event name"
                )

            if "value" not in data:

                raise ValueError("Invalid event: missing value")

            message_type = "event"

        else:

            raise ValueError("Unknown message type")

        # 7. Normalize the message
        normalized_message = normalize_message(
            message_type,
            data,
            msg.topic
        )

        print("Valid message!")
        print("Normalized message:")

        print(json.dumps(
            normalized_message,
            indent=4,
            ensure_ascii=False
        ))
        
        # 8. Apply Edge Processing
        normalized_message = process_edge_message(normalized_message)

        if normalized_message is None:
            print("Message filtered by Edge Processing.")
            return

        # 9. Forward processed message to Node-RED
        result = client.publish(
            PLATFORM_TOPIC,
            json.dumps(
                normalized_message,
                ensure_ascii=False
            ),
            qos=1
        )

        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            print("Message forwarded to Node-RED!")
            print("Destination:", PLATFORM_TOPIC)
            print("QoS: 1")
        else:
            print("Failed to forward message:", result.rc)


    except (
        UnicodeDecodeError,
        json.JSONDecodeError,
        ValueError
    ) as error:

        print("Invalid message:", error)

    except Exception as error:

        print("Unexpected Gateway error:", error)


# ==========================================
# 5. MQTT CLIENT INITIALIZATION
# ==========================================

client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id=GATEWAY_ID
)
client.username_pw_set(
    MQTT_USERNAME,
    MQTT_PASSWORD
)

client.on_connect = on_connect
client.on_subscribe = on_subscribe
client.on_message = on_message

# Automatic reconnection delay
client.reconnect_delay_set(
    min_delay=1,
    max_delay=30
)


# ==========================================
# 6. GATEWAY STARTUP
# ==========================================

print("Connecting Gateway to MQTT Broker...")

try:

    client.connect(BROKER, PORT, 60)

    client.loop_forever()

except KeyboardInterrupt:

    print("\nStopping Gateway...")

except OSError as error:

    print("MQTT connection error:", error)

finally:

    client.disconnect()

    print("Gateway disconnected.")
