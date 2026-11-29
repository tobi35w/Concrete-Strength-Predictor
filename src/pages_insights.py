"""Prediction History, Model Performance, About Project, Setup, and Sidebar views for Concrete IQ.

Assigned To:
    Member 9: Daniel Peter (24/1345) — History, Model Performance, About Pages & App Shell Engineer
Dependencies:
    Member 1 (src/config.py), Member 6 (database.py),
    Member 7 (src/ui_components.py), Member 8 (src/pages_core.py)
"""

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import database as db
from src.config import FEATURES, FIELDS, PAGES
from src.pages_core import delete_all_records, delete_record, go_to
from src.ui_components import (
    CUBE_ICON,
    card_title,
    composition_rows,
    fmt,
    page_header,
    scroll_to_top,
    show_chart,
    stat_cards,
    style_chart,
)


def page_history():
    page_header(
        "Prediction History",
        "Saved predictions",
        "Every prediction is stored locally in a SQLite database on this computer.",
    )
    history = db.get_predictions()

    if history.empty:
        st.html(
            '<div class="empty-state wide"><div class="empty-title">No saved predictions</div>'
            '<div class="empty-text">Predictions you make will be listed here with their date, '
            "time and input values.</div></div>"
        )
        st.button("Make a prediction", type="primary", icon=":material/arrow_forward:",
                  icon_position="right", on_click=go_to, args=("Strength Predictor",))
        return

    strengths = history["predicted_strength"]
    stat_cards([
        ("Records", f"{len(history):,}", "Saved predictions"),
        ("Average", f"{strengths.mean():.1f}<small>MPa</small>", "Mean predicted strength"),
        ("Highest", f"{strengths.max():.1f}<small>MPa</small>", "Strongest predicted mix"),
        ("Lowest", f"{strengths.min():.1f}<small>MPa</small>", "Weakest predicted mix"),
    ])

    with st.container(horizontal=True, key="history_actions"):
        st.download_button("Export CSV", data=history.to_csv(index=False).encode("utf-8"),
                           file_name="concrete_iq_predictions.csv", mime="text/csv",
                           icon=":material/download:", on_click="ignore")
        with st.popover("Clear all", icon=":material/delete_sweep:"):
            count = len(history)
            st.markdown(f"This permanently deletes **{count}** saved prediction{'s' if count != 1 else ''}.")
            st.button("Yes, delete everything", type="primary", key="confirm_clear_all",
                      on_click=delete_all_records)

    for row in history.itertuples():
        with st.container(key=f"card_record_{row.id}"):
            info, value, action = st.columns([3.2, 1.4, 0.9], vertical_alignment="center")
            with info:
                st.html(
                    f'<div class="list-title">Record #{row.id}</div>'
                    f'<div class="list-sub">{pd.to_datetime(row.created_at):%A, %d %B %Y · %H:%M:%S}</div>'
                )
            with value:
                st.html(f'<div class="record-value">{row.predicted_strength:.1f}<small>MPa</small></div>')
            with action:
                st.button("Delete", key=f"delete_{row.id}", icon=":material/delete:", type="tertiary",
                          on_click=delete_record, args=(row.id,))
            with st.expander("View input values"):
                st.html(f'<div class="kv">{composition_rows(row._asdict())}</div>')


