
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

assets = [
    ("CNC-01", "Line-1"),
    ("CNC-02", "Line-1"),
    ("COMP-01", "Line-1"),
    ("CONV-01", "Line-2"),
    ("PUMP-01", "Line-2"),
]

sensor_rows = []
start_time = datetime(2026, 11, 1, 0, 0)

for asset_id, line in assets:
    for hour in range(14 * 24):
        timestamp = start_time + timedelta(hours=hour)

        state = "normal"
        temperature = random.uniform(45, 65)
        vibration = random.uniform(1.0, 3.0)
        pressure = random.uniform(5.0, 8.0)
        rpm = random.uniform(1000, 1800)
        current = random.uniform(5.0, 12.0)
        sensor_fault = False
        maintenance_flag = False

        # Idle periods
        if hour % 24 in range(0, 5):
            state = "idle"
            rpm = 0
            current = 0

        # Gradual deterioration
        elif hour % 24 in range(10, 16):
            state = "deterioration"
            temperature += 15
            vibration += 2.5

        # Anomaly events
        elif hour % 72 in range(40, 43):
            state = "anomaly"
            temperature += 35
            vibration += 5
            current += 8

        # Sensor failure
        if hour % 120 in range(80, 83):
            state = "sensor_failure"
            sensor_fault = True
            temperature = None

        # Scheduled maintenance
        if hour % 168 in range(100, 103):
            state = "maintenance"
            maintenance_flag = True
            rpm = 0
            current = 0

        # Post-maintenance operation
        if hour % 168 in range(103, 106):
            state = "post_maintenance"
            temperature = random.uniform(40, 55)
            vibration = random.uniform(0.5, 1.5)

        sensor_rows.append({
            "timestamp": timestamp.isoformat(),
            "asset_id": asset_id,
            "production_line": line,
            "temperature": round(temperature, 2) if temperature is not None else "",
            "vibration": round(vibration, 2),
            "pressure": round(pressure, 2),
            "rpm": round(rpm, 2),
            "current": round(current, 2),
            "operating_state": state,
            "sensor_fault": sensor_fault,
            "maintenance_flag": maintenance_flag
        })

def save_csv(filename, rows):
    if not rows:
        return
    with open(DATA_DIR / filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

save_csv("equipment_sensor_data.csv", sensor_rows)

orders = [
    {"order_id": "ORD-001", "line": "Line-1", "quantity": 500, "priority": "high", "due_date": "2026-11-29"},
    {"order_id": "ORD-002", "line": "Line-2", "quantity": 300, "priority": "medium", "due_date": "2026-11-30"},
    {"order_id": "ORD-003", "line": "Line-1", "quantity": 200, "priority": "low", "due_date": "2026-12-01"},
]
save_csv("production_orders.csv", orders)

technicians = [
    {"technician_id": "TECH-01", "skill": "CNC", "available_hours": 8},
    {"technician_id": "TECH-02", "skill": "Electrical", "available_hours": 6},
    {"technician_id": "TECH-03", "skill": "Mechanical", "available_hours": 8},
]
save_csv("technicians.csv", technicians)

spares = [
    {"part_id": "PART-001", "part_name": "Bearing", "stock": 10},
    {"part_id": "PART-002", "part_name": "Motor", "stock": 4},
    {"part_id": "PART-003", "part_name": "Filter", "stock": 15},
]
save_csv("spare_parts.csv", spares)

print("Dataset generation completed!")
print("Sensor records:", len(sensor_rows))
print("Equipment assets:", len(assets))
print("Production lines: 2")
print("Files saved in:", DATA_DIR)
