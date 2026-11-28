"""Model evaluation, interpretability, and workflow visualization module.

Assigned To:
    Member 8: Ebenezer Anjolajesu Semilore (24/2370) — Model Evaluation & Interpretability Analyst
Dependencies:
    Member 7: Dare James Daniel (24/0781) — models/best_model.joblib & outputs/metrics.json
"""

from __future__ import annotations

import json
from pathlib import Path
import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.inspection import permutation_importance

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_PATH = PROJECT_ROOT / "models" / "best_model.joblib"
DEFAULT_METRICS_PATH = PROJECT_ROOT / "outputs" / "metrics.json"
DEFAULT_FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"


def generate_dependency_workflow_diagram(
    figures_dir: Path | str = DEFAULT_FIGURES_DIR,
) -> Path:
    """Create a 5-phase horizontal dependency workflow diagram for Members 1-10."""
    out_dir = Path(figures_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(14, 6.2))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6.5)
    ax.axis("off")

    phase_colors = {
        1: ("#1B2A4A", "#E2E8F0"),
        2: ("#0F766E", "#CCFBF1"),
        3: ("#1D4ED8", "#DBEAFE"),
        4: ("#7C3AED", "#EDE9FE"),
        5: ("#B45309", "#FEF3C7"),
    }

    nodes = [
        # (id, x, y, w, h, phase, title, subtitle)
        ("M1", 0.3, 4.1, 2.3, 1.5, 1, "M1: Emezue C. Daniel", "Project Lead &\nData Acquisition\n(data_loader.py)"),
        ("M2", 0.3, 1.3, 2.3, 1.5, 1, "M2: Iyinbor Benjamin", "Data Cleaning &\nPreprocessing\n(preprocessing.py)"),
        ("M3", 3.1, 4.1, 2.3, 1.5, 2, "M3: Oarue-Itseuwa O.", "EDA & Visualization\nLead\n(eda.py)"),
        ("M4", 3.1, 1.3, 2.3, 1.5, 2, "M4: Daodu O. James", "Feature Engineering\nSpecialist\n(features.py)"),
        ("M5", 5.9, 4.1, 2.3, 1.5, 3, "M5: Kola-Kareem O. T.", "Baseline Modeling\nEngineer\n(models_baseline.py)"),
        ("M6", 5.9, 1.3, 2.3, 1.5, 3, "M6: Livi-Uzodinma U. D.", "Advanced Ensemble\nModeling\n(models_advanced.py)"),
        ("M7", 8.7, 2.7, 2.3, 1.5, 4, "M7: Dare J. Daniel", "Hyperparameter Tuning\n& Cross-Validation\n(train_and_tune.py)"),
        ("M8", 11.4, 4.3, 2.3, 1.4, 5, "M8: Ebenezer A. S.", "Model Evaluation &\nInterpretability\n(evaluate.py)"),
        ("M9", 11.4, 2.4, 2.3, 1.4, 5, "M9: Daniel Peter", "Web App & CLI\nDeployment\n(app.py, predict_cli.py)"),
        ("M10", 11.4, 0.5, 2.3, 1.4, 5, "M10: Obregoro I.", "Tests, Docs, PPTX\n& PDF Coordinator\n(pytest, deliverables)"),
    ]

    pos_map = {n[0]: (n[1], n[2], n[3], n[4]) for n in nodes}

    # Phase headers
    phase_headers = [
        (1.45, "Phase 1: Data"),
        (4.25, "Phase 2: EDA & Features"),
        (7.05, "Phase 3: Modeling"),
        (9.85, "Phase 4: Tuning"),
        (12.55, "Phase 5: Delivery"),
    ]
    for px, label in phase_headers:
        ax.text(
            px,
            6.1,
            label,
            ha="center",
            va="center",
            fontsize=10.5,
            fontweight="bold",
            color="#1E293B",
            bbox=dict(boxstyle="round,pad=0.35", fc="#F1F5F9", ec="#CBD5E1"),
        )

    for nid, x, y, w, h, phase, title, sub in nodes:
        edge_c, fill_c = phase_colors[phase]
        box = patches.FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.06,rounding_size=0.12",
            linewidth=1.8,
            edgecolor=edge_c,
            facecolor=fill_c,
        )
        ax.add_patch(box)
        ax.text(
            x + w / 2,
            y + h - 0.30,
            title,
            ha="center",
            va="center",
            fontsize=8.6,
            fontweight="bold",
            color=edge_c,
        )
        ax.text(
            x + w / 2,
            y + (h - 0.35) / 2,
            sub,
            ha="center",
            va="center",
            fontsize=7.6,
            color="#1E293B",
        )

    def arrow(src: str, dst: str, rad: float = 0.0):
        sx, sy, sw, sh = pos_map[src]
        dx, dy, dw, dh = pos_map[dst]
        if abs(sx - dx) < 0.2:  # vertical arrow
            start = (sx + sw / 2, sy if sy > dy else sy + sh)
            end = (dx + dw / 2, dy + dh if sy > dy else dy)
        else:
            start = (sx + sw, sy + sh / 2)
            end = (dx, dy + dh / 2)
        ax.annotate(
            "",
            xy=end,
            xytext=start,
            arrowprops=dict(
                arrowstyle="-|>,head_width=0.28,head_length=0.45",
                color="#475569",
                lw=1.6,
                connectionstyle=f"arc3,rad={rad}",
            ),
        )

    arrow("M1", "M2")
    arrow("M2", "M3", rad=-0.12)
    arrow("M2", "M4")
    arrow("M3", "M4")
    arrow("M4", "M5", rad=-0.12)
    arrow("M4", "M6")
    arrow("M5", "M6")
    arrow("M5", "M7", rad=-0.1)
    arrow("M6", "M7", rad=0.1)
    arrow("M7", "M8", rad=-0.12)
    arrow("M7", "M9")
    arrow("M8", "M10", rad=0.35)
    arrow("M9", "M10")

    ax.set_title(
        "Group 5 — Concrete Strength Predictor Task Dependency Workflow (Members 1–10)",
        fontsize=13,
        fontweight="bold",
        color="#0F172A",
        pad=8,
    )
    plt.tight_layout()
    out_path = out_dir / "dependency_workflow.png"
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return out_path


