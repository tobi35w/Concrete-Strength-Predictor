"""Data acquisition module for the Concrete Compressive Strength Predictor.

Assigned To:
    Member 1: Emezue Chukwuebuka Daniel (24/2672) — Project Lead & Data Acquisition
Dependencies:
    None (Project Kickoff)
"""

from __future__ import annotations

from pathlib import Path
import urllib.request
import pandas as pd

DATASET_URL = (
    "https://raw.githubusercontent.com/stedy/"
    "Machine-Learning-with-R-datasets/master/concrete.csv"
)

EXPECTED_COLUMNS = [
    "cement",
    "slag",
    "ash",
    "water",
    "superplastic",
    "coarseagg",
    "fineagg",
    "age",
    "strength",
]

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_PATH = PROJECT_ROOT / "dataset" / "Concrete_Data.xls"


def load_concrete_data(data_path: Path | str = DEFAULT_DATA_PATH) -> pd.DataFrame:
    """Load the UCI Concrete Compressive Strength dataset from dataset/Concrete_Data.xls.

    Falls back to downloading the CSV mirror if the local .xls file is absent.
    Standardizes the 9 columns and validates shape and numeric types.
    """
    path = Path(data_path)

    if path.exists() and path.suffix.lower() in {".xls", ".xlsx"}:
        df = pd.read_excel(path, engine="xlrd")
    elif path.exists():
        df = pd.read_csv(path)
    else:
        csv_fallback = PROJECT_ROOT / "dataset" / "concrete_data.csv"
        csv_fallback.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(DATASET_URL, csv_fallback)
        df = pd.read_csv(csv_fallback)

    if len(df.columns) != len(EXPECTED_COLUMNS):
        raise ValueError(
            f"Unexpected column count ({len(df.columns)}) in dataset; expected 9."
        )

    df.columns = EXPECTED_COLUMNS

    if df.shape[0] < 1000:
        raise ValueError(f"Expected >= 1000 rows, found {df.shape[0]}.")

    for col in EXPECTED_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="raise")
        if df[col].isna().all():
            raise ValueError(f"Column '{col}' is entirely null.")

    return df


if __name__ == "__main__":
    data = load_concrete_data()
    print(f"Loaded dataset with shape: {data.shape}")
    print(data.head())
