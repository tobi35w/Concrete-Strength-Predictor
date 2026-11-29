"""Dashboard, Strength Predictor, form callbacks, and result analytics pages for Concrete IQ.

Assigned To:
    Member 8: Ebenezer Anjolajesu Semilore (24/2370) — Dashboard & Strength Predictor Pages Engineer
Dependencies:
    Member 1 (src/config.py), Member 5 (src/predictor.py),
    Member 6 (database.py), Member 7 (src/ui_components.py, style.css)
"""

import math
import random

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import database as db
from src.config import FEATURES, FIELDS, SECTIONS
from src.predictor import (
    compute_derived_mix_metrics,
    interpret_result,
    predict_strength,
    strength_over_time,
    validate_inputs,
)
from src.ui_components import (
    CUBE_ICON,
    card_title,
    composition_rows,
    fmt,
    input_key,
    page_header,
    show_chart,
    stat_cards,
    style_chart,
)


def run_prediction(model, metrics: dict):
    """Validate the form, predict, save to history, and remember the result."""
    values = {key: st.session_state[input_key(key)] for key in FEATURES}
    errors, warnings = validate_inputs(values, metrics)

    if errors:
        st.session_state.errors = errors
        st.session_state.result = None
        st.toast(f"Please fix {len(errors)} input problem(s) before predicting.", icon=":material/error:")
        return

    prediction = predict_strength(model, values)
    record_id = db.save_prediction(values, prediction["strength"])

    # If the user loaded a sample mix and did not change it, we also know the
    # real lab-measured strength and can show how close the model was.
    sample = st.session_state.get("sample")
    is_unchanged_sample = sample is not None and all(
        math.isclose(values[key], sample[key]) for key in FEATURES
    )

    st.session_state.errors = []
    st.session_state.result = {
        **prediction,
        "inputs": values,
        "warnings": warnings,
        "record_id": record_id,
        "actual": sample["actual"] if is_unchanged_sample else None,
        "timeline": strength_over_time(model, values),
    }
    st.toast(f"Prediction saved to history (record #{record_id}).", icon=":material/check_circle:")


# --- Button callbacks ---------------------------------------------------------
# Streamlit only lets us change an input box's value BEFORE the box is drawn,
# so buttons that change inputs use callbacks (they run before the page redraws).
def go_to(page: str):
    st.session_state.page = page
    st.session_state.nav_count = st.session_state.get("nav_count", 0) + 1  # see scroll_to_top()


def clear_inputs():
    for key in FEATURES:
        st.session_state[input_key(key)] = None
    st.session_state.result = None
    st.session_state.errors = []
    st.session_state.sample = None


def load_sample_mix(test_set: list[dict]):
    """Fill the form with a real mix from the TEST set (never used in training)."""
    sample = random.choice(test_set)
    for key in FEATURES:
        st.session_state[input_key(key)] = int(sample[key]) if key == "age" else float(sample[key])
    st.session_state.sample = sample
    st.session_state.result = None
    st.session_state.errors = []


def delete_record(record_id: int):
    db.delete_prediction(record_id)
    result = st.session_state.get("result")
    if result and result["record_id"] == record_id:
        result["record_id"] = None  # the result on screen is no longer in history
    st.toast(f"Prediction #{record_id} deleted.", icon=":material/delete:")


def delete_all_records():
    db.delete_all_predictions()
    if st.session_state.get("result"):
        st.session_state.result["record_id"] = None
    st.toast("All prediction history deleted.", icon=":material/delete_sweep:")


def keep_input_values():
    """Streamlit forgets an input's value when it is not on screen (for example,
    while you look at another page). Re-saving the values keeps the form filled."""
    for key in FEATURES:
        st.session_state[input_key(key)] = st.session_state.get(input_key(key))


