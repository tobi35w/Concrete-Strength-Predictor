"""Shared Group 5 member roster, task assignments, and dependency definitions for Concrete IQ.

Assigned To:
    Member 10: Obregoro Iruo-oghene (24/0144) — QA Testing, Documentation & Group Deliverables Coordinator
"""

from __future__ import annotations

GROUP_MEMBERS = [
    {
        "num": 1,
        "name": "Emezue Chukwuebuka Daniel",
        "matric": "24/2672",
        "role": "Project Lead, Configuration & Data Acquisition",
        "phase": "Phase 1: Data & Configuration",
        "files": "src/__init__.py, src/config.py, src/data_loader.py, data/concrete_data.csv, data/README.md",
        "owned_paths": [
            "src/__init__.py",
            "src/config.py",
            "src/data_loader.py",
            "data/concrete_data.csv",
            "data/README.md",
        ],
        "depends_on": "None (Project Kickoff)",
        "unblocks": "Member 2 (Preprocessing), Member 6 (Database), Member 7 (UI System)",
        "reads_from": "data/concrete_data.csv (or UCI Concrete_Data.xls)",
        "saves_to": "src/config.py, src/data_loader.py",
        "can_do_while_waiting": (
            "Set up the shared folder layout, standardize the 8 input feature names and target, "
            "and configure validation bounds and section definitions in src/config.py."
        ),
        "needed_to_do": (
            "Centralize shared paths, model constants, UI field definitions, and dataset loading "
            "from data/concrete_data.csv (with Concrete_Data.xls fallback) and validate all 9 required columns."
        ),
        "what_they_did": (
            "Built src/config.py (FEATURES, FIELDS, SECTIONS, PAGES, and path constants) and "
            "load_dataset() in src/data_loader.py to load and validate the 1,030-row x 9-column UCI dataset."
        ),
    },
    {
        "num": 2,
        "name": "Iyinbor Benjamin",
        "matric": "24/2067",
        "role": "Data Cleaning, Validation & Train/Test Split Engineer",
        "phase": "Phase 1: Data & Configuration",
        "files": "src/preprocessing.py",
        "owned_paths": ["src/preprocessing.py"],
        "depends_on": "Member 1 (src/config.py, src/data_loader.py)",
        "unblocks": "Member 3 (Modeling), Member 4 (Evaluation & Artifacts), Member 5 (Predictor)",
        "reads_from": "src/config.py, src/data_loader.py",
        "saves_to": "src/preprocessing.py (clean_dataset, split_dataset, build_dataset_metadata)",
        "can_do_while_waiting": (
            "Draft clean_dataset() numeric coercion, non-negative filtering, exact-duplicate removal, "
            "and reproducible 80/20 splitting (random_state=42) using a small sample DataFrame."
        ),
        "needed_to_do": (
            "Remove invalid or duplicate records from the 1,030 raw mixes, split the cleaned data "
            "into reproducible 80/20 train/test sets, and compute dataset range metadata."
        ),
        "what_they_did": (
            "Implemented clean_dataset(), split_dataset(), and build_dataset_metadata() in "
            "src/preprocessing.py: removed 25 exact duplicates (1,030 -> 1,005 mixes), created the "
            "804/201 split, and exported min/max/mean feature ranges and observed strength values."
        ),
    },
    {
        "num": 3,
        "name": "Oarue-Itseuwa Osione Onoarue",
        "matric": "24/2160",
        "role": "Machine Learning Training & Baseline Engineer",
        "phase": "Phase 2: Modeling & Persistence",
        "files": "src/modeling.py",
        "owned_paths": ["src/modeling.py"],
        "depends_on": "Member 2 (src/preprocessing.py — 804-row training split)",
        "unblocks": "Member 4 (Evaluation, Cross-Validation & Persistence)",
        "reads_from": "src/config.py, src/preprocessing.py",
        "saves_to": "src/modeling.py (train_random_forest, train_linear_baseline)",
        "can_do_while_waiting": (
            "Configure RandomForestRegressor (200 trees, random_state=42) and LinearRegression "
            "baseline training wrappers against synthetic tabular arrays."
        ),
        "needed_to_do": (
            "Train the primary 200-tree Random Forest Regressor and an ordinary Linear Regression "
            "baseline on the identical 804-row training set for honest comparison."
        ),
        "what_they_did": (
            "Built train_random_forest() and train_linear_baseline() in src/modeling.py using "
            "200 estimators and fixed random_state=42 for reproducible benchmarking."
        ),
    },
    {
        "num": 4,
        "name": "Daodu Oluwaseun James",
        "matric": "24/1370",
        "role": "Model Evaluation, Cross-Validation & Persistence Specialist",
        "phase": "Phase 2: Modeling & Persistence",
        "files": "src/evaluation.py, train_model.py, model/concrete_model.joblib, model/metrics.json",
        "owned_paths": [
            "src/evaluation.py",
            "train_model.py",
            "model/concrete_model.joblib",
            "model/metrics.json",
        ],
        "depends_on": "Member 2 (split_dataset) & Member 3 (train_random_forest, train_linear_baseline)",
        "unblocks": "Member 5 (Prediction Engine) & Member 9 (App Shell & Performance Page)",
        "reads_from": "src/preprocessing.py, src/modeling.py",
        "saves_to": "src/evaluation.py, train_model.py, model/concrete_model.joblib, model/metrics.json",
        "can_do_while_waiting": (
            "Write R2/MAE/RMSE metric calculators, 5-fold cross-validation helpers, feature importance "
            "ranking, and the metrics.json serialization schema."
        ),
        "needed_to_do": (
            "Evaluate Random Forest and Linear Regression on unseen test data, run 5-fold CV, "
            "build test-set comparison records, and persist the model and metrics artifacts."
        ),
        "what_they_did": (
            "Created src/evaluation.py and the root train_model.py pipeline, persisting "
            "model/concrete_model.joblib and model/metrics.json with Test R2, MAE, RMSE, "
            "5-fold CV R2, overfitting check, feature importances, and 201 test records."
        ),
    },
    {
        "num": 5,
        "name": "Kola-Kareem Oladipupo Tobiloba",
        "matric": "24/1133",
        "role": "Prediction Engine, Input Validation & Mix Analytics Lead",
        "phase": "Phase 3: Inference & Backend",
        "files": "src/predictor.py",
        "owned_paths": ["src/predictor.py"],
        "depends_on": "Member 1 (FIELDS, FEATURES) & Member 4 (model/concrete_model.joblib, model/metrics.json)",
        "unblocks": "Member 8 (Dashboard & Strength Predictor Pages)",
        "reads_from": "src/config.py, model/concrete_model.joblib, model/metrics.json",
        "saves_to": "src/predictor.py",
        "can_do_while_waiting": (
            "Implement input error/warning validation, percentile interpretation helpers, "
            "and water-cement / water-binder ratio calculations."
        ),
        "needed_to_do": (
            "Validate user mix inputs against sanity bounds and training ranges, predict strength "
            "with 80% tree-agreement intervals, simulate strength over curing age, and interpret results."
        ),
        "what_they_did": (
            "Implemented validate_inputs(), predict_strength(), strength_over_time(), "
            "interpret_result(), and compute_derived_mix_metrics() in src/predictor.py."
        ),
    },
    {
        "num": 6,
        "name": "Livi-Uzodinma Ugochukwu Daniel",
        "matric": "24/2128",
        "role": "Database & Prediction History Backend Engineer",
        "phase": "Phase 3: Inference & Backend",
        "files": "src/database_manager.py, database.py",
        "owned_paths": ["src/database_manager.py", "database.py"],
        "depends_on": "Member 1 (src/config.py: DB_PATH)",
        "unblocks": "Member 8 (Dashboard & Predictor) & Member 9 (Prediction History Page)",
        "reads_from": "src/config.py (DB_PATH)",
        "saves_to": "src/database_manager.py, database.py, data/predictions.db",
        "can_do_while_waiting": (
            "Design the SQLite predictions table schema and parameterized CRUD functions "
            "using sqlite3 context managers."
        ),
        "needed_to_do": (
            "Build a reliable local SQLite backend storing all mix inputs, timestamps, and predicted "
            "strengths with safe parameterized queries, summary stats, and delete actions."
        ),
        "what_they_did": (
            "Implemented src/database_manager.py and root database.py providing init_db(), "
            "save_prediction(), get_predictions(), get_summary(), delete_prediction(), and "
            "delete_all_predictions()."
        ),
    },
    {
        "num": 7,
        "name": "Dare James Daniel",
        "matric": "24/0781",
        "role": "UI Design System, Theme & Reusable Chart Components Engineer",
        "phase": "Phase 4: UI & Application",
        "files": "style.css, .streamlit/config.toml, src/ui_components.py",
        "owned_paths": ["style.css", ".streamlit/config.toml", "src/ui_components.py"],
        "depends_on": "Member 1 (src/config.py: FEATURES, FIELDS, CSS_PATH)",
        "unblocks": "Member 8 (Core Pages) & Member 9 (Insight Pages & App Shell)",
        "reads_from": "src/config.py",
        "saves_to": "style.css, .streamlit/config.toml, src/ui_components.py",
        "can_do_while_waiting": (
            "Build the black-and-white CSS design tokens, Streamlit theme config, Plotly styling "
            "helper, stat cards, and SVG cube logo."
        ),
        "needed_to_do": (
            "Deliver Concrete IQ's monochrome engineering dashboard theme, responsive CSS layout, "
            "and reusable UI/chart helpers shared across all five pages."
        ),
        "what_they_did": (
            "Authored style.css, .streamlit/config.toml, and src/ui_components.py (CUBE_ICON, "
            "page_header, stat_cards, card_title, style_chart, show_chart, fmt, composition_rows, "
            "and scroll_to_top)."
        ),
    },
    {
        "num": 8,
        "name": "Ebenezer Anjolajesu Semilore",
        "matric": "24/2370",
        "role": "Dashboard & Strength Predictor Pages Engineer",
        "phase": "Phase 4: UI & Application",
        "files": "src/pages_core.py",
        "owned_paths": ["src/pages_core.py"],
        "depends_on": "Member 5 (src/predictor.py), Member 6 (database.py), Member 7 (src/ui_components.py)",
        "unblocks": "Member 9 (App Shell Integration)",
        "reads_from": "src/config.py, src/predictor.py, database.py, src/ui_components.py",
        "saves_to": "src/pages_core.py",
        "can_do_while_waiting": (
            "Build the 4-section input form layout, button callbacks, hero banner, "
            "strength meter HTML, and strength-over-time Plotly chart template."
        ),
        "needed_to_do": (
            "Implement the Dashboard hero and summary view plus the interactive Strength Predictor "
            "form, sample-mix loader, tree-agreement meter, mix composition, and curing timeline."
        ),
        "what_they_did": (
            "Implemented page_dashboard(), page_predictor(), render_result(), render_analysis(), "
            "run_prediction(), and state callbacks in src/pages_core.py."
        ),
    },
    {
        "num": 9,
        "name": "Daniel Peter",
        "matric": "24/1345",
        "role": "History, Model Performance, About Pages & App Shell Engineer",
        "phase": "Phase 4: UI & Application",
        "files": "src/pages_insights.py, app.py, requirements.txt",
        "owned_paths": ["src/pages_insights.py", "app.py", "requirements.txt"],
        "depends_on": "Member 4 (model/*), Member 6 (database.py), Member 7 (src/ui_components.py), Member 8 (src/pages_core.py)",
        "unblocks": "Member 10 (Integration Testing, Docs & Deliverables)",
        "reads_from": "model/concrete_model.joblib, model/metrics.json, style.css, database.py, src/pages_core.py",
        "saves_to": "src/pages_insights.py, app.py",
        "can_do_while_waiting": (
            "Draft the Prediction History cards, CSV export, Performance scatter/importance charts, "
            "About page tables, and sidebar status widget."
        ),
        "needed_to_do": (
            "Build the History, Model Performance, About, and Setup Required pages, and wire all "
            "modules together inside the cached Streamlit app.py entrypoint."
        ),
        "what_they_did": (
            "Created src/pages_insights.py and refactored app.py with cached model/metrics loaders, "
            "scikit-learn version checking, sidebar navigation, and 5-page routing."
        ),
    },
    {
        "num": 10,
        "name": "Obregoro Iruo-oghene",
        "matric": "24/0144",
        "role": "QA Testing, Documentation & Group Deliverables Coordinator",
        "phase": "Phase 5: Verification & Delivery",
        "files": (
            "tests/test_concrete_iq.py, README.md, PROJECT_EXPLANATION.md, "
            "scripts/team_metadata.py, scripts/generate_deliverables.py, deliverables/*"
        ),
        "owned_paths": [
            "tests/test_concrete_iq.py",
            "README.md",
            "PROJECT_EXPLANATION.md",
            "scripts/__init__.py",
            "scripts/team_metadata.py",
            "scripts/generate_deliverables.py",
            "deliverables/Group5_Work_Assignment_and_Handoff_Plan.pdf",
            "deliverables/Group5_Work_Breakdown_and_Dependencies.pdf",
        ],
        "depends_on": "Members 1-9 (all src/ modules, model artifacts, database, and app.py)",
        "unblocks": "Final Group 5 Submission & Defense",
        "reads_from": "All src/ modules, train_model.py, database.py, app.py, model/metrics.json",
        "saves_to": "tests/test_concrete_iq.py, README.md, deliverables/*.pdf",
        "can_do_while_waiting": (
            "Draft the pytest verification cases for data loading, cleaning, prediction bounds, "
            "database CRUD, and Streamlit AppTest smoke checks alongside the PDF templates."
        ),
        "needed_to_do": (
            "Verify end-to-end integration across all 9 upstream members via pytest, maintain "
            "documentation, and compile the Group 5 Work Assignment and Dependency PDF reports."
        ),
        "what_they_did": (
            "Created tests/test_concrete_iq.py, updated README.md with the 10-member architecture, "
            "and generated the Group 5 PDF Work Assignment and Dependency reports."
        ),
    },
]
