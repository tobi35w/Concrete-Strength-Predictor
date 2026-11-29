"""Shared configuration, paths, schema, and UI field definitions for Concrete IQ.

Assigned To:
    Member 1: Emezue Chukwuebuka Daniel (24/2672) — Project Lead, Configuration & Data Acquisition
Dependencies:
    None (Project Kickoff)
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Project Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "model"

CSV_PATH = DATA_DIR / "concrete_data.csv"     # clean CSV (shipped with the project)
XLS_PATH = DATA_DIR / "Concrete_Data.xls"     # original UCI file (optional fallback)
MODEL_PATH = MODEL_DIR / "concrete_model.joblib"
METRICS_PATH = MODEL_DIR / "metrics.json"
DB_PATH = DATA_DIR / "predictions.db"
CSS_PATH = BASE_DIR / "style.css"

DATASET_PAGE = "https://archive.ics.uci.edu/dataset/165/concrete+compressive+strength"

# ---------------------------------------------------------------------------
# Dataset & Model Constants
# ---------------------------------------------------------------------------
# The eight input variables (features), in the same order as the UCI file.
FEATURES = [
    "cement",               # kg/m³
    "blast_furnace_slag",   # kg/m³
    "fly_ash",              # kg/m³
    "water",                # kg/m³
    "superplasticizer",     # kg/m³
    "coarse_aggregate",     # kg/m³
    "fine_aggregate",       # kg/m³
    "age",                  # days
]
TARGET = "strength"         # compressive strength in MPa (what we predict)

TEST_SIZE = 0.20            # 20% of the data is held back for testing
RANDOM_STATE = 42           # fixed seed so results are the same every run
N_TREES = 200               # number of decision trees in the forest

# ---------------------------------------------------------------------------
# UI Field Definitions, Sections & Navigation Pages
# ---------------------------------------------------------------------------
# Every input field. "max" is a sanity limit: anything above it is physically
# unrealistic and treated as an input error. "positive" means the value must
# be greater than zero (a concrete mix always contains cement, water, etc.).
FIELDS = {
    "cement":             {"label": "Cement",             "unit": "kg/m³", "placeholder": "e.g. 350", "max": 1000.0, "positive": True},
    "blast_furnace_slag": {"label": "Blast Furnace Slag", "unit": "kg/m³", "placeholder": "e.g. 100", "max": 600.0,  "positive": False},
    "fly_ash":            {"label": "Fly Ash",            "unit": "kg/m³", "placeholder": "e.g. 0",   "max": 400.0,  "positive": False},
    "water":              {"label": "Water",              "unit": "kg/m³", "placeholder": "e.g. 180", "max": 400.0,  "positive": True},
    "superplasticizer":   {"label": "Superplasticizer",   "unit": "kg/m³", "placeholder": "e.g. 6",   "max": 60.0,   "positive": False},
    "coarse_aggregate":   {"label": "Coarse Aggregate",   "unit": "kg/m³", "placeholder": "e.g. 970", "max": 1600.0, "positive": True},
    "fine_aggregate":     {"label": "Fine Aggregate",     "unit": "kg/m³", "placeholder": "e.g. 770", "max": 1400.0, "positive": True},
    "age":                {"label": "Age",                "unit": "days",  "placeholder": "e.g. 28",  "max": 365,    "positive": True},
}

# The form is split into four logical sections.
SECTIONS = [
    {"number": "01", "title": "Cementitious Materials",
     "text": "Binders that react with water and give concrete its strength.",
     "fields": ["cement", "blast_furnace_slag", "fly_ash"]},
    {"number": "02", "title": "Water & Chemical Admixtures",
     "text": "Water drives the hardening reaction; superplasticizer keeps the mix workable with less water.",
     "fields": ["water", "superplasticizer"]},
    {"number": "03", "title": "Aggregates",
     "text": "Gravel (coarse) and sand (fine) that make up most of the concrete's volume.",
     "fields": ["coarse_aggregate", "fine_aggregate"]},
    {"number": "04", "title": "Curing Age",
     "text": "Days since casting. Concrete keeps gaining strength as it cures.",
     "fields": ["age"]},
]

# Sidebar pages and their icons.
PAGES = {
    "Dashboard": ":material/space_dashboard:",
    "Strength Predictor": ":material/science:",
    "Prediction History": ":material/history:",
    "Model Performance": ":material/monitoring:",
    "About Project": ":material/info:",
}