def page_dashboard(metrics: dict):
    summary = db.get_summary()
    test, data = metrics["test_metrics"], metrics["dataset"]

    # --- Hero section ----------------------------------------------------------
    with st.container(key="hero"):
        st.html(
            '<div class="hero-text fade-in">'
            '<div class="eyebrow">Machine learning · Concrete engineering</div>'
            "<h1>Concrete Strength<br>Intelligence</h1>"
            "<p>Estimate the compressive strength of a concrete mix from its ingredients and "
            f"curing age, using a Random Forest model trained on {data['rows_used']:,} "
            "laboratory-tested mixes.</p></div>"
        )
        st.button("Open Strength Predictor", type="primary", icon=":material/arrow_forward:",
                  icon_position="right", key="hero_cta", on_click=go_to, args=("Strength Predictor",))
        st.html(
            '<div class="hero-meta">'
            f"<span>{data['rows_used']:,} lab-tested mixes</span>"
            f"<span>{len(FEATURES)} input variables</span>"
            f"<span>{metrics['model']['n_estimators']} decision trees</span>"
            f"<span>Trained {metrics['trained_at'][:10]}</span></div>"
        )

    # --- Key numbers -----------------------------------------------------------
    average = summary["average"]
    stat_cards([
        ("Total predictions", f"{summary['count']:,}", "Saved in your local history"),
        ("Model R² score", f"{test['r2']:.3f}", f"On {data['test_rows']} unseen test mixes"),
        ("Average predicted strength",
         f"{average:.1f}<small>MPa</small>" if average is not None else "—",
         "Across all saved predictions" if average is not None else "No predictions yet"),
        ("Mean absolute error", f"{test['mae']:.2f}<small>MPa</small>", "Average error on test mixes"),
    ])

    # --- How it works + recent predictions --------------------------------------
    left, right = st.columns([1, 1], gap="medium")
    with left:
        with st.container(key="card_how"):
            card_title("How it works", "From mix design to strength estimate in four steps.")
            steps = [
                ("Enter the mix", "Quantities of the seven ingredients per m³, plus the curing age."),
                ("Validate", "Missing, negative or unrealistic values are rejected before predicting."),
                ("Predict", f"{metrics['model']['n_estimators']} decision trees each estimate the strength; the answer is their average."),
                ("Review", "Every prediction is stored in a local SQLite history you can review or delete."),
            ]
            st.html('<div class="steps">' + "".join(
                f'<div class="step"><div class="step-num">{i:02d}</div><div>'
                f'<div class="step-title">{title}</div><div class="step-text">{text}</div></div></div>'
                for i, (title, text) in enumerate(steps, start=1)
            ) + "</div>")

    with right:
        with st.container(key="card_recent"):
            card_title("Recent predictions", "The latest mixes you have analysed.")
            recent = db.get_predictions().head(5)
            if recent.empty:
                st.html('<div class="empty-mini">No predictions yet. Your first one will appear here.</div>')
            else:
                rows = "".join(
                    f'<div class="list-row"><div><div class="list-title">Record #{row.id}</div>'
                    f'<div class="list-sub">{pd.to_datetime(row.created_at):%d %b %Y · %H:%M} · '
                    f"Cement {fmt(row.cement)} · Water {fmt(row.water)} · {row.age} days</div></div>"
                    f'<div class="list-value">{row.predicted_strength:.1f}<small>MPa</small></div></div>'
                    for row in recent.itertuples()
                )
                st.html(f'<div class="list">{rows}</div>')
            st.button("View full history", type="tertiary", icon=":material/arrow_forward:",
                      icon_position="right", key="recent_cta", on_click=go_to, args=("Prediction History",))


