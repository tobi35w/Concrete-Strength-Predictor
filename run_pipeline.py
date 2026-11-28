"""End-to-end training, evaluation, and artifact generation runner.

Integrates all Group 5 modules:
    Member 1 (Emezue Chukwuebuka Daniel, 24/2672): Data Acquisition
    Member 2 (Iyinbor Benjamin, 24/2067): Data Cleaning & Preprocessing
    Member 3 (Oarue-Itseuwa Osione Onoarue, 24/2160): EDA & Visualization
    Member 4 (Daodu Oluwaseun James, 24/1370): Feature Engineering
    Member 5 (Kola-Kareem Oladipupo Tobiloba, 24/1133): Baseline Modeling
    Member 6 (Livi-Uzodinma Ugochukwu Daniel, 24/2128): Advanced Modeling
    Member 7 (Dare James Daniel, 24/0781): Hyperparameter Tuning & CV
    Member 8 (Ebenezer Anjolajesu Semilore, 24/2370): Evaluation & Diagnostics
"""

from __future__ import annotations

from src.data_loader import load_concrete_data
from src.eda import generate_eda_plots
from src.evaluate import evaluate_and_plot
from src.preprocessing import clean_and_split_data
from src.train_and_tune import train_tune_and_save


def main() -> None:
    print("=== Group 5 Concrete Strength Predictor Pipeline ===")

    print("\n[1/5] Loading UCI Concrete dataset...")
    raw_df = load_concrete_data()
    print(f"      Loaded {raw_df.shape[0]} rows x {raw_df.shape[1]} columns.")

    print("[2/5] Cleaning data and splitting train/test...")
    clean_df, X_train, X_test, y_train, y_test, cleaning_report = clean_and_split_data(
        raw_df
    )
    print(
        f"      Removed {cleaning_report['duplicate_rows_removed']} duplicate rows -> "
        f"{cleaning_report['clean_rows']} unique rows "
        f"(Train: {cleaning_report['train_rows']}, Test: {cleaning_report['test_rows']})."
    )

    print("[3/5] Generating EDA visualizations...")
    eda_paths = generate_eda_plots(clean_df)
    for p in eda_paths:
        print(f"      Saved {p}")

    print("[4/5] Benchmarking baseline & advanced models and running 5-fold RandomizedSearchCV...")
    metrics_payload = train_tune_and_save(
        X_train, y_train, X_test, y_test, cleaning_report
    )

    print("[5/5] Generating evaluation & dependency workflow plots...")
    eval_paths = evaluate_and_plot(X_test, y_test)
    for p in eval_paths:
        print(f"      Saved {p}")

    print("\n=== Model Benchmark Summary (Sorted by Test R²) ===")
    header = f"{'Model':<26} {'Category':<10} {'CV R²':>8} {'Test R²':>8} {'RMSE':>8} {'MAE':>8}"
    print(header)
    print("-" * len(header))
    for row in metrics_payload["models"]:
        print(
            f"{row['model']:<26} {row['category']:<10} "
            f"{row['cv_r2_mean']:>8.4f} {row['test_r2']:>8.4f} "
            f"{row['test_rmse']:>8.2f} {row['test_mae']:>8.2f}"
        )

    best = metrics_payload["best_model"]
    print(
        f"\nSelected Best Model: {best['model']} | "
        f"Test R² = {best['test_r2']:.4f}, Test RMSE = {best['test_rmse']:.2f} MPa, "
        f"Test MAE = {best['test_mae']:.2f} MPa"
    )


if __name__ == "__main__":
    main()
