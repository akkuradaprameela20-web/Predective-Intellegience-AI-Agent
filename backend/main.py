import os
from fastapi import Depends
from security import hash_password, verify_password, create_token, get_current_user, require_admin
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal, Optional
from pathlib import Path
import sqlite3


app = FastAPI(
    title="FlowNex Industrial AI",
    description="Predictive Maintenance and Production Scheduling System",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "database" / "flownex.db"


# -----------------------------------------
# APPROVAL REQUEST MODEL
# -----------------------------------------

class ApprovalReview(BaseModel):
    approval_status: Literal["APPROVED", "REJECTED"]
    reviewer: str = Field(min_length=2, max_length=100)
    review_comment: Optional[str] = Field(
        default=None,
        max_length=500
    )


# -----------------------------------------
# DATABASE CONNECTION
# -----------------------------------------

def get_db_connection():
    if not DATABASE_PATH.exists():
        raise HTTPException(
            status_code=500,
            detail="FlowNex database not found"
        )

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=30
    )
    connection.row_factory = sqlite3.Row
    return connection


def read_table(table_name):
    allowed_tables = {
        "equipment",
        "sensor_readings",
        "anomalies",
        "alerts",
        "maintenance_schedules",
        "forecasts",
        "risk_assessments",
        "recommendations"
    }

    if table_name not in allowed_tables:
        raise ValueError("Invalid database table")

    connection = get_db_connection()

    try:
        cursor = connection.cursor()
        cursor.execute(f"SELECT * FROM {table_name}")
        return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()


# -----------------------------------------
# HOME
# -----------------------------------------

@app.get("/")
def home():
    return {
        "message": "FlowNex Industrial AI Backend Running!",
        "status": "success",
        "database": "SQLite Connected"
    }


# -----------------------------------------
# HEALTH
# -----------------------------------------

@app.get("/health")
def health():
    try:
        connection = get_db_connection()
        connection.execute("SELECT 1")
        connection.close()

        return {
            "application": "Predictive Maintenance System",
            "status": "healthy",
            "database": "connected"
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Database connection failed: {error}"
        )


# -----------------------------------------
# EQUIPMENT
# -----------------------------------------

@app.get("/equipment")
def equipment():
    risk_data = read_table("risk_assessments")

    return {
        "equipment": [
            {
                "id": row["asset_id"],
                "risk_score": row["risk_score"],
                "risk_level": row["risk_level"],
                "anomaly_count": row["anomaly_count"]
            }
            for row in risk_data
        ]
    }


# -----------------------------------------
# FORECAST
# -----------------------------------------

@app.get("/forecast")
def forecast():
    return {
        "forecasts": read_table("forecasts")
    }


# -----------------------------------------
# ANOMALIES
# -----------------------------------------

@app.get("/anomalies")
def anomalies():
    return {
        "anomalies": read_table("anomalies")
    }


# -----------------------------------------
# MAINTENANCE SCHEDULE
# -----------------------------------------

@app.get("/schedule")
def schedule():
    return {
        "schedule": read_table("maintenance_schedules")
    }


# -----------------------------------------
# DASHBOARD
# -----------------------------------------

@app.get("/dashboard")
def dashboard():
    equipment_data = read_table("risk_assessments")
    sensor_data = read_table("sensor_readings")
    anomalies_data = read_table("anomalies")
    forecast_data = read_table("forecasts")
    schedule_data = read_table("maintenance_schedules")

    latest_sensor_data = {}

    for item in sensor_data:
        asset_id = item.get("asset_id")

        if asset_id:
            current_hour = float(item.get("hour") or 0)

            if (
                asset_id not in latest_sensor_data
                or current_hour > latest_sensor_data[asset_id]["hour"]
            ):
                latest_sensor_data[asset_id] = {
                    "hour": current_hour,
                    "production_line": item.get(
                        "production_line", "UNKNOWN"
                    ),
                    "temperature": float(
                        item.get("temperature") or 0
                    ),
                    "vibration": float(
                        item.get("vibration") or 0
                    )
                }

    for equipment_item in equipment_data:
        asset_id = equipment_item.get("asset_id")
        sensor = latest_sensor_data.get(asset_id)

        if sensor:
            equipment_item["production_line"] = sensor[
                "production_line"
            ]

            equipment_item["hour"] = sensor["hour"]
            equipment_item["temperature"] = sensor["temperature"]
            equipment_item["vibration"] = sensor["vibration"]

            if (
                sensor["temperature"] > 75
                or sensor["vibration"] > 6
            ):
                equipment_item["sensor_status"] = "WARNING"
            else:
                equipment_item["sensor_status"] = "NORMAL"

        else:
            equipment_item["production_line"] = "UNKNOWN"
            equipment_item["sensor_status"] = "UNKNOWN"

    risk_lookup = {
        item["asset_id"]: item.get("risk_level", "UNKNOWN")
        for item in equipment_data
    }

    for item in schedule_data:
        item["risk_level"] = risk_lookup.get(
            item.get("asset_id"), "UNKNOWN"
        )

    return {
        "total_equipment": len(equipment_data),

        "total_anomalies": sum(
            1 for item in anomalies_data
            if int(item.get("anomaly_result") or 1) == -1
        ),

        "total_forecasts": len(forecast_data),

        "maintenance_proposals": sum(
            1 for item in schedule_data
            if str(item.get("schedule_status", "")).startswith(
                "PROPOSED"
            )
        ),

        "blocked_maintenance": sum(
            1 for item in schedule_data
            if str(item.get("schedule_status", "")).startswith(
                "BLOCKED"
            )
        ),

        "equipment": equipment_data,
        "schedule": schedule_data
    }


