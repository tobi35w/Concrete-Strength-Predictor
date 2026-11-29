"""
app.py
======
CONCRETE IQ: the web application, built with Streamlit.

Assigned To:
    Member 9: Daniel Peter (24/1345) — History, Model Performance, About Pages & App Shell Engineer
Dependencies:
    Member 1 (src/config.py), Member 4 (model/*), Member 6 (database.py),
    Member 7 (style.css, .streamlit/config.toml), Member 8 (src/pages_core.py),
    Member 9 (src/pages_insights.py)

Start it from inside the project folder with:

    streamlit run app.py
"""

import json

import joblib
import sklearn
import streamlit as st

import database as db
from src.config import CSS_PATH, METRICS_PATH, MODEL_PATH
from src.pages_core import keep_input_values, page_dashboard, page_predictor
from src.pages_insights import (
    page_about,
    page_history,
    page_performance,
    page_setup_required,
    render_sidebar,
)

# =============================================================================
# 1. PAGE SETUP
# =============================================================================
st.set_page_config(
    page_title="Concrete IQ · Strength Predictor",
    page_icon="⬛",
    layout="wide",
    initial_sidebar_state="auto",  # open on desktop, collapsed on phones
)


# =============================================================================
# 2. LOADING THE TRAINED MODEL AND ITS SAVED RESULTS
# =============================================================================
@st.cache_resource(show_spinner="Loading model…")
def load_model_bundle(file_modified_time: float) -> dict:
    """Load the saved model file once and keep it in memory.

    `file_modified_time` is only passed in so that Streamlit reloads the
    model automatically if you retrain it while the app is running.
    """
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_metrics(file_modified_time: float) -> dict:
    """Load the evaluation results that train_model.py saved."""
    with open(METRICS_PATH, encoding="utf-8") as f:
        return json.load(f)


# =============================================================================
# 3. MAIN APPLICATION ENTRYPOINT
# =============================================================================
def main():
    st.html(CSS_PATH)  # load the custom black-and-white styling
    db.init_db()
    st.session_state.setdefault("page", "Dashboard")

    # The app needs the files created by train_model.py.
    if not MODEL_PATH.exists() or not METRICS_PATH.exists():
        page_setup_required("No trained model was found in the model/ folder.")
        return
    try:
        bundle = load_model_bundle(MODEL_PATH.stat().st_mtime)
        metrics = load_metrics(METRICS_PATH.stat().st_mtime)
    except Exception as error:  # e.g. a damaged file or an incompatible library version
        page_setup_required(f"The saved model could not be loaded ({error}). Retrain it to fix this.")
        return

    # A model saved by a different scikit-learn version may behave differently.
    version_note = ""
    if bundle["sklearn_version"] != sklearn.__version__:
        version_note = (f"Model saved with scikit-learn {bundle['sklearn_version']}, you have "
                        f"{sklearn.__version__}. Run python train_model.py to retrain.")

    keep_input_values()
    render_sidebar(metrics, version_note)

    page = st.session_state.page
    if page == "Dashboard":
        page_dashboard(metrics)
    elif page == "Strength Predictor":
        page_predictor(bundle["model"], metrics)
    elif page == "Prediction History":
        page_history()
    elif page == "Model Performance":
        page_performance(metrics)
    else:
        page_about(metrics)


if __name__ == "__main__":
    main()
