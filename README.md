# Concrete Strength Predictor

Group 5 Machine Learning Project (Python)

## Overview

Concrete Strength Predictor is an end-to-end Python machine learning application that predicts concrete compressive strength (in MPa and psi) from eight mix-design ingredients and curing age.

The project adapts the dataset and baseline scope from AxelSeanCP/Concrete-Strength-Prediction and upgrades it into a modular, leak-free scikit-learn pipeline with domain feature engineering, cross-validated hyperparameter tuning, automated tests, a command-line predictor, and an interactive Streamlit web app.

## Key Features and Improvements

1. Leak-Free Pipelines (`src/features.py`, `src/models_baseline.py`, `src/models_advanced.py`): Wraps feature engineering, scaling, and regression models inside `sklearn.pipeline.Pipeline` to prevent train/test data leakage.
2. Data Cleaning (`src/preprocessing.py`): Removes 25 exact duplicate records (1,030 raw rows to 1,005 unique rows; 804 training and 201 test samples) while retaining valid 180 to 365 day curing records.
3. Civil Engineering Features (`ConcreteFeatureEngineer`): Computes seven domain features (`total_binder`, `water_cement_ratio`, `water_binder_ratio`, `total_aggregate`, `aggregate_binder_ratio`, `fine_to_coarse_ratio`, and `log_age`).
4. Model Benchmarking and Tuning (`src/train_and_tune.py`): Evaluates nine baseline and ensemble models with 5-fold cross-validation and optimizes Gradient Boosting via `RandomizedSearchCV`.
5. Interactive Deployment and QA (`app.py`, `predict_cli.py`, `tests/test_pipeline.py`): Provides a Streamlit web dashboard, a CLI prediction utility with structural concrete grade classification, and a `pytest` test suite.

## Group 5 Members and Responsibilities

1. Emezue Chukwuebuka Daniel (24/2672)
   Role: Project Lead and Data Acquisition
   Files: `src/data_loader.py`, `dataset/Concrete_Data.xls`
   Dependency: Project kickoff (no upstream dependency)

2. Iyinbor Benjamin (24/2067)
   Role: Data Cleaning and Preprocessing Engineer
   Files: `src/preprocessing.py`
   Dependency: Member 1

3. Oarue-Itseuwa Osione Onoarue (24/2160)
   Role: Exploratory Data Analysis and Visualization Lead
   Files: `src/eda.py`, `outputs/figures/eda_*.png`
   Dependency: Member 2

4. Daodu Oluwaseun James (24/1370)
   Role: Feature Engineering Specialist
   Files: `src/features.py`
   Dependency: Members 2 and 3

5. Kola-Kareem Oladipupo Tobiloba (24/1133)
   Role: Baseline Modeling Engineer
   Files: `src/models_baseline.py`
   Dependency: Member 4

6. Livi-Uzodinma Ugochukwu Daniel (24/2128)
   Role: Advanced and Ensemble Modeling Engineer
   Files: `src/models_advanced.py`
   Dependency: Members 4 and 5

7. Dare James Daniel (24/0781)
   Role: Hyperparameter Tuning and Cross-Validation Engineer
   Files: `src/train_and_tune.py`, `models/best_model.joblib`, `outputs/metrics.json`
   Dependency: Members 5 and 6

8. Ebenezer Anjolajesu Semilore (24/2370)
   Role: Model Evaluation and Interpretability Analyst
   Files: `src/evaluate.py`, `outputs/figures/eval_*.png`
   Dependency: Member 7

9. Daniel Peter (24/1345)
   Role: Application and Deployment Engineer
   Files: `app.py`, `predict_cli.py`
   Dependency: Members 4 and 7

10. Obregoro Iruo-oghene (24/0144)
    Role: Testing, Documentation, and Presentation Coordinator
    Files: `tests/test_pipeline.py`, `README.md`, `requirements.txt`, `scripts/generate_*.py`, `deliverables/*`
    Dependency: Members 1 through 9

## Model Benchmark Results

