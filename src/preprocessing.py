"""Data cleaning, deduplication, splitting, and metadata summary module for Concrete IQ.

Assigned To:
    Member 2: Iyinbor Benjamin (24/2067) — Data Cleaning, Validation & Train/Test Split Engineer
Dependencies:
    Member 1 (src/config.py, src/data_loader.py, data/concrete_data.csv)
"""

import pandas as pd
from sklearn.model_selection import train_test_split

from src.config import DATASET_PAGE, FEATURES, RANDOM_STATE, TARGET, TEST_SIZE


def clean_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Remove invalid rows and duplicates. Returns the clean data and a report."""
    rows_raw = len(df)

    # Turn anything that is not a number into NaN ("not a number")...
    df = df.apply(pd.to_numeric, errors="coerce")
    # ...then drop rows with missing values or physically impossible negatives.
    df = df.dropna()
    df = df[(df >= 0).all(axis=1)]
    rows_after_invalid = len(df)

    # Duplicate rows could end up in BOTH the training and test sets, which
    # would make the test score look better than it really is.
    df = df.drop_duplicates().reset_index(drop=True)

    report = {
        "rows_raw": rows_raw,
        "invalid_removed": rows_raw - rows_after_invalid,
        "duplicates_removed": rows_after_invalid - len(df),
        "rows_used": len(df),
    }
    return df, report


def split_dataset(df: pd.DataFrame):
    """Split cleaned concrete mix data into 80% training and 20% testing sets."""
    X = df[FEATURES]
    y = df[TARGET]
    return train_test_split(X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE)


def build_dataset_metadata(
    df: pd.DataFrame,
    report: dict,
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
) -> dict:
    """Build dataset summary metadata (feature ranges and observed strengths) for metrics.json."""
    return {
        "source": "UCI Machine Learning Repository - Concrete Compressive Strength (Yeh, 1998)",
        "url": DATASET_PAGE,
        **report,
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        # Min/max of each input, used by the app to warn about unusual values.
        "feature_ranges": {
            f: {
                "min": float(df[f].min()),
                "max": float(df[f].max()),
                "mean": round(float(df[f].mean()), 2),
            }
            for f in FEATURES
        },
        # All observed strengths, used to explain where a prediction sits.
        "strength_values": sorted(df[TARGET].round(2).tolist()),
    }
