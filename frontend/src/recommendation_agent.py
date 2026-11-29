
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

risk_file = DATA_DIR / "risk_assessment.csv"
schedule_file = DATA_DIR / "maintenance_schedule.csv"
output_file = DATA_DIR / "ai_recommendations.csv"


def generate_recommendations():

    risk_df = pd.read_csv(risk_file)
    schedule_df = pd.read_csv(schedule_file)

    recommendations = []

    for _, equipment in risk_df.iterrows():

        asset_id = equipment["asset_id"]
        risk_level = equipment["risk_level"]
        risk_score = equipment["risk_score"]

        schedule = schedule_df[
            schedule_df["asset_id"] == asset_id
        ]

        if schedule.empty:
            recommendation = "Review maintenance requirements"
            action = "MANUAL REVIEW"

        else:
            status = str(
                schedule.iloc[0]["schedule_status"]
            ).upper()

            if "BLOCK" in status:
                recommendation = (
                    "Maintenance blocked. Check spare parts "
                    "and technician availability."
                )
                action = "RESOURCE CHECK"

            elif risk_level == "HIGH":
                recommendation = (
                    "High risk detected. Prioritize maintenance review."
                )
                action = "HIGH PRIORITY REVIEW"

            else:
                recommendation = (
                    "Monitor equipment and review proposed maintenance schedule."
                )
                action = "MONITOR"

        recommendations.append({
            "asset_id": asset_id,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "recommendation": recommendation,
            "recommended_action": action
        })

    result = pd.DataFrame(recommendations)
    result.to_csv(output_file, index=False)

    print("\n===== FLOWNEX AI RECOMMENDATIONS =====\n")
    print(result.to_string(index=False))
    print("\nSaved:", output_file)


if __name__ == "__main__":
    generate_recommendations()
