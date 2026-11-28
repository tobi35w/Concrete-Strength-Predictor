"""Interactive Streamlit Web App for Concrete Compressive Strength Prediction.

Assigned To:
    Member 9: Daniel Peter (24/1345) — Application & Deployment Engineer (Web App + CLI)
Dependencies:
    Member 4: Daodu Oluwaseun James (24/1370) — src/features.py
    Member 7: Dare James Daniel (24/0781) — models/best_model.joblib & outputs/metrics.json
"""

from __future__ import annotations

import json
from pathlib import Path
import joblib
import pandas as pd
import streamlit as st

from predict_cli import classify_concrete_grade
from src.features import RAW_FEATURES

PROJECT_ROOT = Path(__file__).resolve().parent
MODEL_PATH = PROJECT_ROOT / "models" / "best_model.joblib"
METRICS_PATH = PROJECT_ROOT / "outputs" / "metrics.json"
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"

PRESETS = {
    "Custom Mix": None,
    "Standard C25 Mix": {
        "cement": 280.0,
        "slag": 0.0,
        "ash": 60.0,
        "water": 185.0,
        "superplastic": 2.0,
        "coarseagg": 1020.0,
        "fineagg": 790.0,
        "age": 28,
    },
    "Structural C35 Mix": {
        "cement": 350.0,
        "slag": 50.0,
        "ash": 0.0,
        "water": 175.0,
        "superplastic": 5.0,
        "coarseagg": 1000.0,
        "fineagg": 800.0,
        "age": 28,
    },
    "High-Strength C55 Mix": {
        "cement": 460.0,
        "slag": 110.0,
        "ash": 0.0,
        "water": 155.0,
        "superplastic": 11.0,
        "coarseagg": 940.0,
        "fineagg": 740.0,
        "age": 28,
    },
}


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_metrics():
    if not METRICS_PATH.exists():
        return None
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def main() -> None:
    st.set_page_config(
        page_title="Group 5 Concrete Strength Predictor",
        page_icon="🧱",
        layout="wide",
    )

    st.title("🧱 Concrete Strength Predictor")
    st.caption(
        "Group 5 Machine Learning Project | UCI Concrete Dataset | "
        "Predict compressive strength (MPa & psi) from mix ingredients and curing age"
    )

    if not MODEL_PATH.exists():
        st.error("Trained model not found. Run `python run_pipeline.py` first.")
        return

    model = load_model()
    metrics = load_metrics()

    st.sidebar.header("Mix Design Presets")
    preset_choice = st.sidebar.selectbox("Choose a Mix Preset", list(PRESETS.keys()))
    defaults = PRESETS[preset_choice] or PRESETS["Structural C35 Mix"]

    st.sidebar.header("Concrete Mix Inputs")
    cement = st.sidebar.slider("Cement (kg/m³)", 100.0, 560.0, float(defaults["cement"]), 5.0)
    slag = st.sidebar.slider("Blast Furnace Slag (kg/m³)", 0.0, 360.0, float(defaults["slag"]), 5.0)
    ash = st.sidebar.slider("Fly Ash (kg/m³)", 0.0, 210.0, float(defaults["ash"]), 5.0)
    water = st.sidebar.slider("Water (kg/m³)", 120.0, 250.0, float(defaults["water"]), 2.5)
    superplastic = st.sidebar.slider("Superplasticizer (kg/m³)", 0.0, 35.0, float(defaults["superplastic"]), 0.5)
    coarseagg = st.sidebar.slider("Coarse Aggregate (kg/m³)", 750.0, 1150.0, float(defaults["coarseagg"]), 10.0)
    fineagg = st.sidebar.slider("Fine Aggregate (kg/m³)", 580.0, 1000.0, float(defaults["fineagg"]), 10.0)
    age = st.sidebar.slider("Curing Age (days)", 1, 365, int(defaults["age"]), 1)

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

    predicted_mpa = float(model.predict(sample)[0])
    predicted_psi = predicted_mpa * 145.038
    wc_ratio = water / (cement + 1e-5)
    total_binder = cement + slag + ash
    wb_ratio = water / (total_binder + 1e-5)
    grade = classify_concrete_grade(predicted_mpa)

    tab_pred, tab_eda, tab_eval = st.tabs(
        ["🔮 Live Strength Predictor", "📊 Exploratory Data Analysis", "📈 Model Evaluation"]
    )

    with tab_pred:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Predicted Strength (MPa)", f"{predicted_mpa:.2f} MPa")
        c2.metric("Equivalent Strength (psi)", f"{predicted_psi:,.0f} psi")
        c3.metric("Water / Cement Ratio", f"{wc_ratio:.3f}")
        c4.metric("Water / Binder Ratio", f"{wb_ratio:.3f}")

        st.info(f"**Structural Concrete Classification:** {grade}")

        if metrics:
            best = metrics["best_model"]
            st.markdown(
                f"**Active Model:** `{best['model']}` — "
                f"Test $R^2$: **{best['test_r2']:.4f}**, "
                f"Test RMSE: **{best['test_rmse']:.2f} MPa**, "
                f"Test MAE: **{best['test_mae']:.2f} MPa**"
            )

        st.subheader("Current Mix Summary")
        st.dataframe(sample, use_container_width=True, hide_index=True)

    with tab_eda:
        st.subheader("Exploratory Data Analysis (Member 3: Oarue-Itseuwa Osione Onoarue)")
        for fname, caption in [
            ("eda_correlation.png", "Pearson Correlation Heatmap"),
            ("eda_relationships.png", "Key Physical Relationships vs. Strength"),
            ("eda_distributions.png", "Feature & Target Distributions"),
        ]:
            img_path = FIGURES_DIR / fname
            if img_path.exists():
                st.image(str(img_path), caption=caption, use_container_width=True)

    with tab_eval:
        st.subheader("Model Benchmarking & Diagnostics (Members 5–8)")
        if metrics:
            st.dataframe(pd.DataFrame(metrics["models"]), use_container_width=True, hide_index=True)
        for fname, caption in [
            ("eval_model_comparison.png", "9-Model Benchmark Comparison"),
            ("eval_predicted_vs_actual.png", "Predicted vs. Actual Compressive Strength"),
            ("eval_residuals.png", "Residual Diagnostics"),
            ("eval_feature_importance.png", "Top Feature Importances"),
        ]:
            img_path = FIGURES_DIR / fname
            if img_path.exists():
                st.image(str(img_path), caption=caption, use_container_width=True)


if __name__ == "__main__":
    main()
