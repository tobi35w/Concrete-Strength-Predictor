"""UI design system, reusable HTML components, and Plotly chart styling for Concrete IQ.

Assigned To:
    Member 7: Dare James Daniel (24/0781) — UI Design System, Theme & Reusable Chart Components Engineer
Dependencies:
    Member 1 (src/config.py: FEATURES, FIELDS), style.css, .streamlit/config.toml
"""

import base64

import plotly.graph_objects as go
import streamlit as st

from src.config import FEATURES, FIELDS

# A small cube icon (the logo). Streamlit removes inline <svg> tags for safety,
# so the drawing is embedded as an image instead.
CUBE_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0A0A0A" '
    'stroke-width="1.7" stroke-linejoin="round"><path d="M12 2.5 3.5 7v10L12 21.5 20.5 17V7L12 2.5Z"/>'
    '<path d="M3.5 7 12 11.5 20.5 7"/><path d="M12 11.5v10"/></svg>'
)
CUBE_ICON = f'<img src="data:image/svg+xml;base64,{base64.b64encode(CUBE_SVG.encode()).decode()}" alt="">'


def input_key(feature: str) -> str:
    """Session-state key of the input box for one feature, e.g. 'input_cement'."""
    return f"input_{feature}"


def page_header(eyebrow: str, title: str, subtitle: str):
    st.html(
        f'<div class="page-header fade-in"><div class="eyebrow">{eyebrow}</div>'
        f"<h1>{title}</h1><p>{subtitle}</p></div>"
    )


def stat_cards(cards: list[tuple[str, str, str]]):
    """Draw a responsive row of statistic cards from (label, value, note) tuples."""
    items = "".join(
        f'<div class="stat-card"><div class="stat-label">{label}</div>'
        f'<div class="stat-value">{value}</div><div class="stat-note">{note}</div></div>'
        for label, value, note in cards
    )
    st.html(f'<div class="stat-grid fade-in">{items}</div>')


def card_title(title: str, subtitle: str = ""):
    sub = f'<div class="card-subtitle">{subtitle}</div>' if subtitle else ""
    st.html(f'<div class="card-title">{title}</div>{sub}')


def style_chart(fig: go.Figure, height: int = 340) -> go.Figure:
    """Apply the black-and-white look to a Plotly chart."""
    fig.update_layout(
        template="simple_white",
        height=height,
        margin=dict(l=8, r=8, t=8, b=8),
        font=dict(family="Inter, -apple-system, Helvetica, Arial, sans-serif", color="#0A0A0A", size=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(bgcolor="#0A0A0A", font_color="#FFFFFF", bordercolor="#0A0A0A"),
        showlegend=False,
    )
    axis_style = dict(showgrid=True, gridcolor="#F0F0F0", linecolor="#D4D4D4",
                      tickcolor="#D4D4D4", title_font=dict(size=12, color="#737373"))
    fig.update_xaxes(**axis_style)
    fig.update_yaxes(**axis_style)
    return fig


def show_chart(fig: go.Figure):
    st.plotly_chart(fig, theme=None, config={"displayModeBar": False})


def fmt(value: float) -> str:
    """Format a number without pointless decimals: 350.0 -> '350', 142.5 -> '142.5'."""
    return f"{value:,.2f}".rstrip("0").rstrip(".")


def composition_rows(values: dict) -> str:
    """HTML rows listing a mix's eight inputs."""
    return "".join(
        f'<div class="kv-row"><span>{FIELDS[key]["label"]}</span>'
        f'<span>{fmt(values[key])} <small>{FIELDS[key]["unit"]}</small></span></div>'
        for key in FEATURES
    )


def scroll_to_top():
    """After switching pages, jump back to the top (Streamlit keeps the old
    scroll position otherwise) and, on phones, close the sidebar menu.
    This is the only JavaScript in the app; the counter makes the snippet
    different each time so the browser runs it again."""
    if st.session_state.get("nav_count"):
        st.html(
            f"<script>/* {st.session_state.nav_count} */"
            "document.querySelector('[data-testid=\"stMain\"]')?.scrollTo({top: 0});"
            "if (window.innerWidth < 768) document.querySelector("
            "'[data-testid=\"stSidebarCollapseButton\"] button')?.click();</script>",
            unsafe_allow_javascript=True,
        )
