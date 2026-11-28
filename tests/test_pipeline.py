"""Automated integration and unit tests for the Concrete Strength Predictor.

Assigned To:
    Member 10: Obregoro Iruo-oghene (24/0144) — Testing, Documentation & Presentation Coordinator
Dependencies:
    Members 1–9 — All pipeline modules, trained model, metrics, and deliverables
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
import joblib
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from predict_cli import predict_strength
from src.data_loader import EXPECTED_COLUMNS, load_concrete_data
from src.features import ALL_MODEL_FEATURES, ConcreteFeatureEngineer, RAW_FEATURES
from src.preprocessing import clean_and_split_data


def test_data_loader_shape_and_columns():
    df = load_concrete_data()
    assert df.shape == (1030, 9)
    assert list(df.columns) == EXPECTED_COLUMNS
    assert not df.isna().any().any()


def test_preprocessing_removes_exact_duplicates():
    raw_df = load_concrete_data()
    clean_df, X_train, X_test, y_train, y_test, report = clean_and_split_data(raw_df)
    assert report["raw_rows"] == 1030
    assert report["duplicate_rows_removed"] == 25
    assert report["clean_rows"] == 1005
    assert len(clean_df) == 1005
    assert len(X_train) + len(X_test) == 1005
    assert len(y_train) == len(X_train)
    assert len(y_test) == len(X_test)


def test_feature_engineering_output_columns_and_no_nans():
    sample = pd.DataFrame(
        [
            {
                "cement": 350.0,
                "slag": 50.0,
                "ash": 0.0,
                "water": 175.0,
                "superplastic": 5.0,
                "coarseagg": 1000.0,
                "fineagg": 800.0,
                "age": 28.0,
            }
        ],
        columns=RAW_FEATURES,
    )
    transformer = ConcreteFeatureEngineer()
    transformed = transformer.fit_transform(sample)
    assert list(transformed.columns) == ALL_MODEL_FEATURES
    assert list(transformer.get_feature_names_out()) == ALL_MODEL_FEATURES
    assert not transformed.isna().any().any()
    assert transformed.loc[0, "total_binder"] == 400.0


def test_saved_model_exists_and_predictions_are_physically_sane():
    model_path = PROJECT_ROOT / "models" / "best_model.joblib"
    assert model_path.exists()
    model = joblib.load(model_path)
    assert hasattr(model, "predict")

    res_3d = predict_strength(
        cement=350, slag=50, ash=0, water=175, superplastic=5,
        coarseagg=1000, fineagg=800, age=3
    )
    res_28d = predict_strength(
        cement=350, slag=50, ash=0, water=175, superplastic=5,
        coarseagg=1000, fineagg=800, age=28
    )
    assert 5.0 < res_3d["mpa"] < 120.0
    assert 10.0 < res_28d["mpa"] < 120.0
    assert res_28d["mpa"] > res_3d["mpa"]


def test_metrics_and_deliverables_exist():
    metrics_path = PROJECT_ROOT / "outputs" / "metrics.json"
    assert metrics_path.exists()
    with open(metrics_path, "r", encoding="utf-8") as f:
        metrics = json.load(f)
    assert metrics["best_model"]["test_r2"] >= 0.85

    pptx_path = PROJECT_ROOT / "deliverables" / "Group5_Concrete_Strength_Predictor.pptx"
    pdf_path = PROJECT_ROOT / "deliverables" / "Group5_Work_Breakdown_and_Dependencies.pdf"
    assert pptx_path.exists() and pptx_path.stat().st_size > 10_000
    assert pdf_path.exists() and pdf_path.stat().st_size > 20_000
