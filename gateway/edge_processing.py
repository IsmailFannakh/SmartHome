
from collections import defaultdict, deque
from math import isfinite


# ==========================================
# EDGE PROCESSING CONFIGURATION
# ==========================================

MIN_TEMPERATURE = -10.0
MAX_TEMPERATURE = 60.0

WINDOW_SIZE = 5
CHANGE_THRESHOLD = 0.5


# Store the last 5 temperature measurements per device
temperature_windows = defaultdict(
    lambda: deque(maxlen=WINDOW_SIZE)
)

# Last temperature average sent to the platform
last_sent_temperature = {}

# Last non-temperature values sent to the platform
last_sent_other_values = {}


# ==========================================
# OUTLIER FILTERING + SLIDING WINDOW
# ==========================================

def process_edge_message(message):

    # Only process state messages
    if message.get("message_type") != "state":
        return message

    device_id = message.get("device_id")
    values = message.get("data")

    if not isinstance(values, dict):
        print("Edge: Invalid state data.")
        return None

    # Other devices without temperature pass unchanged
    if "temperature" not in values:
        return message

    raw_temperature = values["temperature"]

    # Validate temperature type
    if (
        isinstance(raw_temperature, bool)
        or not isinstance(raw_temperature, (int, float))
        or not isfinite(raw_temperature)
    ):
        print("Edge: Invalid temperature rejected.")
        return None

    # Detect outliers
    if not MIN_TEMPERATURE <= raw_temperature <= MAX_TEMPERATURE:
        print(
            f"Edge: Outlier rejected: {raw_temperature}°C"
        )
        return None

    # Add valid measurement to sliding window
    window = temperature_windows[device_id]
    window.append(float(raw_temperature))

    # Calculate moving average
    average_temperature = sum(window) / len(window)
    average_temperature = round(average_temperature, 2)

    # Prepare non-temperature values
    other_values = {
        key: value
        for key, value in values.items()
        if key != "temperature"
    }

    previous_average = last_sent_temperature.get(device_id)
    previous_other_values = last_sent_other_values.get(device_id)

    # First measurement must be sent
    if previous_average is None:
        should_send = True

    else:
        temperature_changed = (
            abs(average_temperature - previous_average)
            >= CHANGE_THRESHOLD
        )

        other_values_changed = (
            other_values != previous_other_values
        )

        should_send = (
            temperature_changed or other_values_changed
        )

    # Ignore insignificant changes
    if not should_send:
        print(
            f"Edge: No significant change for {device_id}. "
            f"Average = {average_temperature}°C"
        )
        return None

    # Replace raw temperature with moving average
    filtered_message = {
        **message,
        "data": {
            **values,
            "temperature": average_temperature
        }
    }

    # Update last sent values
    last_sent_temperature[device_id] = average_temperature
    last_sent_other_values[device_id] = other_values.copy()

    print(
        f"Edge: Accepted {device_id} | "
        f"Raw = {raw_temperature}°C | "
        f"Moving average = {average_temperature}°C"
    )

    return filtered_message
