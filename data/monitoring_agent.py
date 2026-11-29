
import pandas as pd
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "equipment_sensor_data.csv"

def monitor_equipment():
    df = pd.read_csv(DATA_FILE)

    print("\n===== FLOWNEX EQUIPMENT MONITORING =====")

    summary = df.groupby("asset_id").agg(
        total_records=("asset_id", "count"),
        avg_temperature=("temperature", "mean"),
        avg_vibration=("vibration", "mean"),
        avg_pressure=("pressure", "mean")
    ).round(2)

    print("\nEQUIPMENT SUMMARY:")
    print(summary)

        print("\nEQUIPMENT STATUS:")

    risk_file = DATA_FILE.parent / "risk_assessment.csv"
    risk_df = pd.read_csv(risk_file)
    risk_lookup = risk_df.set_index("asset_id")["risk_level"].to_dict()

    for asset_id, group in df.groupby("asset_id"):
        avg_temp = group["temperature"].mean()
        avg_vibration = group["vibration"].mean()

        if avg_temp > 75 or avg_vibration > 6:
            status = "INVESTIGATION REQUIRED"
        else:
            status = "NORMAL"

        risk_level = risk_lookup.get(asset_id, "UNKNOWN")

        print(
            f"{asset_id}: Sensor Status = {status} | "
            f"Risk Level = {risk_level}"
        )
if __name__ == "__main__":
    monitor_equipment()