# -----------------------------------------
# ALERTS
# -----------------------------------------


@app.get("/alerts")
def get_alerts():
    alerts_data = read_table("alerts")
    sensor_data = read_table("sensor_readings")

    # Get latest sensor reading for every equipment
    latest_sensor_data = {}

    for sensor in sensor_data:
        asset_id = sensor.get("asset_id")

        if asset_id not in latest_sensor_data:
            latest_sensor_data[asset_id] = sensor
        elif float(sensor.get("hour") or 0) > float(
            latest_sensor_data[asset_id].get("hour") or 0
        ):
            latest_sensor_data[asset_id] = sensor

    # Attach latest sensor readings to existing alert records
    updated_alerts = []

    for item in alerts_data:
        alert_item = dict(item)

        latest_sensor = latest_sensor_data.get(
            item.get("asset_id")
        )

        if latest_sensor:
            alert_item["temperature"] = latest_sensor.get(
                "temperature"
            )
            alert_item["vibration"] = latest_sensor.get(
                "vibration"
            )
            alert_item["hour"] = latest_sensor.get("hour")
            alert_item["production_line"] = latest_sensor.get(
                "production_line"
            )

        alert_item["alert_status"] = item.get(
            "alert_status",
            item.get("status", "UNKNOWN")
        )

        updated_alerts.append(alert_item)

    return {
        "total_alerts": len(updated_alerts),
        "critical_alerts": sum(
            1 for item in updated_alerts
            if item.get("severity") == "CRITICAL"
        ),
        "warning_alerts": sum(
            1 for item in updated_alerts
            if item.get("severity") == "WARNING"
        ),
        "alerts": updated_alerts
    }


# -----------------------------------------
# AI RECOMMENDATIONS
# -----------------------------------------

@app.get("/recommendations")
def recommendations():
    recommendation_data = read_table("recommendations")

    return {
        "status": "success",
        "total_recommendations": len(recommendation_data),
        "recommendations": recommendation_data
    }


# =========================================
# PHASE 8 - HUMAN APPROVAL WORKFLOW
# =========================================


# -----------------------------------------
# 1. SYNCHRONIZE MAINTENANCE PROPOSALS
# -----------------------------------------

