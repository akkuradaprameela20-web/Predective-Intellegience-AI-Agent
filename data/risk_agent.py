
import pandas as pd
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "anomaly_results.csv"

def assess_risk():
    df = pd.read_csv(DATA_FILE)

    results = []

    for asset_id, group in df.groupby("asset_id"):
        avg_temp = group["temperature"].mean()
        avg_vibration = group["vibration"].mean()

        anomaly_count = (group["anomaly_result"] == -1).sum()
        total_records = len(group)

        anomaly_rate = anomaly_count / total_records

        # Explainable prototype risk score
        temperature_score = min(max((avg_temp - 40) / 50 * 30, 0), 30)
        vibration_score = min(avg_vibration / 8 * 30, 30)
        anomaly_score = min(anomaly_rate / 0.10 * 40, 40)

        risk_score = round(
            temperature_score + vibration_score + anomaly_score, 2
        )

        if risk_score >= 70:
    risk_level = "HIGH"
elif risk_score >= 40:
    risk_level = "MEDIUM"
else:
    risk_level = "LOW"

        results.append({
            "asset_id": asset_id,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "anomaly_count": int(anomaly_count)
        })

    result_df = pd.DataFrame(results)

    print("\n===== FLOWNEX FAILURE RISK ASSESSMENT =====")
    print(result_df.to_string(index=False))

    output_file = DATA_FILE.parent / "risk_assessment.csv"
    result_df.to_csv(output_file, index=False)

    print("\nRisk assessment saved to:", output_file)

if __name__ == "__main__":
    assess_risk()