def page_predictor(model, metrics: dict):
    page_header(
        "Strength Predictor",
        "Predict compressive strength",
        "Enter the mix design for one cubic metre of concrete and its curing age. "
        "All fields are required; enter 0 for ingredients the mix does not contain.",
    )

    left, right = st.columns([1.2, 1], gap="large")

    # --- Input form ------------------------------------------------------------
    with left:
        with st.form("prediction_form", border=False):
            for section in SECTIONS:
                with st.container(key=f"card_section_{section['number']}"):
                    st.html(
                        f'<div class="section-head"><div class="section-num">{section["number"]}</div>'
                        f'<div><div class="section-title">{section["title"]}</div>'
                        f'<div class="section-text">{section["text"]}</div></div></div>'
                    )
                    # bottom alignment keeps the boxes level when a long label wraps
                    columns = st.columns(3 if len(section["fields"]) == 3 else 2, vertical_alignment="bottom")
                    for column, key in zip(columns, section["fields"]):
                        with column:
                            field, is_age = FIELDS[key], key == "age"
                            st.number_input(
                                f"{field['label']} ({field['unit']})",
                                key=input_key(key),
                                min_value=1 if is_age else 0.0,
                                max_value=field["max"],
                                step=1 if is_age else 1.0,
                                format="%d" if is_age else "%g",
                                placeholder=field["placeholder"],
                            )
                    if section["number"] == "04":
                        with columns[1]:
                            st.html('<div class="field-hint">Standard test ages are 7, 28 and 90 days. '
                                    "The training data covers 1–365 days.</div>")

            with st.container(horizontal=True, key="form_actions"):
                predict_clicked = st.form_submit_button("Predict Strength", type="primary",
                                                        icon=":material/bolt:")
                st.form_submit_button("Clear Inputs", icon=":material/restart_alt:", on_click=clear_inputs)
                st.form_submit_button("Load sample mix", type="tertiary", icon=":material/shuffle:",
                                      on_click=load_sample_mix, args=(metrics["test_set"],),
                                      help="Fill the form with a real mix from the test set, "
                                           "so you can compare the prediction with its lab result.")

    if predict_clicked:
        run_prediction(model, metrics)

    result = st.session_state.get("result")

    # --- Result panel ----------------------------------------------------------
    with right:
        if st.session_state.get("errors"):
            items = "".join(f"<li>{e}</li>" for e in st.session_state.errors)
            st.html(f'<div class="alert fade-in"><div class="alert-title">Please check your inputs</div>'
                    f"<ul>{items}</ul></div>")
        elif result:
            render_result(result, metrics)
        else:
            st.html(
                f'<div class="empty-state"><div class="empty-icon">{CUBE_ICON}</div>'
                '<div class="empty-title">No prediction yet</div>'
                '<div class="empty-text">Fill in the mix design and press <b>Predict Strength</b>. '
                "Tip: <b>Load sample mix</b> fills the form with a real laboratory-tested mix, "
                "so you can compare the model's estimate with the measured strength.</div></div>"
            )

    # --- Analysis row (full width, only after a successful prediction) ---------
    if result and not st.session_state.get("errors"):
        render_analysis(result)


