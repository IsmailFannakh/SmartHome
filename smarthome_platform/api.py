import sqlite3
import json
from pathlib import Path
from fastapi import FastAPI

app = FastAPI(
    title="SmartHome API",
    description="API for SmartHome IoT Platform",
    version="1.0"
)


DB_PATH = Path(__file__).parent.parent / "database" / "smarthome.db"


@app.get("/")
def home():
    return {"message": "SmartHome API is running!"}


@app.get("/devices/latest")
def get_latest_data():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT device_id, device_type, message_type, data, timestamp
        FROM sensor_data
        WHERE id IN (
            SELECT MAX(id)
            FROM sensor_data
            GROUP BY device_id, message_type
        )
        ORDER BY device_id
    """)

    results = cursor.fetchall()
    connection.close()

    devices = []

    for row in results:
        devices.append({
            "device_id": row[0],
            "device_type": row[1],
            "message_type": row[2],
            "data": json.loads(row[3]),
            "timestamp": row[4]
        })

    return devices

@app.get("/devices/{device_id}/history")
def get_device_history(device_id: str, limit: int = 20):

    limit = max(1, min(limit, 100))

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT device_type, message_type, data, timestamp
        FROM sensor_data
        WHERE device_id = ?
        ORDER BY id DESC
        LIMIT ?
    """, (device_id, limit))

    results = cursor.fetchall()
    connection.close()

    history = []

    for row in results:
        history.append({
            "device_type": row[0],
            "message_type": row[1],
            "data": json.loads(row[2]),
            "timestamp": row[3]
        })

    return {
        "device_id": device_id,
        "count": len(history),
        "history": history
    }

@app.get("/devices/door_01/statistics")
def get_door_statistics():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            SUM(CASE
                WHEN json_extract(data, '$.value') = 1 THEN 1
                ELSE 0
            END),
            SUM(CASE
                WHEN json_extract(data, '$.value') = 0 THEN 1
                ELSE 0
            END)
        FROM sensor_data
        WHERE device_id = 'door_01'
        AND message_type = 'event'
    """)

    result = cursor.fetchone()
    connection.close()

    return {
        "device_id": "door_01",
        "openings": result[0] or 0,
        "closings": result[1] or 0
    }


