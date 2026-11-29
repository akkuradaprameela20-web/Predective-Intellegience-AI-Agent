
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"

def analyze_production_impact():
    risk_df = pd.read_csv(DATA_DIR / "risk_assessment.csv")

    assets = pd.read_csv(
        DATA_DIR / "equipment_sensor_data.csv"
    )[["asset_id", "production_line"]].drop_duplicates()

    orders = [
        {
            "order_id": "ORD-001",
            "production_line": "Line-1",
            "quantity": 500,
            "priority": "HIGH"
        },
        {
            "order_id": "ORD-002",
            "production_line": "Line-2",
            "quantity": 300,
            "priority": "MEDIUM"
        },
        {
            "order_id": "ORD-003",
            "production_line": "Line-1",
            "quantity": 200,
            "priority": "LOW"
        }
    ]

    machine_data = assets.merge(risk_df, on="asset_id")

    print("\n===== FLOWNEX PRODUCTION IMPACT ANALYSIS =====")

    for order in orders:
        line = order["production_line"]

        line_machines = machine_data[
            machine_data["production_line"] == line
        ]

        high_risk = line_machines[
            line_machines["risk_level"] == "HIGH"
        ]

        medium_risk = line_machines[
            line_machines["risk_level"] == "MEDIUM"
        ]

        if not high_risk.empty:
            impact = "HIGH - Maintenance review required"
        elif not medium_risk.empty:
            impact = "MEDIUM - Monitor equipment"
        else:
            impact = "LOW - No risk flagged"

        print(f"\nOrder: {order['order_id']}")
        print(f"Production Line: {line}")
        print(f"Quantity: {order['quantity']}")
        print(f"Priority: {order['priority']}")
        print(f"Equipment Count: {len(line_machines)}")
        print(f"Production Impact: {impact}")

if __name__ == "__main__":
    analyze_production_impact()
