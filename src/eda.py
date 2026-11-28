"""Exploratory Data Analysis (EDA) and visualization module.

Assigned To:
    Member 3: Oarue-Itseuwa Osione Onoarue (24/2160) — EDA & Visualization Lead
Dependencies:
    Member 2: Iyinbor Benjamin (24/2067) — Cleaned dataset from src/preprocessing.py
"""

from __future__ import annotations

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"


def generate_eda_plots(
    clean_df: pd.DataFrame,
    figures_dir: Path | str = DEFAULT_FIGURES_DIR,
) -> list[Path]:
    """Generate and save EDA visualizations at 180 DPI.

    Args:
        clean_df: Cleaned concrete DataFrame without duplicates.
        figures_dir: Output directory for PNG plots.

    Returns:
        List of generated image paths.
    """
    out_dir = Path(figures_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="deep")

    generated: list[Path] = []

    # 1. Feature & Target Distributions (3x3 grid)
    cols = list(clean_df.columns)
    fig, axes = plt.subplots(3, 3, figsize=(13, 10))
    axes_flat = axes.flatten()
    pretty_names = {
        "cement": "Cement (kg/m³)",
        "slag": "Blast Furnace Slag (kg/m³)",
        "ash": "Fly Ash (kg/m³)",
        "water": "Water (kg/m³)",
        "superplastic": "Superplasticizer (kg/m³)",
        "coarseagg": "Coarse Aggregate (kg/m³)",
        "fineagg": "Fine Aggregate (kg/m³)",
        "age": "Curing Age (days)",
        "strength": "Compressive Strength (MPa)",
    }

    for idx, col in enumerate(cols):
        ax = axes_flat[idx]
        color = "#0F766E" if col == "strength" else "#1B2A4A"
        sns.histplot(clean_df[col], kde=True, ax=ax, color=color, bins=25, alpha=0.75)
        ax.set_title(pretty_names.get(col, col), fontsize=10, fontweight="bold")
        ax.set_xlabel("")
        ax.set_ylabel("Count", fontsize=8)

    fig.suptitle(
        "Concrete Dataset — Feature & Target Distributions (n = 1,005)",
        fontsize=14,
        fontweight="bold",
        y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    dist_path = out_dir / "eda_distributions.png"
    fig.savefig(dist_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    generated.append(dist_path)

    # 2. Correlation Heatmap
    fig, ax = plt.subplots(figsize=(9.5, 7.5))
    corr = clean_df.corr(numeric_only=True)
    sns.heatmap(
        corr,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0,
        square=True,
        linewidths=0.6,
        cbar_kws={"shrink": 0.8},
        ax=ax,
    )
    ax.set_title(
        "Feature Correlation Matrix (Pearson r)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    plt.tight_layout()
    corr_path = out_dir / "eda_correlation.png"
    fig.savefig(corr_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    generated.append(corr_path)

    # 3. Key Physical Relationships (2x2 scatter plots colored by age)
    df_plot = clean_df.copy()
    df_plot["water_cement_ratio"] = df_plot["water"] / (df_plot["cement"] + 1e-5)

    fig, axes = plt.subplots(2, 2, figsize=(12, 9))
    scatter_specs = [
        ("cement", "Cement Content (kg/m³)", "Strength vs. Cement Content"),
        ("water", "Water Content (kg/m³)", "Strength vs. Water Content"),
        ("age", "Curing Age (days)", "Strength vs. Curing Age"),
        (
            "water_cement_ratio",
            "Water-to-Cement Ratio (w/c)",
            "Strength vs. Water-Cement Ratio",
        ),
    ]

    for ax, (x_col, xlabel, title) in zip(axes.flatten(), scatter_specs):
        sc = ax.scatter(
            df_plot[x_col],
            df_plot["strength"],
            c=df_plot["age"],
            cmap="viridis",
            alpha=0.72,
            edgecolors="white",
            linewidth=0.35,
            s=36,
        )
        ax.set_xlabel(xlabel, fontsize=10)
        ax.set_ylabel("Compressive Strength (MPa)", fontsize=10)
        ax.set_title(title, fontsize=11, fontweight="bold")
        cbar = fig.colorbar(sc, ax=ax)
        cbar.set_label("Age (days)", fontsize=8)

    fig.suptitle(
        "Key Civil Engineering Relationships Driving Compressive Strength",
        fontsize=13,
        fontweight="bold",
        y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    rel_path = out_dir / "eda_relationships.png"
    fig.savefig(rel_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    generated.append(rel_path)

    return generated
