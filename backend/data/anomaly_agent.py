
import pandas as pd
from pathlib import Path
from sklearn.ensemble import IsolationForest

DATA_FILE = Path(__file__).parent / "data" / "equipment_sensor_data.csv"

def detect_anomalies():
    df = pd.read_csv(DATA_FILE)

    features = [
        "temperature",
        "vibration",
        "pressure",
        "rpm"
    ]

    model = IsolationForest(
        contamination=0.05,
        random_state=42
    )

    df["anomaly_result"] = model.fit_predict(df[features])

    anomalies = df[df["anomaly_result"] == -1]

    print("\n===== FLOWNEX ANOMALY DETECTION =====")
    print("Total sensor records:", len(df))
    print("Anomalies detected:", len(anomalies))

    print("\nANOMALY DETAILS:")

    if anomalies.empty:
        print("No anomalies detected.")
    else:
        print(
            anomalies[
                ["asset_id", "temperature", "vibration",
                 "pressure", "rpm"]
            ].head(20).to_string(index=False)
        )

    output_file = DATA_FILE.parent / "anomaly_results.csv"
    df.to_csv(output_file, index=False)

    print("\nResults saved to:", output_file)

if __name__ == "__main__":
    detect_anomalies()
