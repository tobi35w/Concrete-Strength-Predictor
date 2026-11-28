"""Command-line prediction tool for Concrete Strength.

Assigned To:
    Member 9: Daniel Peter (24/1345) — Application & Deployment Engineer (Web App + CLI)
Dependencies:
    Member 4: Daodu Oluwaseun James (24/1370) — src/features.py
    Member 7: Dare James Daniel (24/0781) — models/best_model.joblib
"""

from __future__ import annotations

import argparse
from pathlib import Path
import joblib
import pandas as pd

from src.features import RAW_FEATURES

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_MODEL_PATH = PROJECT_ROOT / "models" / "best_model.joblib"


def classify_concrete_grade(mpa: float) -> str:
    """Return structural concrete grade classification for predicted MPa."""
    if mpa < 20.0:
        return "Non-Structural / Lean Concrete (< 20 MPa)"
    if mpa < 40.0:
        return "Normal Structural Concrete (C20–C35)"
    if mpa < 55.0:
        return "High-Strength Structural Concrete (C40–C50)"
    return "Ultra-High-Strength Concrete (>= 55 MPa)"


def predict_strength(
    cement: float,
    slag: float,
    ash: float,
    water: float,
    superplastic: float,
    coarseagg: float,
    fineagg: float,
    age: float,
    model_path: Path | str = DEFAULT_MODEL_PATH,
) -> dict[str, float | str]:
    """Predict concrete compressive strength in MPa and psi."""
    model = joblib.load(model_path)
    sample = pd.DataFrame(
        [
            {
                "cement": cement,
                "slag": slag,
                "ash": ash,
                "water": water,
                "superplastic": superplastic,
                "coarseagg": coarseagg,
                "fineagg": fineagg,
                "age": age,
            }
        ],
        columns=RAW_FEATURES,
    )
    mpa = float(model.predict(sample)[0])
    psi = mpa * 145.038
    return {
        "mpa": round(mpa, 2),
        "psi": round(psi, 1),
        "grade": classify_concrete_grade(mpa),
        "water_cement_ratio": round(water / (cement + 1e-5), 3),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Predict Concrete Strength (MPa & psi) from mix design."
    )
    parser.add_argument("--cement", type=float, default=350.0, help="Cement (kg/m³)")
    parser.add_argument("--slag", type=float, default=50.0, help="Blast Furnace Slag (kg/m³)")
    parser.add_argument("--ash", type=float, default=0.0, help="Fly Ash (kg/m³)")
    parser.add_argument("--water", type=float, default=175.0, help="Water (kg/m³)")
    parser.add_argument("--superplastic", type=float, default=5.0, help="Superplasticizer (kg/m³)")
    parser.add_argument("--coarseagg", type=float, default=1000.0, help="Coarse Aggregate (kg/m³)")
    parser.add_argument("--fineagg", type=float, default=800.0, help="Fine Aggregate (kg/m³)")
    parser.add_argument("--age", type=float, default=28.0, help="Curing Age (days)")
    parser.add_argument(
        "--model",
        type=str,
        default=str(DEFAULT_MODEL_PATH),
        help="Path to saved joblib pipeline.",
    )
    args = parser.parse_args()

    result = predict_strength(
        cement=args.cement,
        slag=args.slag,
        ash=args.ash,
        water=args.water,
        superplastic=args.superplastic,
        coarseagg=args.coarseagg,
        fineagg=args.fineagg,
        age=args.age,
        model_path=args.model,
    )

    print("=== Concrete Strength Prediction ===")
    print(f"Mix Inputs : cement={args.cement}, slag={args.slag}, ash={args.ash}, water={args.water}, "
          f"superplastic={args.superplastic}, coarseagg={args.coarseagg}, fineagg={args.fineagg}, age={args.age}d")
    print(f"w/c Ratio  : {result['water_cement_ratio']}")
    print(f"Predicted  : {result['mpa']} MPa  ({result['psi']} psi)")
    print(f"Grade      : {result['grade']}")


if __name__ == "__main__":
    main()