@app.post("/approvals/sync", dependencies=[Depends(require_admin)])
def sync_approvals():
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                asset_id,
                technician,
                risk_score,
                priority,
                spare_part,
                schedule_status
            FROM maintenance_schedules
            WHERE schedule_status LIKE 'PROPOSED%'
        """)

        proposals = cursor.fetchall()

        created_count = 0
        existing_count = 0

        for proposal in proposals:

            cursor.execute("""
                SELECT id
                FROM maintenance_approvals
                WHERE asset_id = ?
                LIMIT 1
            """, (proposal["asset_id"],))

            existing = cursor.fetchone()

            if existing:
                existing_count += 1
                continue

            cursor.execute("""
                INSERT INTO maintenance_approvals (
                    asset_id,
                    technician,
                    risk_level,
                    risk_score,
                    spare_part,
                    approval_status
                )
                SELECT
                    ?,
                    ?,
                    COALESCE(
                        (
                            SELECT risk_level
                            FROM risk_assessments
                            WHERE asset_id = ?
                        ),
                        'UNKNOWN'
                    ),
                    ?,
                    ?,
                    'PENDING'
            """, (
                proposal["asset_id"],
                proposal["technician"],
                proposal["asset_id"],
                proposal["risk_score"],
                proposal["spare_part"]
            ))

            created_count += 1

        connection.commit()

        return {
            "status": "success",
            "message": "Maintenance proposals synchronized",
            "new_approvals": created_count,
            "existing_records": existing_count
        }

    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Approval synchronization failed: {error}"
        )

    finally:
        connection.close()


# -----------------------------------------
# 2. GET ALL APPROVALS
# -----------------------------------------

@app.get("/approvals")
def get_approvals():
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM maintenance_approvals
            ORDER BY id DESC
        """)

        approvals = [
            dict(row)
            for row in cursor.fetchall()
        ]

        cursor.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(
                    CASE WHEN approval_status = 'PENDING'
                    THEN 1 ELSE 0 END
                ) AS pending,
                SUM(
                    CASE WHEN approval_status = 'APPROVED'
                    THEN 1 ELSE 0 END
                ) AS approved,
                SUM(
                    CASE WHEN approval_status = 'REJECTED'
                    THEN 1 ELSE 0 END
                ) AS rejected
            FROM maintenance_approvals
        """)

        summary = dict(cursor.fetchone())

        for key in ["pending", "approved", "rejected"]:
            summary[key] = summary[key] or 0

        return {
            "status": "success",
            "summary": summary,
            "total_approvals": len(approvals),
            "approvals": approvals
        }

    finally:
        connection.close()


# -----------------------------------------
# 3. APPROVE OR REJECT
# -----------------------------------------

@app.put("/approvals/{approval_id}/review", dependencies=[Depends(require_admin)])
def review_approval(
    approval_id: int,
    request: ApprovalReview
):
    reviewer = request.reviewer.strip()

    if not reviewer:
        raise HTTPException(
            status_code=422,
            detail="Reviewer name cannot be empty"
        )

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM maintenance_approvals
            WHERE id = ?
        """, (approval_id,))

        approval = cursor.fetchone()

        if not approval:
            raise HTTPException(
                status_code=404,
                detail="Approval record not found"
            )

        if approval["approval_status"] != "PENDING":
            raise HTTPException(
                status_code=409,
                detail="This approval has already been reviewed"
            )

        cursor.execute("""
            UPDATE maintenance_approvals
            SET
                approval_status = ?,
                reviewer = ?,
                review_comment = ?,
                reviewed_at = CURRENT_TIMESTAMP
            WHERE id = ?
            AND approval_status = 'PENDING'
        """, (
            request.approval_status,
            reviewer,
            request.review_comment,
            approval_id
        ))

        if cursor.rowcount != 1:
            raise HTTPException(
                status_code=409,
                detail="Approval was already reviewed"
            )

        connection.commit()

        return {
            "status": "success",
            "message": f"Maintenance proposal {request.approval_status.lower()} successfully",
            "approval_id": approval_id,
            "asset_id": approval["asset_id"],
            "approval_status": request.approval_status,
            "reviewer": reviewer
        }

    except HTTPException:
        connection.rollback()
        raise

    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Approval review failed: {error}"
        )

    finally:
        connection.close()

# -----------------------------------------
# AUTHENTICATION DATABASE
# -----------------------------------------

def initialize_auth():
    connection = get_db_connection()
    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('ADMIN', 'VIEWER')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        admin_password = os.getenv("FLOWNEX_ADMIN_PASSWORD")

        if admin_password:
            existing = connection.execute(
                "SELECT id FROM users WHERE username = ?",
                ("admin",)
            ).fetchone()

            if not existing:
                connection.execute(
                    """INSERT INTO users (username, password_hash, role)
                       VALUES (?, ?, ?)""",
                    ("admin", hash_password(admin_password), "ADMIN")
                )

        connection.commit()
    finally:
        connection.close()


initialize_auth()


class LoginRequest(BaseModel):
    username: str
    password: str


class CreateViewerRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=100)


@app.post("/auth/login")
def login(request: LoginRequest):
    connection = get_db_connection()
    try:
        user = connection.execute(
            "SELECT * FROM users WHERE username = ?",
            (request.username.strip(),)
        ).fetchone()

        if not user or not verify_password(
            request.password, user["password_hash"]
        ):
            raise HTTPException(
                status_code=401,
                detail="Incorrect username or password"
            )

        token = create_token(user["username"], user["role"])

        return {
            "access_token": token,
            "token_type": "bearer",
            "username": user["username"],
            "role": user["role"]
        }
    finally:
        connection.close()


@app.get("/auth/me")
def get_me(user=Depends(get_current_user)):
    return user


@app.post("/auth/create-viewer")
def create_viewer(
    request: CreateViewerRequest,
    admin=Depends(require_admin)
):
    connection = get_db_connection()
    try:
        connection.execute(
            """INSERT INTO users (username, password_hash, role)
               VALUES (?, ?, 'VIEWER')""",
            (request.username.strip(), hash_password(request.password))
        )
        connection.commit()
        return {"status": "success", "message": "Viewer created"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Username already exists")
    finally:
        connection.close()
