"""Data acquisition and schema validation module for Concrete IQ.

Assigned To:
    Member 1: Emezue Chukwuebuka Daniel (24/2672) — Project Lead, Configuration & Data Acquisition
Dependencies:
    src/config.py, data/concrete_data.csv (or data/Concrete_Data.xls)
"""

import sys

import pandas as pd

from src.config import CSV_PATH, DATA_DIR, DATASET_PAGE, FEATURES, TARGET, XLS_PATH


def print_setup_instructions():
    """Explain how to get the dataset. We never invent fake training data."""
    print(
        "\n[ERROR] Dataset not found.\n\n"
        "This project uses the UCI Concrete Compressive Strength dataset.\n"
        "To set it up:\n"
        f"  1. Open {DATASET_PAGE}\n"
        "  2. Click 'Download' and unzip the file.\n"
        f"  3. Copy 'Concrete_Data.xls' into: {DATA_DIR}\n"
        "  4. Run:  pip install xlrd   (needed to read .xls files)\n"
        "  5. Run:  python train_model.py\n"
    )


def load_dataset() -> pd.DataFrame:
    """Load the dataset from the CSV, or from the original UCI .xls file."""
    if CSV_PATH.exists():
        df = pd.read_csv(CSV_PATH)

    elif XLS_PATH.exists():
        try:
            df = pd.read_excel(XLS_PATH)
        except ImportError:
            print("[ERROR] Reading .xls files needs the 'xlrd' package. Run: pip install xlrd")
            sys.exit(1)
        # The UCI file has long column names; rename them (same order) to short ones.
        df.columns = FEATURES + [TARGET]
        df.to_csv(CSV_PATH, index=False)  # save a clean CSV for next time
        print(f"Converted {XLS_PATH.name} -> {CSV_PATH.name}")

    else:
        print_setup_instructions()
        sys.exit(1)

    # Make sure every column we need is actually there.
    missing_columns = [c for c in FEATURES + [TARGET] if c not in df.columns]
    if missing_columns:
        print(f"[ERROR] The dataset is missing these columns: {missing_columns}")
        sys.exit(1)

    return df[FEATURES + [TARGET]]