Evaluated on 1,005 unique concrete mix records (804 train / 201 test, 5-fold cross-validation):

1. Tuned Gradient Boosting (Selected Best Model): CV R2 = 0.9241, Test R2 = 0.9438, Test RMSE = 4.09 MPa, Test MAE = 2.66 MPa
2. Gradient Boosting: CV R2 = 0.9224, Test R2 = 0.9425, Test RMSE = 4.14 MPa, Test MAE = 2.80 MPa
3. HistGradientBoosting: CV R2 = 0.9207, Test R2 = 0.9364, Test RMSE = 4.35 MPa, Test MAE = 2.72 MPa
4. Extra Trees: CV R2 = 0.9017, Test R2 = 0.9271, Test RMSE = 4.66 MPa, Test MAE = 2.92 MPa
5. Random Forest: CV R2 = 0.9005, Test R2 = 0.9200, Test RMSE = 4.89 MPa, Test MAE = 3.47 MPa
6. SVR (RBF): CV R2 = 0.8743, Test R2 = 0.8907, Test RMSE = 5.71 MPa, Test MAE = 3.79 MPa
7. KNN Regressor: CV R2 = 0.8084, Test R2 = 0.8467, Test RMSE = 6.76 MPa, Test MAE = 5.07 MPa
8. Ridge Regression: CV R2 = 0.8207, Test R2 = 0.8157, Test RMSE = 7.42 MPa, Test MAE = 5.68 MPa
9. Linear Regression: CV R2 = 0.8210, Test R2 = 0.8144, Test RMSE = 7.44 MPa, Test MAE = 5.68 MPa

## Project Structure

* `dataset/`: UCI Concrete dataset (`Concrete_Data.xls`) and dataset documentation (`Concrete_Readme.txt`)
* `src/`: Modular data loading, cleaning, EDA, feature engineering, training, tuning, and evaluation modules
* `models/`: Serialized best model pipeline (`best_model.joblib`)
* `outputs/`: Benchmark metrics (`metrics.json`) and generated figures (`outputs/figures/`)
* `deliverables/`: Group 5 PowerPoint presentation (`.pptx`) and Work Breakdown and Dependencies report (`.pdf`)
* `scripts/`: Automated presentation and PDF report generators
* `tests/`: Automated `pytest` verification suite
* `app.py`: Interactive Streamlit web application
* `predict_cli.py`: Command-line strength prediction script
* `concrete_strength_predictive_analytics.py`: Main end-to-end training and evaluation entry point

## Installation and Usage

Install required Python packages:

```bash
pip install -r requirements.txt
```

Run the full training, tuning, and evaluation pipeline:

```bash
python concrete_strength_predictive_analytics.py
```

Predict concrete strength from the command line:

```bash
python predict_cli.py --cement 350 --slag 50 --ash 0 --water 175 --superplastic 5 --coarseagg 1000 --fineagg 800 --age 28
```

Launch the interactive Streamlit web application:

```bash
streamlit run app.py
```

Run automated tests:

```bash
pytest -v
```

## Deliverables

* PowerPoint Presentation: `deliverables/Group5_Concrete_Strength_Predictor.pptx`
* Work Breakdown and Dependency Report: `deliverables/Group5_Work_Breakdown_and_Dependencies.pdf`
* Saved Model Artifact: `models/best_model.joblib`
* Evaluation Metrics: `outputs/metrics.json`

## Reference Repositories

* https://github.com/AxelSeanCP/Concrete-Strength-Prediction
* https://github.com/PrathicaShettyM/ConcreteStrengthPrediction
* https://github.com/mtaimoor1407/Concrete-Strength-Predictor
* https://github.com/Laurentius96/Regression_Applied_to_Materials_Engineering
* https://github.com/deringirish/concrete-strength-prediction-decision-tree-regression
* https://github.com/BhaveshBhakta/Concrete-Strength-Prediction-Using-ML
* https://github.com/rooshmica/Concrete-Compressive-Strength-Prediction
* https://github.com/Mythili-Pandiyarajan/concrete-strength-prediction