def render_result(result: dict, metrics: dict):
    strength, inputs = result["strength"], result["inputs"]

    # Strength meter: 0 MPa up to just above the strongest mix in the dataset.
    strongest = metrics["dataset"]["strength_values"][-1]
    scale_max = math.ceil(max(strongest, result["tree_high"], strength) / 10) * 10

    def position(value):  # value -> percentage along the meter
        return max(0.0, min(100.0, value / scale_max * 100))

    ticks = "".join(f"<span>{round(scale_max * i / 3)}</span>" for i in range(4))

    st.html(f"""
<div class="result-card fade-in">
  <div class="result-top">
    <div class="eyebrow">Predicted compressive strength</div>
    <div class="result-badge">{f"Record #{result['record_id']}" if result['record_id'] else "Removed from history"}</div>
  </div>
  <div class="result-value">{strength:.1f}<span>MPa</span></div>
  <div class="result-meta">Random Forest estimate at {inputs['age']} days of curing</div>
  <div class="meter">
    <div class="meter-track">
      <div class="meter-fill" style="width:{position(strength):.1f}%"></div>
      <div class="meter-marker" style="left:{position(strength):.1f}%"></div>
    </div>
    <div class="meter-band-row">
      <div class="meter-band" style="left:{position(result['tree_low']):.1f}%;
           width:{position(result['tree_high']) - position(result['tree_low']):.1f}%"></div>
    </div>
    <div class="meter-scale">{ticks}</div>
  </div>
  <div class="result-foot">
    <span class="band-key"></span>
    80% of the {result['n_trees']} trees predicted between
    <b>{result['tree_low']:.1f}</b> and <b>{result['tree_high']:.1f} MPa</b> (scale in MPa)
  </div>
</div>""")

    if result["actual"] is not None:
        difference = strength - result["actual"]
        st.html(
            '<div class="info-card fade-in"><div class="info-title">Checked against the laboratory</div>'
            f'<div class="compare"><div><span>Lab-measured</span><b>{result["actual"]:.1f} MPa</b></div>'
            f'<div><span>Predicted</span><b>{strength:.1f} MPa</b></div>'
            f'<div><span>Difference</span><b>{difference:+.1f} MPa</b></div></div>'
            '<div class="info-text">This sample comes from the test set, so the model never saw it '
            "during training.</div></div>"
        )

    if result["warnings"]:
        items = "".join(f"<li>{w}</li>" for w in result["warnings"])
        st.html(
            '<div class="alert soft fade-in"><div class="alert-title">Outside the training data</div>'
            f"<ul>{items}</ul><div class='alert-note'>The prediction was still made, but it is "
            "less reliable because the model learned from mixes inside these ranges.</div></div>"
        )

    paragraphs = "".join(f"<p>{p}</p>" for p in interpret_result(strength, inputs["age"], metrics))
    st.html(f'<div class="info-card fade-in"><div class="info-title">What this means</div>{paragraphs}</div>')

    st.html(
        '<div class="notice fade-in"><b>Disclaimer.</b> This is a machine learning estimate based on '
        "historical laboratory data. It is not a certified laboratory test and does not confirm that "
        "a mix is suitable for any structural use. Always verify strength with standard testing.</div>"
    )


def render_analysis(result: dict):
    """Mix composition and strength-over-time chart, shown under the form."""
    inputs = result["inputs"]
    derived_metrics = compute_derived_mix_metrics(inputs)

    left, right = st.columns([1, 1.2], gap="medium")
    with left:
        with st.container(key="card_composition"):
            card_title("Mix composition", "The values used for this prediction.")
            derived = (
                f'<div class="kv-row strong"><span>Total binder (cement + slag + fly ash)</span>'
                f"<span>{fmt(derived_metrics['binder'])} <small>kg/m³</small></span></div>"
                f'<div class="kv-row strong"><span>Water–cement ratio</span>'
                f'<span>{derived_metrics["water_cement_ratio"]:.2f}</span></div>'
                f'<div class="kv-row strong"><span>Water–binder ratio</span>'
                f'<span>{derived_metrics["water_binder_ratio"]:.2f}</span></div>'
                f'<div class="kv-row strong"><span>Total mass of ingredients</span>'
                f"<span>{fmt(derived_metrics['total_mass'])} <small>kg/m³</small></span></div>"
            )
            st.html(f'<div class="kv">{composition_rows(inputs)}</div><div class="kv derived">{derived}</div>')

    with right:
        with st.container(key="card_timeline"):
            card_title("Strength development",
                       "Each point is a separate model prediction for this same mix at a different age.")
            timeline = result["timeline"]
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=timeline["ages"], y=timeline["strengths"], mode="lines+markers",
                line=dict(color="#0A0A0A", width=2.5, shape="spline", smoothing=0.6),
                marker=dict(size=8, color="#FFFFFF", line=dict(color="#0A0A0A", width=2)),
                hovertemplate="%{x} days<br><b>%{y:.1f} MPa</b><extra></extra>",
            ))
            fig.add_trace(go.Scatter(
                x=[inputs["age"]], y=[result["strength"]], mode="markers",
                marker=dict(size=13, color="#0A0A0A"),
                hovertemplate="Your mix · %{x} days<br><b>%{y:.1f} MPa</b><extra></extra>",
            ))
            fig.update_xaxes(type="log", title="Curing age (days, log scale)",
                             tickvals=timeline["ages"], ticktext=[str(a) for a in timeline["ages"]])
            fig.update_yaxes(title="Predicted strength (MPa)", rangemode="tozero")
            show_chart(style_chart(fig, height=430))
