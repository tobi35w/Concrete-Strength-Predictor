"""Domain feature engineering module for concrete mix modeling.

Assigned To:
    Member 4: Daodu Oluwaseun James (24/1370) — Feature Engineering Specialist
Dependencies:
    Member 2: Iyinbor Benjamin (24/2067) — Cleaned data
    Member 3: Oarue-Itseuwa Osione Onoarue (24/2160) — EDA insights
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

RAW_FEATURES = [
    "cement",
    "slag",
    "ash",
    "water",
    "superplastic",
    "coarseagg",
    "fineagg",
    "age",
]

ENGINEERED_FEATURES = [
    "total_binder",
    "water_cement_ratio",
    "water_binder_ratio",
    "total_aggregate",
    "aggregate_binder_ratio",
    "fine_to_coarse_ratio",
    "log_age",
]

ALL_MODEL_FEATURES = RAW_FEATURES + ENGINEERED_FEATURES


class ConcreteFeatureEngineer(BaseEstimator, TransformerMixin):
    """Scikit-learn transformer adding civil-engineering concrete mix ratios."""

    def fit(self, X: pd.DataFrame, y=None):
        """Fit step (stateless transformer)."""
        self.feature_names_in_ = np.asarray(RAW_FEATURES, dtype=object)
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        """Transform raw mix ingredients into raw + engineered features."""
        if isinstance(X, pd.DataFrame):
            df = X[RAW_FEATURES].copy()
        else:
            df = pd.DataFrame(X, columns=RAW_FEATURES)

        df["total_binder"] = df["cement"] + df["slag"] + df["ash"]
        df["water_cement_ratio"] = df["water"] / (df["cement"] + 1e-5)
        df["water_binder_ratio"] = df["water"] / (df["total_binder"] + 1e-5)
        df["total_aggregate"] = df["coarseagg"] + df["fineagg"]
        df["aggregate_binder_ratio"] = df["total_aggregate"] / (
            df["total_binder"] + 1e-5
        )
        df["fine_to_coarse_ratio"] = df["fineagg"] / (df["coarseagg"] + 1e-5)
        df["log_age"] = np.log1p(np.clip(df["age"], a_min=0, a_max=None))

        return df[ALL_MODEL_FEATURES]

    def get_feature_names_out(self, input_features=None) -> np.ndarray:
        """Return output feature names for downstream inspection."""
        return np.asarray(ALL_MODEL_FEATURES, dtype=object)
