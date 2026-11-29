
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DB = ROOT / "database" / "flownex.db"

def read_csv(filename):
    path = DATA / filename
    with path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def migrate():
    connection = sqlite3.connect(DB)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS equipment (
                asset_id TEXT PRIMARY KEY,
                production_line TEXT
            )
        """)

        schemas = {
            "sensor_readings": {
                "hour": "REAL",
                "asset_id": "TEXT",
                "production_line": "TEXT",
                "temperature": "REAL",
                "vibration": "REAL",
                "pressure": "REAL",
                "rpm": "REAL",
                "operating_state": "TEXT"
            },
            "anomalies": {
                "hour": "REAL",
                "asset_id": "TEXT",
                "production_line": "TEXT",
                "temperature": "REAL",
                "vibration": "REAL",
                "pressure": "REAL",
                "rpm": "REAL",
                "operating_state": "TEXT",
                "anomaly_result": "INTEGER"
            },
            "alerts": {
                "asset_id": "TEXT",
                "hour": "REAL",
                "production_line": "TEXT",
                "alert_type": "TEXT",
                "severity": "TEXT",
                "temperature": "REAL",
                "vibration": "REAL",
                "alert_status": "TEXT",
                "generated_at": "TEXT"
            },
            "maintenance_schedules": {
                "asset_id": "TEXT",
                "risk_score": "REAL",
                "priority": "TEXT",
                "spare_part": "TEXT",
                "technician": "TEXT",
                "schedule_status": "TEXT"
            },
            "forecasts": {
                "asset_id": "TEXT",
                "sensor": "TEXT",
                "predicted_next_value": "REAL"
            },
            "risk_assessments": {
                "asset_id": "TEXT",
                "risk_score": "REAL",
                "risk_level": "TEXT",
                "anomaly_count": "INTEGER"
            },
            "recommendations": {
                "asset_id": "TEXT",
                "risk_level": "TEXT",
                "risk_score": "REAL",
                "recommendation": "TEXT",
                "recommended_action": "TEXT"
            }
        }

        # Create tables and add missing columns
        # Existing tables are preserved.
        for table, columns in schemas.items():
            cursor.execute(
                f"CREATE TABLE IF NOT EXISTS {table} (id INTEGER PRIMARY KEY AUTOINCREMENT)"
            )

            existing = {
                row["name"]
                for row in cursor.execute(
                    f"PRAGMA table_info({table})"
                ).fetchall()
            }

            for column, data_type in columns.items():
                if column not in existing:
                    cursor.execute(
                        f"ALTER TABLE {table} ADD COLUMN {column} {data_type}"
                    )

        # Prevent accidental duplicate imports.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS migration_log (
                migration_name TEXT PRIMARY KEY,
                imported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        migration_name = "initial_csv_import"

        already_imported = cursor.execute(
            "SELECT migration_name FROM migration_log WHERE migration_name = ?",
            (migration_name,)
        ).fetchone()

        if already_imported:
            raise RuntimeError(
                "CSV migration already completed. Import skipped."
            )

        # Read all source files
        sensor_data = read_csv("equipment_sensor_data.csv")
        anomaly_data = read_csv("anomaly_results.csv")
        alert_data = read_csv("equipment_alerts.csv")
        schedule_data = read_csv("maintenance_schedule.csv")
        forecast_data = read_csv("forecast_results.csv")
        risk_data = read_csv("risk_assessment.csv")
        recommendation_data = read_csv("ai_recommendations.csv")

        # Clear only the destination tables before first import.
        # Source CSV files are never modified.
        for table in schemas:
            cursor.execute(f"DELETE FROM {table}")

        cursor.execute("DELETE FROM equipment")

        # Equipment
        for row in sensor_data:
            cursor.execute("""
                INSERT OR IGNORE INTO equipment
                (asset_id, production_line)
                VALUES (?, ?)
            """, (
                row["asset_id"],
                row["production_line"]
            ))

        # Sensor readings
        cursor.executemany("""
            INSERT INTO sensor_readings
            (hour, asset_id, production_line, temperature,
             vibration, pressure, rpm, operating_state)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                r["hour"], r["asset_id"], r["production_line"],
                r["temperature"], r["vibration"], r["pressure"],
                r["rpm"], r["operating_state"]
            )
            for r in sensor_data
        ])

        # Anomaly records
        cursor.executemany("""
            INSERT INTO anomalies
            (hour, asset_id, production_line, temperature,
             vibration, pressure, rpm, operating_state, anomaly_result)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                r["hour"], r["asset_id"], r["production_line"],
                r["temperature"], r["vibration"], r["pressure"],
                r["rpm"], r["operating_state"], r["anomaly_result"]
            )
            for r in anomaly_data
        ])

        # Equipment alerts
        cursor.executemany("""
            INSERT INTO alerts
            (asset_id, hour, production_line, alert_type, severity,
             temperature, vibration, alert_status, generated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                r["asset_id"], r["hour"], r["production_line"],
                r["alert_type"], r["severity"], r["temperature"],
                r["vibration"], r["alert_status"], r["generated_at"]
            )
            for r in alert_data
        ])

        # Maintenance schedules
        cursor.executemany("""
            INSERT INTO maintenance_schedules
            (asset_id, risk_score, priority, spare_part,
             technician, schedule_status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (
                r["asset_id"], r["risk_score"], r["priority"],
                r["spare_part"], r["technician"], r["schedule_status"]
            )
            for r in schedule_data
        ])

        # Forecasts
        cursor.executemany("""
            INSERT INTO forecasts
            (asset_id, sensor, predicted_next_value)
            VALUES (?, ?, ?)
        """, [
            (r["asset_id"], r["sensor"], r["predicted_next_value"])
            for r in forecast_data
        ])

        # Risk assessments
        cursor.executemany("""
            INSERT INTO risk_assessments
            (asset_id, risk_score, risk_level, anomaly_count)
            VALUES (?, ?, ?, ?)
        """, [
            (
                r["asset_id"], r["risk_score"],
                r["risk_level"], r["anomaly_count"]
            )
            for r in risk_data
        ])

        # AI recommendations
        cursor.executemany("""
            INSERT INTO recommendations
            (asset_id, risk_level, risk_score,
             recommendation, recommended_action)
            VALUES (?, ?, ?, ?, ?)
        """, [
            (
                r["asset_id"], r["risk_level"], r["risk_score"],
                r["recommendation"], r["recommended_action"]
            )
            for r in recommendation_data
        ])

        cursor.execute(
            "INSERT INTO migration_log (migration_name) VALUES (?)",
            (migration_name,)
        )

        connection.commit()

        print("\nFLOWNEX CSV MIGRATION SUCCESSFUL")
        print("--------------------------------")

        for table in ["equipment"] + list(schemas.keys()):
            count = cursor.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count} records")

        print("\nDatabase:", DB)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    migrate()