def page_performance(metrics: dict):
    test, train = metrics["test_metrics"], metrics["train_metrics"]
    cv, data = metrics["cross_validation"], metrics["dataset"]
    baseline = metrics["baseline_linear_regression"]

    page_header(
        "Model Performance",
        "How accurate is the model?",
        f"All results below were measured on the {data['test_rows']} test mixes (20% of the data) "
        "that the model never saw during training.",
    )
    stat_cards([
        ("R² score", f"{test['r2']:.3f}", f"Explains {test['r2'] * 100:.1f}% of the variation"),
        ("Mean absolute error", f"{test['mae']:.2f}<small>MPa</small>", "Average size of an error"),
        ("Root mean squared error", f"{test['rmse']:.2f}<small>MPa</small>", "Penalises large errors more"),
        (f"{cv['folds']}-fold cross-validation R²", f"{cv['r2_mean']:.3f}",
         f"± {cv['r2_std']:.3f} across folds"),
    ])

    left, right = st.columns([1.35, 1], gap="medium")
    with left:
        with st.container(key="card_scatter"):
            card_title("Actual vs predicted strength",
                       "Each dot is one test mix. Dots on the dashed line were predicted perfectly.")
            test_set = pd.DataFrame(metrics["test_set"])
            limit = math.ceil(max(test_set["actual"].max(), test_set["predicted"].max()) / 10) * 10
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=[0, limit], y=[0, limit], mode="lines", hoverinfo="skip",
                                     line=dict(color="#A3A3A3", dash="dash", width=1.5)))
            fig.add_trace(go.Scatter(
                x=test_set["actual"], y=test_set["predicted"], mode="markers",
                marker=dict(size=8, color="rgba(10,10,10,0.72)", line=dict(color="#FFFFFF", width=1)),
                customdata=test_set["age"],
                hovertemplate="Actual %{x:.1f} MPa<br>Predicted %{y:.1f} MPa<br>Age %{customdata} days<extra></extra>",
            ))
            fig.update_xaxes(title="Actual strength (MPa)", range=[0, limit])
            fig.update_yaxes(title="Predicted strength (MPa)", range=[0, limit])
            show_chart(style_chart(fig, height=420))

    with right:
        with st.container(key="card_metrics_explained"):
            card_title("What the metrics mean")
            explanations = [
                ("R² · coefficient of determination", f"{test['r2']:.3f}",
                 "How much of the variation in strength the model explains. 1.0 would be perfect; "
                 "0 means no better than always guessing the average."),
                ("MAE · mean absolute error", f"{test['mae']:.2f} MPa",
                 "On average, how far a prediction is from the real lab result. Lower is better."),
                ("RMSE · root mean squared error", f"{test['rmse']:.2f} MPa",
                 "Like MAE, but large mistakes count extra. RMSE above MAE shows a few bigger errors."),
            ]
            st.html('<div class="metric-list">' + "".join(
                f'<div class="metric-item"><div class="metric-head"><span>{name}</span><b>{value}</b></div>'
                f'<div class="metric-text">{text}</div></div>' for name, value, text in explanations
            ) + "</div>")

    left, right = st.columns([1, 1], gap="medium")
    with left:
        with st.container(key="card_importance"):
            card_title("Feature importance", "How much the forest relied on each input (sums to 100%).")
            importance = pd.Series(metrics["feature_importance"]).sort_values()
            labels = [FIELDS[key]["label"] for key in importance.index]
            fig = go.Figure(go.Bar(
                x=importance.values * 100, y=labels, orientation="h",
                marker=dict(color=["#0A0A0A" if v >= 0.1 else "#A3A3A3" for v in importance.values]),
                text=[f"{v * 100:.1f}%" for v in importance.values], textposition="outside",
                hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
            ))
            fig.update_xaxes(title="Importance (%)", range=[0, importance.max() * 100 * 1.2], showgrid=False)
            fig.update_yaxes(showgrid=False)
            show_chart(style_chart(fig, height=330))

    with right:
        with st.container(key="card_comparison"):
            card_title("Model comparison",
                       "Random Forest against a simple Linear Regression trained on the same split.")
            st.html(f"""
<table class="table">
  <thead><tr><th>Model</th><th>R²</th><th>MAE</th><th>RMSE</th></tr></thead>
  <tbody>
    <tr class="selected"><td>Random Forest <span class="tag">Selected</span></td>
        <td>{test['r2']:.3f}</td><td>{test['mae']:.2f}</td><td>{test['rmse']:.2f}</td></tr>
    <tr><td>Linear Regression</td>
        <td>{baseline['r2']:.3f}</td><td>{baseline['mae']:.2f}</td><td>{baseline['rmse']:.2f}</td></tr>
  </tbody>
</table>
<div class="card-subtitle spaced">Overfitting check (Random Forest)</div>
<table class="table">
  <thead><tr><th>Data</th><th>R²</th><th>MAE</th><th>RMSE</th></tr></thead>
  <tbody>
    <tr><td>Training set ({data['train_rows']} mixes)</td>
        <td>{train['r2']:.3f}</td><td>{train['mae']:.2f}</td><td>{train['rmse']:.2f}</td></tr>
    <tr><td>Test set ({data['test_rows']} mixes)</td>
        <td>{test['r2']:.3f}</td><td>{test['mae']:.2f}</td><td>{test['rmse']:.2f}</td></tr>
  </tbody>
</table>
<div class="card-note">MAE and RMSE are in MPa. The model scores higher on data it has already
seen, as expected; the test-set row is the honest measure of real-world accuracy.</div>""")

    st.html(
        '<div class="hero-meta dark fade-in">'
        f"<span>Algorithm: Random Forest Regressor</span>"
        f"<span>{metrics['model']['n_estimators']} trees · random_state {metrics['model']['random_state']}</span>"
        f"<span>Split: {data['train_rows']} train / {data['test_rows']} test</span>"
        f"<span>{data['duplicates_removed']} duplicate rows removed</span>"
        f"<span>Trained {metrics['trained_at']} · scikit-learn {metrics['sklearn_version']}</span></div>"
    )


