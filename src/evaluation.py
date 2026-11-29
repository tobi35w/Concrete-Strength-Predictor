"""Model evaluation, 5-fold cross-validation, and artifact persistence for Concrete IQ.

Assigned To:
    Member 4: Daodu Oluwaseun James (24/1370) — Model Evaluation, Cross-Validation & Persistence Specialist
Dependencies:
    Member 2 (src/preprocessing.py) & Member 3 (src/modeling.py)
"""

import json

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import cross_val_score

from src.config import FEATURES, METRICS_PATH, MODEL_DIR, MODEL_PATH, N_TREES, RANDOM_STATE


def evaluate(model, X, y) -> dict:
    """Compare the model's predictions with the real lab results."""
    predictions = model.predict(X)
    return {
        "r2": round(float(r2_score(y, predictions)), 4),
        "mae": round(float(mean_absolute_error(y, predictions)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y, predictions))), 4),
    }


def run_cross_validation(X_train: pd.DataFrame, y_train: pd.Series, folds: int = 5) -> dict:
    """Run k-fold cross-validation on the training data to verify generalization."""
    cv_scores = cross_val_score(
        RandomForestRegressor(n_estimators=N_TREES, random_state=RANDOM_STATE, n_jobs=-1),
        X_train,
        y_train,
        cv=folds,
        scoring="r2",
    )
    return {
        "folds": folds,
        "r2_mean": round(float(cv_scores.mean()), 4),
        "r2_std": round(float(cv_scores.std()), 4),
    }


def compute_feature_importance(model) -> dict:
    """Return sorted feature importance weights summing to 1.0."""
    importance = sorted(
        zip(FEATURES, model.feature_importances_),
        key=lambda pair: pair[1],
        reverse=True,
    )
    return {f: round(float(v), 4) for f, v in importance}


def build_test_predictions(model, X_test: pd.DataFrame, y_test: pd.Series) -> list[dict]:
    """Pair unseen test mixes with their actual and predicted strengths."""
    test_predictions = model.predict(X_test)
    test_set = X_test.copy()
    test_set["actual"] = y_test.round(2)
    test_set["predicted"] = np.round(test_predictions, 2)
    return test_set.to_dict(orient="records")


def save_artifacts(model, metrics: dict) -> None:
    """Persist the trained model bundle (Joblib) and evaluation metrics (JSON)."""
    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(
        {"model": model, "features": FEATURES, "sklearn_version": sklearn.__version__},
        MODEL_PATH,
        compress=3,  # compress the file so it stays small
    )
    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
