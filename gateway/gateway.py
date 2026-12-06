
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
# Device Shadow configuration
DEVICE_SHADOWS = {
    "lamp_01": {
        "topic": "home/chambre/lamp/shadow",
        "property": "power",
        "command": "set_power"
    },
    "door_01": {
        "topic": "home/chambre/door/shadow",
        "property": "door_open",
        "command": "set_open"
    }
}

# In-memory shadow states
SHADOW_STATE = {
    device_id: {
        "desired": {},
        "reported": {},
        "delta": {},
        "status": "unknown"
    }
    for device_id in DEVICE_SHADOWS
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
    (PLATFORM_COMMAND_TOPIC, 1),
    ("home/chambre/lamp/shadow", 1),
    ("home/chambre/door/shadow", 1)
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
def update_device_shadow(client, device_id):

    config = DEVICE_SHADOWS[device_id]
    shadow = SHADOW_STATE[device_id]

    desired = shadow["desired"]
    reported = shadow["reported"]

    delta = {
        key: value
        for key, value in desired.items()
        if reported.get(key) != value
    }

    shadow["delta"] = delta

    if not desired:
        shadow["status"] = "unknown"
    elif delta:
        shadow["status"] = "pending"
    else:
        shadow["status"] = "synced"

    document = {
        "device_id": device_id,
        "ts": datetime.now(timezone.utc).isoformat(),
        "desired": desired,
        "reported": reported,
        "delta": delta,
        "status": shadow["status"]
    }

    result = client.publish(
        config["topic"],
        json.dumps(document),
        qos=1,
        retain=True
    )

    if result.rc == mqtt.MQTT_ERR_SUCCESS:
        print("Device Shadow updated:", device_id)
        print(json.dumps(document, indent=4))
    else:
        print("Failed to publish Device Shadow:", result.rc)

def handle_platform_command(client, msg):

    try:
        payload = msg.payload.decode("utf-8")
        command_data = json.loads(payload)

        if not isinstance(command_data, dict):
            raise ValueError("Command must be a JSON object")

        device_id = command_data.get("device_id")

        if not isinstance(device_id, str) or not device_id.strip():
            raise ValueError("Missing or invalid device_id")

        target_topic = DEVICE_COMMAND_TOPICS.get(device_id)

        if target_topic is None:
            raise ValueError("Unknown or unauthorized target device")

        config = DEVICE_SHADOWS[device_id]

        command = command_data.get("command")

        if command != config["command"]:
            raise ValueError("Unsupported command")

        value = command_data.get("value")

        if not isinstance(value, bool):
            raise ValueError("Command value must be a boolean")

        # 1. Update desired state
        SHADOW_STATE[device_id]["desired"] = {
            config["property"]: value
        }

        # 2. Publish updated Device Shadow
        update_device_shadow(client, device_id)

        # 3. Forward command to the device
        result = client.publish(
            target_topic,
            json.dumps(command_data),
            qos=1
        )

        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            print("Command forwarded successfully!")
            print("Device:", device_id)
            print("Destination:", target_topic)
            print("Desired value:", value)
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

def update_reported_shadow(client, device_id, values):

    if device_id not in DEVICE_SHADOWS:
        return

    config = DEVICE_SHADOWS[device_id]
    property_name = config["property"]

    if property_name not in values:
        return

    reported_value = values[property_name]

    if not isinstance(reported_value, bool):
        print("Invalid reported shadow value:", device_id)
        return

    SHADOW_STATE[device_id]["reported"] = {
        property_name: reported_value
    }

    print("Reported state received:", device_id, reported_value)

    update_device_shadow(client, device_id)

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

    # Restore retained Device Shadow messages
    shadow_topics = {
        config["topic"]: device_id
        for device_id, config in DEVICE_SHADOWS.items()
    }

    if msg.topic in shadow_topics:
        try:
            shadow_data = json.loads(msg.payload.decode("utf-8"))
            device_id = shadow_topics[msg.topic]

            if not isinstance(shadow_data, dict):
                raise ValueError("Shadow must be a JSON object")

            if shadow_data.get("device_id") != device_id:
                raise ValueError("Shadow device_id mismatch")

            for key in ("desired", "reported", "delta"):
                value = shadow_data.get(key, {})

                if not isinstance(value, dict):
                    raise ValueError("Invalid Shadow field: " + key)

                SHADOW_STATE[device_id][key] = value

            status = shadow_data.get("status", "unknown")

            if status not in ("unknown", "pending", "synced", "timeout"):
                raise ValueError("Invalid Shadow status")

            SHADOW_STATE[device_id]["status"] = status
            print("Restored retained Shadow:", device_id)

        except Exception as error:
            print("Shadow restoration error:", error)

        return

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

            # Update Device Shadow from actual device state
            update_reported_shadow(
                client,
                data["device_id"],
                data["values"]
            )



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

    # Start connection asynchronously
    client.connect_async(BROKER, PORT, 60)

    # Keep running and retry the initial connection
    # with exponential backoff
    client.loop_forever(retry_first_connection=True)

except KeyboardInterrupt:

    print("\nStopping Gateway...")

finally:

    client.disconnect()

    print("Gateway disconnected.")
