"""
train_model.py
==============
Trains the machine learning model that powers CONCRETE IQ.

Assigned To:
    Member 4: Daodu Oluwaseun James (24/1370) — Model Evaluation, Cross-Validation & Persistence Specialist
Dependencies:
    Member 1 (src/config.py, src/data_loader.py), Member 2 (src/preprocessing.py),
    Member 3 (src/modeling.py), Member 4 (src/evaluation.py)

Run it once before starting the app (and again whenever you want to retrain):

    python train_model.py
"""

import sys
from datetime import datetime

import sklearn

from src.config import (
    BASE_DIR,
    CSV_PATH,
    DATA_DIR,
    DATASET_PAGE,
    FEATURES,
    METRICS_PATH,
    MODEL_DIR,
    MODEL_PATH,
    N_TREES,
    RANDOM_STATE,
    TARGET,
    TEST_SIZE,
    XLS_PATH,
)
from src.data_loader import load_dataset, print_setup_instructions
from src.evaluation import (
    build_test_predictions,
    compute_feature_importance,
    evaluate,
    run_cross_validation,
    save_artifacts,
)
from src.modeling import train_linear_baseline, train_random_forest
from src.preprocessing import build_dataset_metadata, clean_dataset, split_dataset

__all__ = [
    "BASE_DIR",
    "DATA_DIR",
    "MODEL_DIR",
    "CSV_PATH",
    "XLS_PATH",
    "MODEL_PATH",
    "METRICS_PATH",
    "DATASET_PAGE",
    "FEATURES",
    "TARGET",
    "TEST_SIZE",
    "RANDOM_STATE",
    "N_TREES",
    "print_setup_instructions",
    "load_dataset",
    "clean_dataset",
    "evaluate",
    "main",
]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 60)
    print(" CONCRETE IQ - model training")
    print("=" * 60)

    # 1 + 2. Load and clean (Members 1 & 2)
    df, report = clean_dataset(load_dataset())
    print(f"Rows loaded: {report['rows_raw']}")
    print(f"Invalid rows removed: {report['invalid_removed']}")
    print(f"Duplicate rows removed: {report['duplicates_removed']}")
    print(f"Rows used for modelling: {report['rows_used']}")

    # 3. Train/test split (80/20) (Member 2)
    X_train, X_test, y_train, y_test = split_dataset(df)
    print(f"Training rows: {len(X_train)} | Testing rows: {len(X_test)}")

    # 4. Train Random Forest and Linear Regression baseline (Member 3)
    model = train_random_forest(X_train, y_train)
    baseline = train_linear_baseline(X_train, y_train)

    # 5. Evaluate on test, train, and 5-fold CV (Member 4)
    test_metrics = evaluate(model, X_test, y_test)
    train_metrics = evaluate(model, X_train, y_train)
    cv_metrics = run_cross_validation(X_train, y_train, folds=5)
    baseline_metrics = evaluate(baseline, X_test, y_test)

    print("\nTest-set performance (Random Forest):")
    print(f"  R²   = {test_metrics['r2']:.4f}")
    print(f"  MAE  = {test_metrics['mae']:.2f} MPa")
    print(f"  RMSE = {test_metrics['rmse']:.2f} MPa")
    print(f"  Training R² = {train_metrics['r2']:.4f}")
    print(f"  5-fold CV R² = {cv_metrics['r2_mean']:.4f} ± {cv_metrics['r2_std']:.4f}")
    print(f"Baseline Linear Regression test R² = {baseline_metrics['r2']:.4f}")

    # 6. Assemble metrics and persist artifacts (Member 4)
    trained_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    metrics = {
        "trained_at": trained_at,
        "sklearn_version": sklearn.__version__,
        "model": {
            "type": "RandomForestRegressor",
            "n_estimators": N_TREES,
            "random_state": RANDOM_STATE,
            "test_size": TEST_SIZE,
        },
        "dataset": build_dataset_metadata(df, report, X_train, X_test),
        "test_metrics": test_metrics,
        "train_metrics": train_metrics,
        "cross_validation": cv_metrics,
        "baseline_linear_regression": baseline_metrics,
        "feature_importance": compute_feature_importance(model),
        "test_set": build_test_predictions(model, X_test, y_test),
    }
    save_artifacts(model, metrics)

    print(f"\nSaved model   -> {MODEL_PATH.relative_to(BASE_DIR)}")
    print(f"Saved metrics -> {METRICS_PATH.relative_to(BASE_DIR)}")
    print("Done. Start the app with:  streamlit run app.py")


if __name__ == "__main__":
    main()
