"""Baseline and non-tree regression models with single-pass cross-validation.

Assigned To:
    Member 5: Kola-Kareem Oladipupo Tobiloba (24/1133) — Baseline Modeling Engineer
Dependencies:
    Member 4: Daodu Oluwaseun James (24/1370) — Engineered features & ConcreteFeatureEngineer
"""

from __future__ import annotations

from typing import Any
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_validate
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR

from src.features import ConcreteFeatureEngineer


def build_baseline_models() -> dict[str, Pipeline]:
    """Create baseline pipelines (Linear, Ridge, KNN, SVR) wrapping feature engineering."""
    return {
        "Linear Regression": Pipeline(
            [
                ("features", ConcreteFeatureEngineer()),
                ("scaler", StandardScaler()),
                ("model", LinearRegression()),
            ]
        ),
        "Ridge Regression": Pipeline(
            [
                ("features", ConcreteFeatureEngineer()),
                ("scaler", StandardScaler()),
                ("model", Ridge(alpha=1.0, random_state=42)),
            ]
        ),
        "KNN Regressor": Pipeline(
            [
                ("features", ConcreteFeatureEngineer()),
                ("scaler", StandardScaler()),
                ("model", KNeighborsRegressor(n_neighbors=6)),
            ]
        ),
        "SVR (RBF)": Pipeline(
            [
                ("features", ConcreteFeatureEngineer()),
                ("scaler", StandardScaler()),
                ("model", SVR(kernel="rbf", C=10.0)),
            ]
        ),
    }


def evaluate_model_suite(
    models: dict[str, Pipeline],
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    category: str,
    cv_splits: int = 5,
) -> tuple[list[dict[str, Any]], dict[str, Pipeline]]:
    """Fit and benchmark pipelines on train, test, and single-pass 5-fold CV."""
    cv = KFold(n_splits=cv_splits, shuffle=True, random_state=42)
    results: list[dict[str, Any]] = []
    fitted_models: dict[str, Pipeline] = {}

    for name, pipe in models.items():
        cv_out = cross_validate(
            pipe,
            X_train,
            y_train,
            cv=cv,
            scoring={"r2": "r2", "rmse": "neg_root_mean_squared_error"},
            n_jobs=1,
        )
        cv_r2 = cv_out["test_r2"]
        cv_rmse = -cv_out["test_rmse"]

        pipe.fit(X_train, y_train)
        train_pred = pipe.predict(X_train)
        test_pred = pipe.predict(X_test)

        metrics = {
            "model": name,
            "category": category,
            "cv_r2_mean": round(float(np.mean(cv_r2)), 4),
            "cv_r2_std": round(float(np.std(cv_r2)), 4),
            "cv_rmse_mean": round(float(np.mean(cv_rmse)), 4),
            "train_r2": round(float(r2_score(y_train, train_pred)), 4),
            "train_rmse": round(
                float(np.sqrt(mean_squared_error(y_train, train_pred))), 4
            ),
            "test_r2": round(float(r2_score(y_test, test_pred)), 4),
            "test_rmse": round(
                float(np.sqrt(mean_squared_error(y_test, test_pred))), 4
            ),
            "test_mae": round(float(mean_absolute_error(y_test, test_pred)), 4),
        }
        results.append(metrics)
        fitted_models[name] = pipe

    return results, fitted_models


def run_baseline_models(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
) -> tuple[list[dict[str, Any]], dict[str, Pipeline]]:
    """Build and evaluate all baseline models."""
    models = build_baseline_models()
    return evaluate_model_suite(
        models, X_train, y_train, X_test, y_test, category="Baseline"
    )
