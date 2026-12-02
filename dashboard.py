
import streamlit as st
import requests
from datetime import datetime


st.set_page_config(
    page_title="SmartHome Dashboard",
    page_icon="🏠",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"



st.markdown("""
<style>
    .main-title {
        font-size: 38px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #9CA3AF;
        font-size: 16px;
        margin-bottom: 25px;
    }

    .device-card {
        background-color: #20242D;
        border: 1px solid #343A46;
        border-radius: 15px;
        padding: 22px;
        min-height: 190px;
    }

    .device-icon {
        font-size: 35px;
    }

    .device-name {
        font-size: 19px;
        font-weight: 600;
        margin-top: 10px;
    }

    .device-status {
        font-size: 17px;
        margin-top: 15px;
        font-weight: 600;
    }

    .device-detail {
        color: #AAB2C0;
        font-size: 14px;
        margin-top: 8px;
    }
</style>
""", unsafe_allow_html=True)



st.markdown(
    '<div class="main-title">🏠 SmartHome Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Real-time monitoring of your smart home devices</div>',
    unsafe_allow_html=True
)


try:
    response = requests.get(
        f"{API_URL}/devices/latest",
        timeout=5
    )
    response.raise_for_status()
    devices = response.json()

    st.success("🟢 Connected to SmartHome API")

except requests.RequestException:
    st.error("🔴 Unable to connect to SmartHome API.")
    st.info("Make sure your FastAPI server is running.")
    st.stop()



organized = {}

for device in devices:
    device_id = device.get("device_id")
    message_type = device.get("message_type")

    if device_id:
        organized.setdefault(device_id, {})

       
        if message_type == "state" or "data" not in organized[device_id]:
            organized[device_id]["data"] = device.get("data", {})
            organized[device_id]["timestamp"] = device.get("timestamp")
            organized[device_id]["device_type"] = device.get("device_type")



st.subheader("📊 Device Overview")

def show_card(icon, name, status, detail, color):
    st.markdown(f"""
        <div class="device-card">
            <div class="device-icon">{icon}</div>
            <div class="device-name">{name}</div>
            <div class="device-status" style="color:{color}">
                {status}
            </div>
            <div class="device-detail">{detail}</div>
        </div>
    """, unsafe_allow_html=True)


columns = st.columns(4)


with columns[0]:
    lamp = organized.get("lamp_01", {}).get("data", {})
    lamp_on = lamp.get("power", False)

    show_card(
        "💡",
        "Smart Lamp",
        "ON" if lamp_on else "OFF",
        "Light is active" if lamp_on else "Light is turned off",
        "#4ADE80" if lamp_on else "#9CA3AF"
    )


with columns[1]:
    thermostat = organized.get("thermostat_01", {}).get("data", {})

    temperature = thermostat.get("temperature", "--")
    target = thermostat.get("target_temperature", "--")
    heating = thermostat.get("heating", False)

    show_card(
        "🌡️",
        "Thermostat",
        f"{temperature} °C",
        f"Target: {target} °C | Heating: {'ON' if heating else 'OFF'}",
        "#F59E0B"
    )


with columns[2]:
    motion = organized.get("motion_01", {}).get("data", {})

    motion_detected = motion.get(
        "motion",
        motion.get("motion_detected", motion.get("detected", False))
    )

    show_card(
        "🚶",
        "Motion Sensor",
        "Motion detected" if motion_detected else "No motion",
        "Movement in the room" if motion_detected else "Room is quiet",
        "#F87171" if motion_detected else "#4ADE80"
    )


with columns[3]:
    door = organized.get("door_01", {}).get("data", {})

    door_open = door.get("door_open", False)

    show_card(
        "🚪",
        "Smart Door",
        "OPEN" if door_open else "CLOSED",
        "Door is open" if door_open else "Door is securely closed",
        "#F87171" if door_open else "#4ADE80"
    )



st.divider()

st.caption(
    f"Last dashboard update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
)

if st.button("🔄 Refresh Dashboard"):
    st.rerun()
