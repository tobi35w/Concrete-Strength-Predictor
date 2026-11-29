"""Machine learning model training and baseline comparison module for Concrete IQ.

Assigned To:
    Member 3: Oarue-Itseuwa Osione Onoarue (24/2160) — Machine Learning Training & Baseline Engineer
Dependencies:
    Member 2 (src/preprocessing.py — cleaned 80/20 training split)
"""

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression

from src.config import N_TREES, RANDOM_STATE


def train_random_forest(X_train: pd.DataFrame, y_train: pd.Series) -> RandomForestRegressor:
    """Train the 200-tree Random Forest Regressor on the training split."""
    model = RandomForestRegressor(n_estimators=N_TREES, random_state=RANDOM_STATE, n_jobs=-1)
    model.fit(X_train, y_train)
    return model


def train_linear_baseline(X_train: pd.DataFrame, y_train: pd.Series) -> LinearRegression:
    """Train an ordinary Linear Regression baseline on the same training split."""
    return LinearRegression().fit(X_train, y_train)
