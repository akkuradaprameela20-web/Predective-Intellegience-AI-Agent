
from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_ROOT / "data"


def test_sensor_dataset_exists():
    file_path = DATA_FOLDER / "equipment_sensor_data.csv"
    assert file_path.exists()


def test_sensor_dataset_has_records():
    file_path = DATA_FOLDER / "equipment_sensor_data.csv"
    df = pd.read_csv(file_path)

    assert len(df) > 0


def test_sensor_dataset_has_required_columns():
    file_path = DATA_FOLDER / "equipment_sensor_data.csv"
    df = pd.read_csv(file_path)

    required_columns = [
        "asset_id",
        "production_line",
        "temperature",
        "vibration",
        "pressure"
    ]

    for column in required_columns:
        assert column in df.columns
