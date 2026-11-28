"""Data cleaning and train/test splitting module.

Assigned To:
    Member 2: Iyinbor Benjamin (24/2067) — Data Cleaning & Preprocessing Engineer
Dependencies:
    Member 1: Emezue Chukwuebuka Daniel (24/2672) — data/concrete_data.csv & src/data_loader.py
"""

from __future__ import annotations

from typing import Any
import pandas as pd
from sklearn.model_selection import train_test_split

from src.features import RAW_FEATURES

TARGET_COLUMN = "strength"


def clean_and_split_data(
    df: pd.DataFrame,
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[
    pd.DataFrame,
    pd.DataFrame,
    pd.DataFrame,
    pd.Series,
    pd.Series,
    dict[str, Any],
]:
    """Clean raw concrete dataset and split into train and test sets.

    Args:
        df: Raw DataFrame loaded from concrete_data.csv.
        test_size: Fraction of unique rows reserved for test evaluation.
        random_state: Random seed for reproducible splitting.

    Returns:
        Tuple of (clean_df, X_train, X_test, y_train, y_test, cleaning_report).
    """
    raw_rows = int(len(df))
    missing_counts = {col: int(df[col].isna().sum()) for col in df.columns}
    total_missing = int(sum(missing_counts.values()))

    clean_df = df.copy()
    if total_missing > 0:
        clean_df = clean_df.dropna().reset_index(drop=True)

    duplicate_count = int(clean_df.duplicated().sum())
    clean_df = clean_df.drop_duplicates().reset_index(drop=True)
    clean_rows = int(len(clean_df))

    X = clean_df[RAW_FEATURES].copy()
    y = clean_df[TARGET_COLUMN].copy()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )

    summary_stats = (
        clean_df.describe()
        .loc[["mean", "std", "min", "50%", "max"]]
        .round(3)
        .to_dict()
    )

    cleaning_report: dict[str, Any] = {
        "raw_rows": raw_rows,
        "missing_values_total": total_missing,
        "missing_by_column": missing_counts,
        "duplicate_rows_removed": duplicate_count,
        "clean_rows": clean_rows,
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "test_size": test_size,
        "random_state": random_state,
        "summary_stats": summary_stats,
    }

    return clean_df, X_train, X_test, y_train, y_test, cleaning_report
