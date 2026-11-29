"""
database.py
===========
Stores every prediction in a small local SQLite database so users can review
and delete their prediction history.

Assigned To:
    Member 6: Livi-Uzodinma Ugochukwu Daniel (24/2128) — Database & Prediction History Backend Engineer
Dependencies:
    src/database_manager.py
"""

from src.database_manager import (
    DB_PATH,
    delete_all_predictions,
    delete_prediction,
    get_connection,
    get_predictions,
    get_summary,
    init_db,
    save_prediction,
)

__all__ = [
    "DB_PATH",
    "get_connection",
    "init_db",
    "save_prediction",
    "get_predictions",
    "get_summary",
    "delete_prediction",
    "delete_all_predictions",
]