def page_about(metrics: dict):
    data = metrics["dataset"]
    page_header(
        "About Project",
        "About Concrete IQ",
        "A university project that applies machine learning to a classic civil engineering problem.",
    )
    left, right = st.columns([1.3, 1], gap="medium")
    with left:
        with st.container(key="card_about"):
            card_title("The problem")
            st.html(
                '<div class="prose"><p>Compressive strength is the most important property of concrete. '
                "It is normally measured by casting test cubes or cylinders, curing them, and crushing "
                "them in a laboratory, which takes days or weeks.</p>"
                "<p>Strength depends on the ingredients and the curing age in a complex, non-linear way. "
                "Concrete IQ learns that relationship from historical laboratory results, so it can "
                "give an instant estimate for a new mix design.</p></div>"
            )
            card_title("How the system works")
            steps = [
                "train_model.py loads and cleans the UCI dataset",
                "The data is split 80% for training and 20% for testing",
                "A Random Forest Regressor learns from the training data",
                "R², MAE and RMSE are measured on the test data",
                "The model is saved with Joblib and loaded by this app",
                "Each prediction is stored in a local SQLite database",
            ]
            st.html('<ol class="pipeline">' + "".join(f"<li>{s}</li>" for s in steps) + "</ol>")

        with st.container(key="card_dataset"):
            card_title("Dataset", f"{data['source']}.")
            ranges = data["feature_ranges"]
            rows = "".join(
                f'<tr><td>{FIELDS[k]["label"]}</td><td>{FIELDS[k]["unit"]}</td>'
                f'<td>{fmt(ranges[k]["min"])} – {fmt(ranges[k]["max"])}</td><td>{fmt(ranges[k]["mean"])}</td></tr>'
                for k in FEATURES
            )
            st.html(
                '<table class="table"><thead><tr><th>Input</th><th>Unit</th><th>Range</th><th>Mean</th></tr>'
                f"</thead><tbody>{rows}</tbody></table>"
                f'<div class="card-note">{data["rows_raw"]:,} rows in the original file; '
                f'{data["duplicates_removed"]} exact duplicates removed, leaving {data["rows_used"]:,}. '
                "Target: compressive strength in MPa. Source: I-C. Yeh (1998), UCI Machine Learning "
                "Repository, licensed CC BY 4.0.</div>"
            )

    with right:
        with st.container(key="card_stack"):
            card_title("Technology")
            stack = [("Python", "Programming language"), ("Pandas & NumPy", "Data processing"),
                     ("Scikit-learn", "Machine learning"), ("Joblib", "Saving the model"),
                     ("Streamlit", "Web interface"), ("Plotly", "Interactive charts"),
                     ("SQLite", "Prediction history")]
            st.html('<div class="kv">' + "".join(
                f'<div class="kv-row"><span>{name}</span><span>{role}</span></div>' for name, role in stack
            ) + "</div>")
        with st.container(key="card_limits"):
            card_title("Limitations")
            limits = [
                "Estimates are only as good as the 1,005 mixes in the dataset.",
                "Inputs outside the training ranges give less reliable results.",
                "Does not consider cement type, aggregate shape, temperature or curing method.",
                "Not a replacement for certified laboratory testing or engineering judgement.",
            ]
            st.html('<ul class="bullets">' + "".join(f"<li>{x}</li>" for x in limits) + "</ul>")


def page_setup_required(problem: str):
    """Shown instead of the app when the model has not been trained yet."""
    page_header("Setup required", "The model is not ready yet", problem)
    with st.container(key="card_setup"):
        card_title("Train the model (takes under a minute)",
                   "Open a terminal in the project folder and run:")
        st.code("python train_model.py", language="bash")
        card_title("Then refresh this page.",
                   "The script trains the Random Forest on the UCI dataset and saves it in the model/ folder.")


def render_sidebar(metrics: dict, version_note: str = ""):
    with st.sidebar:
        st.html(
            f'<div class="brand"><div class="brand-mark">{CUBE_ICON}</div><div><div class="brand-name">CONCRETE IQ</div>'
            '<div class="brand-sub">Strength Intelligence</div></div></div>'
            '<div class="nav-label">Menu</div>'
        )
        for page, icon in PAGES.items():
            is_active = st.session_state.page == page
            st.button(page, icon=icon, key=f"nav_{page.lower().replace(' ', '_')}", width="stretch",
                      type="primary" if is_active else "tertiary", on_click=go_to, args=(page,))

        st.html(
            '<div class="model-status"><div class="status-head"><span class="status-dot"></span>'
            "Model loaded</div>"
            f"<div>Random Forest · {metrics['model']['n_estimators']} trees</div>"
            f"<div>Test R² {metrics['test_metrics']['r2']:.3f}</div>"
            f"<div>Trained {metrics['trained_at']}</div>"
            f"{f'<div class=status-warn>{version_note}</div>' if version_note else ''}</div>"
        )
        scroll_to_top()
