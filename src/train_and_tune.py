"""Hyperparameter tuning, cross-validation, and best model selection module.

Assigned To:
    Member 7: Dare James Daniel (24/0781) — Hyperparameter Tuning & Cross-Validation Engineer
Dependencies:
    Member 5: Kola-Kareem Oladipupo Tobiloba (24/1133) — Baseline models
    Member 6: Livi-Uzodinma Ugochukwu Daniel (24/2128) — Advanced ensemble models
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, RandomizedSearchCV, cross_val_score
from sklearn.pipeline import Pipeline

from src.features import ALL_MODEL_FEATURES, ConcreteFeatureEngineer, RAW_FEATURES
from src.models_advanced import run_advanced_models
from src.models_baseline import run_baseline_models

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_PATH = PROJECT_ROOT / "models" / "best_model.joblib"
DEFAULT_METRICS_PATH = PROJECT_ROOT / "outputs" / "metrics.json"


def _tune_gradient_boosting(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    n_iter: int = 12,
) -> tuple[dict[str, Any], Pipeline, dict[str, Any]]:
    """Run 5-fold RandomizedSearchCV on GradientBoostingRegressor."""
    cv = KFold(n_splits=5, shuffle=True, random_state=42)
    gb_pipe = Pipeline(
        [
            ("features", ConcreteFeatureEngineer()),
            ("model", GradientBoostingRegressor(random_state=42)),
        ]
    )
    gb_params = {
        "model__n_estimators": [150, 200, 300],
        "model__learning_rate": [0.04, 0.06, 0.08, 0.1],
        "model__max_depth": [3, 4, 5],
        "model__subsample": [0.8, 0.9, 1.0],
    }

    search = RandomizedSearchCV(
        estimator=gb_pipe,
        param_distributions=gb_params,
        n_iter=n_iter,
        cv=cv,
        scoring="r2",
        random_state=42,
        n_jobs=1,
        refit=True,
    )
    search.fit(X_train, y_train)
    best_pipe: Pipeline = search.best_estimator_

    cv_rmse = -cross_val_score(
        best_pipe,
        X_train,
        y_train,
        cv=cv,
        scoring="neg_root_mean_squared_error",
        n_jobs=1,
    )

    train_pred = best_pipe.predict(X_train)
    test_pred = best_pipe.predict(X_test)
    cv_r2_std = float(search.cv_results_["std_test_score"][search.best_index_])

    metrics = {
        "model": "Tuned Gradient Boosting",
        "category": "Tuned",
        "cv_r2_mean": round(float(search.best_score_), 4),
        "cv_r2_std": round(cv_r2_std, 4),
        "cv_rmse_mean": round(float(np.mean(cv_rmse)), 4),
        "train_r2": round(float(r2_score(y_train, train_pred)), 4),
        "train_rmse": round(
            float(np.sqrt(mean_squared_error(y_train, train_pred))), 4
        ),
        "test_r2": round(float(r2_score(y_test, test_pred)), 4),
        "test_rmse": round(float(np.sqrt(mean_squared_error(y_test, test_pred))), 4),
        "test_mae": round(float(mean_absolute_error(y_test, test_pred)), 4),
    }

    clean_params = {
        k: (
            int(v)
            if isinstance(v, np.integer)
            else float(v)
            if isinstance(v, np.floating)
            else v
        )
        for k, v in search.best_params_.items()
    }
    return metrics, best_pipe, clean_params


def train_tune_and_save(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    cleaning_report: dict[str, Any],
    model_path: Path | str = DEFAULT_MODEL_PATH,
    metrics_path: Path | str = DEFAULT_METRICS_PATH,
) -> dict[str, Any]:
    """Benchmark 9 models (4 baseline, 4 advanced, 1 tuned) and persist the winner."""
    baseline_results, baseline_pipes = run_baseline_models(
        X_train, y_train, X_test, y_test
    )
    advanced_results, advanced_pipes = run_advanced_models(
        X_train, y_train, X_test, y_test
    )
    tuned_gb_metrics, tuned_gb_pipe, tuned_gb_params = _tune_gradient_boosting(
        X_train, y_train, X_test, y_test, n_iter=12
    )

    all_results = baseline_results + advanced_results + [tuned_gb_metrics]
    all_pipes: dict[str, Pipeline] = {
        **baseline_pipes,
        **advanced_pipes,
        "Tuned Gradient Boosting": tuned_gb_pipe,
    }

    best_entry = max(all_results, key=lambda r: (r["cv_r2_mean"], r["test_r2"]))
    best_name = best_entry["model"]
    best_pipe = all_pipes[best_name]

    m_path = Path(model_path)
    m_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_pipe, m_path)

    tuned_params_map = {"Tuned Gradient Boosting": tuned_gb_params}

    metrics_payload: dict[str, Any] = {
        "dataset": cleaning_report,
        "features": {
            "raw_features": RAW_FEATURES,
            "engineered_features": [
                f for f in ALL_MODEL_FEATURES if f not in RAW_FEATURES
            ],
            "all_features": ALL_MODEL_FEATURES,
        },
        "models": sorted(all_results, key=lambda r: r["test_r2"], reverse=True),
        "best_model": {
            **best_entry,
            "hyperparameters": tuned_params_map.get(best_name, {}),
            "model_path": str(m_path.relative_to(PROJECT_ROOT)).replace("\\", "/"),
        },
        "tuning_results": tuned_params_map,
    }

    out_path = Path(metrics_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(metrics_payload, f, indent=2)

    return metrics_payload
