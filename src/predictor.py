"""Prediction engine, input validation, uncertainty intervals, and mix analytics for Concrete IQ.

Assigned To:
    Member 5: Kola-Kareem Oladipupo Tobiloba (24/1133) — Prediction Engine, Input Validation & Mix Analytics Lead
Dependencies:
    Member 1 (src/config.py: FEATURES, FIELDS) & Member 4 (model/concrete_model.joblib, model/metrics.json)
"""

import math

import numpy as np
import pandas as pd

from src.config import FEATURES, FIELDS


def validate_inputs(values: dict, metrics: dict) -> tuple[list[str], list[str]]:
    """Check the user's inputs.

    Returns two lists:
        errors   - problems that block the prediction (missing / invalid values)
        warnings - values outside the training data (the prediction still runs)
    """
    errors, warnings = [], []

    for key, field in FIELDS.items():
        value, name = values.get(key), field["label"]
        if value is None:
            errors.append(f"{name} is required.")
        elif not math.isfinite(value):
            errors.append(f"{name} must be a valid number.")
        elif value < 0:
            errors.append(f"{name} cannot be negative.")
        elif field["positive"] and value == 0:
            errors.append(f"{name} must be greater than 0.")
        elif value > field["max"]:
            errors.append(f"{name} cannot be more than {field['max']:g} {field['unit']}.")

    if errors:
        return errors, warnings

    # A Random Forest cannot reliably predict far outside the data it learned
    # from, so we warn when a value is outside the range seen in training.
    ranges = metrics["dataset"]["feature_ranges"]
    for key, field in FIELDS.items():
        low, high = ranges[key]["min"], ranges[key]["max"]
        if not low <= values[key] <= high:
            warnings.append(
                f"{field['label']} ({values[key]:g} {field['unit']}) is outside the "
                f"training range of {low:g}–{high:g} {field['unit']}."
            )
    return errors, warnings


def predict_strength(model, values: dict) -> dict:
    """Run the trained Random Forest on one concrete mix."""
    X = pd.DataFrame([values], columns=FEATURES)
    strength = float(model.predict(X)[0])

    # A Random Forest is a team of decision trees, and its answer is the
    # average of all their answers. Looking at the individual trees shows how
    # much they agree: 80% of the trees predicted between `low` and `high`.
    tree_predictions = [tree.predict(X.to_numpy())[0] for tree in model.estimators_]
    low, high = np.percentile(tree_predictions, [10, 90])

    return {
        "strength": strength,
        "tree_low": float(low),
        "tree_high": float(high),
        "n_trees": len(tree_predictions),
    }


def strength_over_time(model, values: dict) -> dict:
    """Predict the SAME mix at several curing ages (each point is a real prediction)."""
    ages = [3, 7, 14, 28, 56, 90, 180, 365]
    mixes = pd.DataFrame([{**values, "age": age} for age in ages], columns=FEATURES)
    return {"ages": ages, "strengths": model.predict(mixes).round(2).tolist()}


def interpret_result(strength: float, age: int, metrics: dict) -> list[str]:
    """Explain the prediction in plain English, compared with the training data."""
    strengths = np.array(metrics["dataset"]["strength_values"])
    percentile = float((strengths < strength).mean() * 100)
    if percentile < 100 / 3:
        band = "lower third"
    elif percentile < 200 / 3:
        band = "middle third"
    else:
        band = "upper third"
    mae = metrics["test_metrics"]["mae"]

    return [
        f"For this mix at <b>{age} days</b>, the model estimates a compressive strength "
        f"of about <b>{strength:.1f} MPa</b>.",
        f"That is higher than <b>{percentile:.0f}%</b> of the {len(strengths):,} "
        f"laboratory-tested mixes the model learned from, which places it in the "
        f"<b>{band}</b> of the dataset.",
        f"On test mixes it had never seen, the model's predictions were off by "
        f"<b>{mae:.1f} MPa</b> on average, so treat this as an estimate, not an exact value.",
    ]


def compute_derived_mix_metrics(values: dict) -> dict:
    """Calculate total binder, water-cement ratio, water-binder ratio, and total mass."""
    binder = values["cement"] + values["blast_furnace_slag"] + values["fly_ash"]
    total_mass = sum(values[key] for key in FEATURES if key != "age")
    return {
        "binder": binder,
        "water_cement_ratio": values["water"] / values["cement"],
        "water_binder_ratio": values["water"] / binder,
        "total_mass": total_mass,
    }
