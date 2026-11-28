"""Shared Group 5 member roster, task assignments, and dependency definitions."""

from __future__ import annotations

GROUP_MEMBERS = [
    {
        "num": 1,
        "name": "Emezue Chukwuebuka Daniel",
        "matric": "24/2672",
        "role": "Project Lead & Data Acquisition",
        "phase": "Phase 1: Data",
        "files": "src/data_loader.py, dataset/Concrete_Data.xls",
        "depends_on": "None (Project Kickoff)",
        "unblocks": "Member 2 (Data Cleaning & Preprocessing)",
        "needed_to_do": (
            "Adapt the AxelSeanCP/Concrete-Strength-Prediction starting repository, "
            "configure local loading from dataset/Concrete_Data.xls (1,030 samples across "
            "8 mix/age inputs and strength target), standardize column names, and validate schema."
        ),
        "what_they_did": (
            "Implemented load_concrete_data() in src/data_loader.py to load and validate "
            "the 1,030-row x 9-column dataset directly from dataset/Concrete_Data.xls "
            "(with CSV fallback) using xlrd and strict numeric type checks."
        ),
    },
    {
        "num": 2,
        "name": "Iyinbor Benjamin",
        "matric": "24/2067",
        "role": "Data Cleaning & Preprocessing Engineer",
        "phase": "Phase 1: Data",
        "files": "src/preprocessing.py",
        "depends_on": "Member 1 (dataset/Concrete_Data.xls, src/data_loader.py)",
        "unblocks": "Member 3 (EDA) & Member 4 (Feature Engineering)",
        "needed_to_do": (
            "Upgrade upstream preprocessing by removing duplicate records while preserving "
            "valid high-age curing samples (180–365 days) that aggressive IQR filtering "
            "previously discarded, and create a reproducible 80/20 split."
        ),
        "what_they_did": (
            "Built clean_and_split_data() in src/preprocessing.py. Verified 0 missing "
            "values, removed 25 exact duplicate rows (1,030 -> 1,005 unique rows), "
            "preserved valid curing-age samples, and produced an 80/20 split (804 / 201)."
        ),
    },
    {
        "num": 3,
        "name": "Oarue-Itseuwa Osione Onoarue",
        "matric": "24/2160",
        "role": "EDA & Visualization Lead",
        "phase": "Phase 2: EDA & Features",
        "files": "src/eda.py, outputs/figures/eda_*.png",
        "depends_on": "Member 2 (cleaned 1,005-row dataset)",
        "unblocks": "Member 4 (Feature Engineering insights)",
        "needed_to_do": (
            "Analyze feature distributions, skewness, linear correlations, and non-linear "
            "physical interactions between cement, water, curing age, and strength."
        ),
        "what_they_did": (
            "Created generate_eda_plots() in src/eda.py producing 3 high-DPI charts: "
            "eda_distributions.png (3x3 histograms/KDE), eda_correlation.png (Pearson r "
            "heatmap), and eda_relationships.png (strength vs cement, water, age, w/c)."
        ),
    },
    {
        "num": 4,
        "name": "Daodu Oluwaseun James",
        "matric": "24/1370",
        "role": "Feature Engineering Specialist",
        "phase": "Phase 2: EDA & Features",
        "files": "src/features.py",
        "depends_on": "Member 2 (cleaned data) & Member 3 (EDA insights)",
        "unblocks": "Member 5 (Baseline Models), Member 6 (Advanced Models), Member 9 (App/CLI)",
        "needed_to_do": (
            "Translate civil engineering domain knowledge into leak-free sklearn "
            "pipeline features capturing binder totals, water-cement ratios, and "
            "logarithmic curing time."
        ),
        "what_they_did": (
            "Implemented ConcreteFeatureEngineer (BaseEstimator, TransformerMixin) in "
            "src/features.py adding 7 domain features (total_binder, water_cement_ratio, "
            "water_binder_ratio, total_aggregate, aggregate_binder_ratio, "
            "fine_to_coarse_ratio, log_age) for 15 total features."
        ),
    },
    {
        "num": 5,
        "name": "Kola-Kareem Oladipupo Tobiloba",
        "matric": "24/1133",
        "role": "Baseline Modeling Engineer",
        "phase": "Phase 3: Modeling",
        "files": "src/models_baseline.py",
        "depends_on": "Member 4 (ConcreteFeatureEngineer & train/test split)",
        "unblocks": "Member 6 (Advanced Models) & Member 7 (Tuning)",
        "needed_to_do": (
            "Wrap upstream non-tree models (KNN, SVR) alongside Linear and Ridge "
            "regression inside leak-free sklearn Pipelines with single-pass 5-fold CV."
        ),
        "what_they_did": (
            "Built build_baseline_models() and shared evaluate_model_suite() in "
            "src/models_baseline.py benchmarking Linear Regression, Ridge Regression, "
            "KNN Regressor, and SVR (RBF) via single-pass cross_validate."
        ),
    },
    {
        "num": 6,
        "name": "Livi-Uzodinma Ugochukwu Daniel",
        "matric": "24/2128",
        "role": "Advanced & Ensemble Modeling Engineer",
        "phase": "Phase 3: Modeling",
        "files": "src/models_advanced.py",
        "depends_on": "Member 4 (engineered features) & Member 5 (baseline benchmarks)",
        "unblocks": "Member 7 (Hyperparameter Tuning)",
        "needed_to_do": (
            "Upgrade upstream shallow ensembles (16 trees) to properly sized bagging and "
            "boosting regressors to capture non-linear mix interactions."
        ),
        "what_they_did": (
            "Implemented build_advanced_models() in src/models_advanced.py benchmarking "
            "Random Forest (150 trees), Extra Trees (150 trees), Gradient Boosting (200), "
            "and HistGradientBoosting (200) under identical 5-fold CV and test protocols."
        ),
    },
    {
        "num": 7,
        "name": "Dare James Daniel",
        "matric": "24/0781",
        "role": "Hyperparameter Tuning & Cross-Validation Engineer",
        "phase": "Phase 4: Tuning",
        "files": "src/train_and_tune.py, models/best_model.joblib, outputs/metrics.json",
        "depends_on": "Member 5 & Member 6 (all 8 baseline & advanced candidate pipelines)",
        "unblocks": "Member 8 (Evaluation) & Member 9 (Web App + CLI)",
        "needed_to_do": (
            "Run systematic 5-fold hyperparameter tuning on Gradient Boosting, select "
            "the overall best generalized model across all 9 candidates, and persist artifacts."
        ),
        "what_they_did": (
            "Created train_tune_and_save() in src/train_and_tune.py running 5-fold "
            "RandomizedSearchCV (12 iterations) on Gradient Boosting, saving "
            "models/best_model.joblib and full 9-model metrics to outputs/metrics.json."
        ),
    },
    {
        "num": 8,
        "name": "Ebenezer Anjolajesu Semilore",
        "matric": "24/2370",
        "role": "Model Evaluation & Interpretability Analyst",
        "phase": "Phase 5: Delivery",
        "files": "src/evaluate.py, outputs/figures/eval_*.png, dependency_workflow.png",
        "depends_on": "Member 7 (models/best_model.joblib, outputs/metrics.json)",
        "unblocks": "Member 10 (Presentation, PDF Report & Integration Tests)",
        "needed_to_do": (
            "Audit final model generalization via residual diagnostics, predicted-vs-actual "
            "plots, multi-model benchmark charts, and feature importance explanations."
        ),
        "what_they_did": (
            "Built evaluate_and_plot() and generate_dependency_workflow_diagram() in "
            "src/evaluate.py generating eval_model_comparison.png, eval_predicted_vs_actual.png, "
            "eval_residuals.png, eval_feature_importance.png, and dependency_workflow.png."
        ),
    },
    {
        "num": 9,
        "name": "Daniel Peter",
        "matric": "24/1345",
        "role": "Application & Deployment Engineer (Web App + CLI)",
        "phase": "Phase 5: Delivery",
        "files": "app.py, predict_cli.py",
        "depends_on": "Member 4 (src/features.py) & Member 7 (models/best_model.joblib)",
        "unblocks": "Member 10 (End-to-End Integration Testing & Demo)",
        "needed_to_do": (
            "Deliver both an interactive Streamlit web app for real-time concrete mix "
            "testing and a scriptable CLI predictor returning MPa, psi, and concrete grade."
        ),
        "what_they_did": (
            "Built predict_cli.py (argparse CLI with concrete grade classification) and "
            "app.py (interactive Streamlit dashboard with mix presets, sliders, w/c ratio, "
            "MPa/psi output, and embedded EDA/evaluation charts)."
        ),
    },
    {
        "num": 10,
        "name": "Obregoro Iruo-oghene",
        "matric": "24/0144",
        "role": "Testing, Documentation & Presentation Coordinator",
        "phase": "Phase 5: Delivery",
        "files": "tests/test_pipeline.py, README.md, requirements.txt, deliverables/*",
        "depends_on": "Members 1–9 (all code modules, metrics, figures, and app)",
        "unblocks": "Final Project Submission & Group Defense",
        "needed_to_do": (
            "Verify end-to-end pipeline correctness with automated pytest tests, write "
            "reproducible documentation, and compile the Group 5 PowerPoint and PDF report."
        ),
        "what_they_did": (
            "Created tests/test_pipeline.py, README.md, requirements.txt, and "
            "scripts/generate_pptx.py + scripts/generate_pdf.py to deliver the 12-slide "
            "PowerPoint deck and comprehensive PDF dependency report."
        ),
    },
]
