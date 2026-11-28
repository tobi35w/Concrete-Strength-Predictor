"""Advanced tree ensemble regression models (upgraded from upstream base).

Assigned To:
    Member 6: Livi-Uzodinma Ugochukwu Daniel (24/2128) — Advanced & Ensemble Modeling Engineer
Dependencies:
    Member 4: Daodu Oluwaseun James (24/1370) — Engineered features
    Member 5: Kola-Kareem Oladipupo Tobiloba (24/1133) — Baseline benchmarks & evaluation helper
"""

from __future__ import annotations

from typing import Any
import pandas as pd
from sklearn.ensemble import (
    ExtraTreesRegressor,
    GradientBoostingRegressor,
    HistGradientBoostingRegressor,
    RandomForestRegressor,
)
from sklearn.pipeline import Pipeline

from src.features import ConcreteFeatureEngineer
from src.models_baseline import evaluate_model_suite


def build_advanced_models() -> dict[str, Pipeline]:
    """Create upgraded tree-ensemble pipelines (all single-process for fast CV)."""
    return {
        "Random Forest": Pipeline(
            [
                ("features", ConcreteFeatureEngineer()),
                (
                    "model",
                    RandomForestRegressor(
                        n_estimators=150, random_state=42, n_jobs=1
                    ),
                ),
            ]
        ),
        "Extra Trees": Pipeline(
            [
                ("features", ConcreteFeatureEngineer()),
                (
                    "model",
                    ExtraTreesRegressor(
                        n_estimators=150, random_state=42, n_jobs=1
                    ),
                ),
            ]
        ),
        "Gradient Boosting": Pipeline(
            [
                ("features", ConcreteFeatureEngineer()),
                (
                    "model",
                    GradientBoostingRegressor(
                        n_estimators=200,
                        learning_rate=0.08,
                        max_depth=4,
                        random_state=42,
                    ),
                ),
            ]
        ),
        "HistGradientBoosting": Pipeline(
            [
                ("features", ConcreteFeatureEngineer()),
                (
                    "model",
                    HistGradientBoostingRegressor(
                        max_iter=200, learning_rate=0.06, random_state=42
                    ),
                ),
            ]
        ),
    }


def run_advanced_models(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
) -> tuple[list[dict[str, Any]], dict[str, Pipeline]]:
    """Build and evaluate all advanced ensemble models."""
    models = build_advanced_models()
    return evaluate_model_suite(
        models, X_train, y_train, X_test, y_test, category="Advanced"
    )
