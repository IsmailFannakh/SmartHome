
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone



DB_PATH = Path(__file__).parent / "smarthome.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    return connection



def create_table():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT NOT NULL,
            room TEXT,
            device_type TEXT NOT NULL,
            message_type TEXT NOT NULL,
            topic TEXT NOT NULL,
            data TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

    print("Database table created successfully!")



def save_data(topic, payload):
    try:
        
        if isinstance(payload, bytes):
            payload = payload.decode("utf-8")

        if isinstance(payload, str):
            payload = json.loads(payload)

        
        parts = topic.split("/")

        if len(parts) != 4 or parts[0] != "home":
            raise ValueError("Invalid MQTT topic")

        room = parts[1]
        device_type = parts[2]
        message_type = parts[3]

        device_id = payload.get("device_id")

        if not device_id:
            raise ValueError("Missing device_id")

        
        data = json.dumps(payload.get("values", payload))

      
        timestamp = datetime.now(timezone.utc).isoformat()

       
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO sensor_data (
                device_id,
                room,
                device_type,
                message_type,
                topic,
                data,
                timestamp
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            device_id,
            room,
            device_type,
            message_type,
            topic,
            data,
            timestamp
        ))

        connection.commit()
        connection.close()

        print(f"Data saved: {device_id} - {message_type}")

    except (ValueError, TypeError, json.JSONDecodeError) as error:
        print("Could not save MQTT data:", error)



def initialize_database():
    create_table()


if __name__ == "__main__":
    initialize_database()
