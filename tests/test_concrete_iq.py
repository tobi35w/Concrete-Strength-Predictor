"""Automated integration and unit tests for Concrete IQ (Group 5).

Assigned To:
    Member 10: Obregoro Iruo-oghene (24/0144) — QA Testing, Documentation & Group Deliverables Coordinator
Dependencies:
    Members 1-9 — All src/ modules, model artifacts, SQLite backend, and app.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import pytest
import sklearn

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src import database_manager
from src.config import FEATURES, METRICS_PATH, MODEL_PATH, TARGET
from src.data_loader import load_dataset
from src.predictor import (
    compute_derived_mix_metrics,
    interpret_result,
    predict_strength,
    strength_over_time,
    validate_inputs,
)
from src.preprocessing import clean_dataset, split_dataset


def test_data_loader_shape_and_columns():
    df = load_dataset()
    assert df.shape == (1030, 9)
    assert list(df.columns) == FEATURES + [TARGET]
    assert not df.isna().any().any()


def test_preprocessing_removes_duplicates_and_splits_80_20():
    raw_df = load_dataset()
    clean_df, report = clean_dataset(raw_df)
    assert report["rows_raw"] == 1030
    assert report["invalid_removed"] == 0
    assert report["duplicates_removed"] == 25
    assert report["rows_used"] == 1005
    assert len(clean_df) == 1005

    X_train, X_test, y_train, y_test = split_dataset(clean_df)
    assert len(X_train) == 804
    assert len(X_test) == 201
    assert len(y_train) == 804
    assert len(y_test) == 201


def test_model_artifacts_and_performance():
    assert MODEL_PATH.exists()
    assert METRICS_PATH.exists()

    bundle = joblib.load(MODEL_PATH)
    assert bundle["features"] == FEATURES
    assert bundle["sklearn_version"] == sklearn.__version__
    assert hasattr(bundle["model"], "predict")

    with open(METRICS_PATH, encoding="utf-8") as f:
        metrics = json.load(f)

    assert metrics["test_metrics"]["r2"] >= 0.88
    assert metrics["test_metrics"]["mae"] < 5.0
    assert metrics["cross_validation"]["folds"] == 5
    assert len(metrics["test_set"]) == 201


def test_predictor_validation_prediction_and_timeline():
    bundle = joblib.load(MODEL_PATH)
    with open(METRICS_PATH, encoding="utf-8") as f:
        metrics = json.load(f)

    valid_mix = {
        "cement": 350.0,
        "blast_furnace_slag": 100.0,
        "fly_ash": 0.0,
        "water": 180.0,
        "superplasticizer": 6.0,
        "coarse_aggregate": 970.0,
        "fine_aggregate": 770.0,
        "age": 28,
    }
    errors, warnings = validate_inputs(valid_mix, metrics)
    assert errors == []
    assert warnings == []

    # Invalid input should fail validation
    bad_mix = {**valid_mix, "cement": 0.0, "water": -10.0}
    bad_errors, _ = validate_inputs(bad_mix, metrics)
    assert len(bad_errors) == 2

    # Out-of-training-range (but within sanity max) should produce warning only
    oov_mix = {**valid_mix, "cement": 700.0}
    oov_errors, oov_warnings = validate_inputs(oov_mix, metrics)
    assert oov_errors == []
    assert len(oov_warnings) == 1

    pred = predict_strength(bundle["model"], valid_mix)
    assert pred["n_trees"] == 200
    assert 5.0 < pred["strength"] < 120.0
    assert pred["tree_low"] <= pred["strength"] <= pred["tree_high"]

    timeline = strength_over_time(bundle["model"], valid_mix)
    assert timeline["ages"] == [3, 7, 14, 28, 56, 90, 180, 365]
    assert timeline["strengths"][-1] > timeline["strengths"][0]

    explanation = interpret_result(pred["strength"], valid_mix["age"], metrics)
    assert len(explanation) == 3

    derived = compute_derived_mix_metrics(valid_mix)
    assert derived["binder"] == 450.0
    assert derived["water_cement_ratio"] == pytest.approx(180.0 / 350.0)


def test_database_crud_isolated(tmp_path, monkeypatch):
    temp_db = tmp_path / "test_predictions.db"
    monkeypatch.setattr(database_manager, "DB_PATH", temp_db)

    database_manager.init_db()
    assert database_manager.get_summary() == {"count": 0, "average": None}

    mix = {
        "cement": 350.0,
        "blast_furnace_slag": 0.0,
        "fly_ash": 0.0,
        "water": 175.0,
        "superplasticizer": 5.0,
        "coarse_aggregate": 1000.0,
        "fine_aggregate": 800.0,
        "age": 28,
    }
    rec_id = database_manager.save_prediction(mix, 42.35)
    assert rec_id == 1

    df = database_manager.get_predictions()
    assert len(df) == 1
    assert df.loc[0, "predicted_strength"] == 42.35

    summary = database_manager.get_summary()
    assert summary["count"] == 1
    assert summary["average"] == pytest.approx(42.35)

    database_manager.delete_prediction(rec_id)
    assert database_manager.get_predictions().empty

    database_manager.save_prediction(mix, 30.0)
    database_manager.save_prediction(mix, 40.0)
    database_manager.delete_all_predictions()
    assert database_manager.get_summary()["count"] == 0


def test_streamlit_app_smoke(tmp_path, monkeypatch):
    from streamlit.testing.v1 import AppTest

    temp_db = tmp_path / "smoke_predictions.db"
    monkeypatch.setattr(database_manager, "DB_PATH", temp_db)

    at = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=20)
    at.run()
    assert not at.exception