def evaluate_and_plot(
    X_test: pd.DataFrame,
    y_test: pd.Series,
    model_path: Path | str = DEFAULT_MODEL_PATH,
    metrics_path: Path | str = DEFAULT_METRICS_PATH,
    figures_dir: Path | str = DEFAULT_FIGURES_DIR,
) -> list[Path]:
    """Generate model comparison, diagnostics, and interpretability plots."""
    out_dir = Path(figures_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    best_pipe = joblib.load(model_path)
    with open(metrics_path, "r", encoding="utf-8") as f:
        metrics_data = json.load(f)

    models_df = pd.DataFrame(metrics_data["models"]).sort_values(
        "test_r2", ascending=True
    )
    best_meta = metrics_data["best_model"]

    generated: list[Path] = []

    # 1. Model Comparison (Test R2 & RMSE)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.5))
    cat_palette = {
        "Baseline": "#64748B",
        "Advanced": "#0F766E",
        "Tuned": "#1D4ED8",
    }
    colors = [cat_palette.get(c, "#1B2A4A") for c in models_df["category"]]

    bars1 = ax1.barh(models_df["model"], models_df["test_r2"], color=colors)
    ax1.set_xlim(0, 1.05)
    ax1.set_xlabel("Test R² Score (Higher is Better)", fontsize=10)
    ax1.set_title("Model Comparison — Test R²", fontsize=11.5, fontweight="bold")
    for bar in bars1:
        w = bar.get_width()
        ax1.text(w + 0.012, bar.get_y() + bar.get_height() / 2, f"{w:.4f}", va="center", fontsize=8.5)

    bars2 = ax2.barh(models_df["model"], models_df["test_rmse"], color=colors)
    ax2.set_xlim(0, models_df["test_rmse"].max() * 1.18)
    ax2.set_xlabel("Test RMSE in MPa (Lower is Better)", fontsize=10)
    ax2.set_title("Model Comparison — Test RMSE", fontsize=11.5, fontweight="bold")
    ax2.set_yticklabels([])
    for bar in bars2:
        w = bar.get_width()
        ax2.text(w + 0.15, bar.get_y() + bar.get_height() / 2, f"{w:.2f}", va="center", fontsize=8.5)

    legend_handles = [
        patches.Patch(color=col, label=lbl) for lbl, col in cat_palette.items()
    ]
    ax2.legend(handles=legend_handles, loc="lower right", frameon=True)
    fig.suptitle(
        f"Concrete Strength Predictor — Benchmark Across {len(models_df)} Models",
        fontsize=13.5,
        fontweight="bold",
        y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    comp_path = out_dir / "eval_model_comparison.png"
    fig.savefig(comp_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    generated.append(comp_path)

    # 2. Predicted vs Actual
    y_pred = best_pipe.predict(X_test)
    fig, ax = plt.subplots(figsize=(7.5, 6.2))
    ax.scatter(
        y_test,
        y_pred,
        color="#0F766E",
        alpha=0.75,
        edgecolors="white",
        linewidth=0.5,
        s=48,
        label="Test Samples",
    )
    min_v = min(float(y_test.min()), float(y_pred.min())) - 2
    max_v = max(float(y_test.max()), float(y_pred.max())) + 2
    ax.plot([min_v, max_v], [min_v, max_v], "--", color="#B91C1C", lw=2, label="Ideal Fit (y = x)")
    ax.set_xlim(min_v, max_v)
    ax.set_ylim(min_v, max_v)
    ax.set_xlabel("Actual Compressive Strength (MPa)", fontsize=10.5)
    ax.set_ylabel("Predicted Compressive Strength (MPa)", fontsize=10.5)
    ax.set_title(
        f"Predicted vs. Actual Strength — {best_meta['model']}",
        fontsize=12,
        fontweight="bold",
    )
    stats_box = (
        f"Test R² = {best_meta['test_r2']:.4f}\n"
        f"Test RMSE = {best_meta['test_rmse']:.2f} MPa\n"
        f"Test MAE = {best_meta['test_mae']:.2f} MPa\n"
        f"5-Fold CV R² = {best_meta['cv_r2_mean']:.4f}"
    )
    ax.text(
        0.05,
        0.95,
        stats_box,
        transform=ax.transAxes,
        va="top",
        fontsize=9.5,
        bbox=dict(boxstyle="round,pad=0.45", fc="#F8FAFC", ec="#1B2A4A"),
    )
    ax.legend(loc="lower right")
    plt.tight_layout()
    pva_path = out_dir / "eval_predicted_vs_actual.png"
    fig.savefig(pva_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    generated.append(pva_path)

    # 3. Residual Diagnostics
    residuals = y_test.to_numpy() - y_pred
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2))
    sns.histplot(residuals, kde=True, ax=ax1, color="#1B2A4A", bins=24, alpha=0.8)
    ax1.axvline(0, color="#B91C1C", linestyle="--", lw=1.6)
    ax1.set_xlabel("Residual (Actual − Predicted, MPa)", fontsize=10)
    ax1.set_ylabel("Frequency", fontsize=10)
    ax1.set_title("Residual Error Distribution", fontsize=11.5, fontweight="bold")

    ax2.scatter(
        y_pred,
        residuals,
        color="#1D4ED8",
        alpha=0.72,
        edgecolors="white",
        linewidth=0.4,
        s=42,
    )
    ax2.axhline(0, color="#B91C1C", linestyle="--", lw=1.6)
    ax2.set_xlabel("Predicted Strength (MPa)", fontsize=10)
    ax2.set_ylabel("Residual (MPa)", fontsize=10)
    ax2.set_title("Residuals vs. Predicted Strength", fontsize=11.5, fontweight="bold")

    fig.suptitle(
        f"Residual Diagnostics — {best_meta['model']}",
        fontsize=13,
        fontweight="bold",
        y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    res_path = out_dir / "eval_residuals.png"
    fig.savefig(res_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    generated.append(res_path)

    # 4. Feature Importance (Model intrinsic on engineered features + raw permutation importance)
    feat_transformer = best_pipe.named_steps["features"]
    estimator = best_pipe.named_steps["model"]
    eng_names = list(feat_transformer.get_feature_names_out())

    if hasattr(estimator, "feature_importances_"):
        importances = estimator.feature_importances_
        imp_df = (
            pd.DataFrame({"feature": eng_names, "importance": importances})
            .sort_values("importance", ascending=True)
        )
        title = f"Top Engineered & Raw Feature Importances ({best_meta['model']})"
        xlabel = "Normalized Tree Feature Importance"
    else:
        perm = permutation_importance(
            best_pipe, X_test, y_test, n_repeats=15, random_state=42, n_jobs=-1
        )
        imp_df = (
            pd.DataFrame(
                {"feature": list(X_test.columns), "importance": perm.importances_mean}
            )
            .sort_values("importance", ascending=True)
        )
        title = f"Permutation Feature Importance ({best_meta['model']})"
        xlabel = "Mean R² Decrease When Permuted"

    fig, ax = plt.subplots(figsize=(9.5, 6))
    bar_colors = [
        "#0F766E" if f not in X_test.columns else "#1B2A4A" for f in imp_df["feature"]
    ]
    bars = ax.barh(imp_df["feature"], imp_df["importance"], color=bar_colors)
    ax.set_xlim(0, imp_df["importance"].max() * 1.18)
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_title(title, fontsize=12, fontweight="bold")
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.004, bar.get_y() + bar.get_height() / 2, f"{w:.3f}", va="center", fontsize=8.5)
    legend_handles = [
        patches.Patch(color="#1B2A4A", label="Raw Mix Ingredient / Age"),
        patches.Patch(color="#0F766E", label="Engineered Civil Ratio / Log Age"),
    ]
    ax.legend(handles=legend_handles, loc="lower right")
    plt.tight_layout()
    imp_path = out_dir / "eval_feature_importance.png"
    fig.savefig(imp_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    generated.append(imp_path)

    # 5. Dependency Workflow Diagram
    generated.append(generate_dependency_workflow_diagram(out_dir))

    return generated
