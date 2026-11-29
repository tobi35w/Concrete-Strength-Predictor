"""Generate Group 5 PDF reports for Concrete IQ.

Assigned To:
    Member 10: Obregoro Iruo-oghene (24/0144) — QA Testing, Documentation & Group Deliverables Coordinator
Outputs:
    deliverables/Group5_Work_Assignment_and_Handoff_Plan.pdf
    deliverables/Group5_Work_Breakdown_and_Dependencies.pdf
"""

from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from scripts.team_metadata import GROUP_MEMBERS
from src.config import BASE_DIR, FEATURES, METRICS_PATH

DELIVERABLES_DIR = BASE_DIR / "deliverables"
ASSIGNMENT_PDF = DELIVERABLES_DIR / "Group5_Work_Assignment_and_Handoff_Plan.pdf"
BREAKDOWN_PDF = DELIVERABLES_DIR / "Group5_Work_Breakdown_and_Dependencies.pdf"

BLACK = colors.HexColor("#0A0A0A")
CHARCOAL = colors.HexColor("#1F2937")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")
LIGHT_ROW = colors.HexColor("#F4F4F5")
SOFT_BG = colors.HexColor("#E4E4E7")
BORDER = colors.HexColor("#CBD5E1")


def _styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "TitleCustom", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=19, leading=23, textColor=BLACK, spaceAfter=4, alignment=0,
        ),
        "subtitle": ParagraphStyle(
            "SubCustom", parent=base["Normal"], fontName="Helvetica",
            fontSize=10.5, leading=14, textColor=MUTED, spaceAfter=12,
        ),
        "h1": ParagraphStyle(
            "H1Custom", parent=base["Heading1"], fontName="Helvetica-Bold",
            fontSize=13, leading=17, textColor=BLACK, spaceBefore=10, spaceAfter=5,
        ),
        "h2": ParagraphStyle(
            "H2Custom", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=10.5, leading=14, textColor=CHARCOAL, spaceBefore=7, spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "BodyCustom", parent=base["Normal"], fontName="Helvetica",
            fontSize=9.2, leading=13, textColor=SLATE, spaceAfter=5,
        ),
        "cell": ParagraphStyle(
            "CellCustom", parent=base["Normal"], fontName="Helvetica",
            fontSize=8.2, leading=11, textColor=SLATE,
        ),
        "cell_bold": ParagraphStyle(
            "CellBold", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8.2, leading=11, textColor=BLACK,
        ),
        "cell_hdr": ParagraphStyle(
            "CellHdr", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8.3, leading=11, textColor=colors.white,
        ),
    }


def _header_footer(subtitle_text: str):
    def _draw(canvas, doc):
        canvas.saveState()
        width, height = A4
        canvas.setStrokeColor(BLACK)
        canvas.setLineWidth(1.1)
        canvas.line(0.55 * inch, height - 0.52 * inch, width - 0.55 * inch, height - 0.52 * inch)
        canvas.setFont("Helvetica-Bold", 8.5)
        canvas.setFillColor(BLACK)
        canvas.drawString(0.55 * inch, height - 0.45 * inch, "GROUP 5  |  CONCRETE IQ (CONCRETE STRENGTH PREDICTOR)")

        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.6)
        canvas.line(0.55 * inch, 0.52 * inch, width - 0.55 * inch, 0.52 * inch)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(0.55 * inch, 0.36 * inch, subtitle_text)
        canvas.drawRightString(width - 0.55 * inch, 0.36 * inch, f"Page {doc.page}")
        canvas.restoreState()
    return _draw


def _table_style(highlight_row: int | None = None):
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), BLACK),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_ROW]),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]
    if highlight_row is not None:
        cmds.append(("BACKGROUND", (0, highlight_row), (-1, highlight_row), SOFT_BG))
    return TableStyle(cmds)


def build_assignment_pdf() -> Path:
    st = _styles()
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(ASSIGNMENT_PDF), pagesize=A4,
        leftMargin=0.55 * inch, rightMargin=0.55 * inch,
        topMargin=0.68 * inch, bottomMargin=0.68 * inch,
        title="Concrete IQ - Group 5 Work Assignment & Handoff Plan",
    )

    story = [
        Paragraph("Concrete IQ — Group 5 Work Assignment & Handoff Plan", st["title"]),
        Paragraph("10-Member Python & Streamlit ML Project | Modular Architecture & Dependency Chain", st["subtitle"]),
        Paragraph("1. Concrete Work Assignment (Members 1–10)", st["h1"]),
        Paragraph(
            "Every team member owns a dedicated module and deliverable inside the Concrete IQ project. "
            "All modules connect through shared constants in src/config.py and trained artifacts in model/.",
            st["body"],
        ),
    ]

    assign_rows = [[
        Paragraph("Member", st["cell_hdr"]),
        Paragraph("Name & Matric", st["cell_hdr"]),
        Paragraph("Role & Focus", st["cell_hdr"]),
        Paragraph("Concrete Tasks & Owned Files", st["cell_hdr"]),
    ]]
    for m in GROUP_MEMBERS:
        assign_rows.append([
            Paragraph(f"Member {m['num']}", st["cell_bold"]),
            Paragraph(f"{m['name']}<br/>({m['matric']})", st["cell_bold"]),
            Paragraph(m["role"], st["cell"]),
            Paragraph(f"<b>Files:</b> <font name='Courier'>{m['files']}</font><br/>{m['needed_to_do']}", st["cell"]),
        ])
    story.append(Table(assign_rows, colWidths=[0.68 * inch, 1.55 * inch, 1.65 * inch, 3.27 * inch], repeatRows=1, style=_table_style()))
    story.append(PageBreak())

    story.append(Paragraph("2. Module Handoff Files & Standardized Schema", st["h1"]))
    handoff_rows = [[
        Paragraph("Member", st["cell_hdr"]),
        Paragraph("Reads From", st["cell_hdr"]),
        Paragraph("Saves / Exports To", st["cell_hdr"]),
    ]]
    for m in GROUP_MEMBERS:
        handoff_rows.append([
            Paragraph(f"Member {m['num']}<br/>({m['name'].split()[0]})", st["cell_bold"]),
            Paragraph(m["reads_from"], st["cell"]),
            Paragraph(m["saves_to"], st["cell"]),
        ])
    story.append(Table(handoff_rows, colWidths=[1.15 * inch, 2.75 * inch, 3.25 * inch], repeatRows=1, style=_table_style()))
    story.append(Spacer(1, 8))
    story.append(
        Paragraph(
            f"<b>Exact Standardized Schema:</b> Inputs (<font name='Courier'>FEATURES</font>): "
            f"{', '.join(FEATURES)}. Target: <font name='Courier'>strength</font> (MPa).",
            st["body"],
        )
    )

    story.append(Paragraph("3. Who Waits for Whom (Dependencies & Parallel Work)", st["h1"]))
    story.append(
        Paragraph(
            "Main chain: Member 1 -> Member 2 -> Member 3 -> Member 4 -> Member 5 -> Member 8 -> Member 9 -> Member 10. "
            "Members 6 (Database) and 7 (UI Theme/Components) only depend on Member 1 and can build in parallel.",
            st["body"],
        )
    )
    wait_rows = [[
        Paragraph("Member", st["cell_hdr"]),
        Paragraph("Waits For", st["cell_hdr"]),
        Paragraph("Can Do While Waiting", st["cell_hdr"]),
    ]]
    for m in GROUP_MEMBERS:
        wait_rows.append([
            Paragraph(f"Member {m['num']}", st["cell_bold"]),
            Paragraph(m["depends_on"], st["cell"]),
            Paragraph(m["can_do_while_waiting"], st["cell"]),
        ])
    story.append(Table(wait_rows, colWidths=[0.8 * inch, 2.35 * inch, 4.0 * inch], repeatRows=1, style=_table_style()))

    doc.build(story, onFirstPage=_header_footer("Work Assignment & Handoff Plan"), onLaterPages=_header_footer("Work Assignment & Handoff Plan"))
    return ASSIGNMENT_PDF


def build_breakdown_pdf() -> Path:
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    ds = metrics["dataset"]
    test = metrics["test_metrics"]
    train = metrics["train_metrics"]
    cv = metrics["cross_validation"]
    base = metrics["baseline_linear_regression"]

    st = _styles()
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(BREAKDOWN_PDF), pagesize=A4,
        leftMargin=0.55 * inch, rightMargin=0.55 * inch,
        topMargin=0.68 * inch, bottomMargin=0.68 * inch,
        title="Concrete IQ - Group 5 Work Breakdown & Dependencies",
    )

    story = [
        Paragraph("Concrete IQ — Work Breakdown & Dependency Report", st["title"]),
        Paragraph("Group 5 — Verified Module Ownership, Dependencies & Model Performance", st["subtitle"]),
        Paragraph(
            f"<b>Executive Summary:</b> Group 5 modularized and deployed <b>Concrete IQ</b>, a Streamlit & "
            f"scikit-learn web application predicting concrete compressive strength (MPa) from 8 raw mix/age inputs "
            f"using the UCI Concrete Compressive Strength dataset ({ds['rows_raw']} raw rows, {ds['rows_used']} unique "
            f"rows after removing {ds['duplicates_removed']} exact duplicates; {ds['train_rows']} train / {ds['test_rows']} test). "
            f"The {metrics['model']['n_estimators']}-tree Random Forest Regressor achieved <b>Test R² = {test['r2']:.4f}</b>, "
            f"<b>Test MAE = {test['mae']:.2f} MPa</b>, <b>Test RMSE = {test['rmse']:.2f} MPa</b>, and "
            f"<b>5-Fold CV R² = {cv['r2_mean']:.4f} ± {cv['r2_std']:.4f}</b> (compared to Linear Regression Test R² = {base['r2']:.4f}).",
            st["body"],
        ),
        Paragraph("1. Master Roster & Dependency Matrix", st["h1"]),
    ]

    matrix_rows = [[
        Paragraph("#", st["cell_hdr"]),
        Paragraph("Member Name & Matric", st["cell_hdr"]),
        Paragraph("Assigned Role", st["cell_hdr"]),
        Paragraph("Depends On", st["cell_hdr"]),
        Paragraph("Unblocks", st["cell_hdr"]),
    ]]
    for m in GROUP_MEMBERS:
        matrix_rows.append([
            Paragraph(str(m["num"]), st["cell_bold"]),
            Paragraph(f"{m['name']}<br/>({m['matric']})", st["cell_bold"]),
            Paragraph(m["role"], st["cell"]),
            Paragraph(m["depends_on"], st["cell"]),
            Paragraph(m["unblocks"], st["cell"]),
        ])
    story.append(Table(matrix_rows, colWidths=[0.32 * inch, 1.78 * inch, 1.75 * inch, 1.65 * inch, 1.65 * inch], repeatRows=1, style=_table_style()))
    story.append(PageBreak())

    story.append(Paragraph("2. Detailed Member-by-Member Breakdown (All 10 Members)", st["h1"]))
    for m in GROUP_MEMBERS:
        story.append(Paragraph(f"Member {m['num']}: {m['name']} ({m['matric']}) — {m['role']}", st["h2"]))
        detail_rows = [
            [Paragraph("Phase & Files", st["cell_bold"]), Paragraph(f"{m['phase']} | <font name='Courier'>{m['files']}</font>", st["cell"])],
            [Paragraph("Needed To Do", st["cell_bold"]), Paragraph(m["needed_to_do"], st["cell"])],
            [Paragraph("Dependencies", st["cell_bold"]), Paragraph(f"<b>Upstream:</b> {m['depends_on']}<br/><b>Downstream:</b> {m['unblocks']}", st["cell"])],
            [Paragraph("Completed Work", st["cell_bold"]), Paragraph(m["what_they_did"], st["cell"])],
        ]
        story.append(Table(detail_rows, colWidths=[1.35 * inch, 5.8 * inch], style=TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), LIGHT_ROW),
            ("BACKGROUND", (1, 0), (1, -1), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ])))
        story.append(Spacer(1, 5))

    story.append(PageBreak())
    story.append(Paragraph("3. Model Performance & Verification Summary", st["h1"]))
    perf_rows = [
        [
            Paragraph("Model / Split", st["cell_hdr"]),
            Paragraph("R²", st["cell_hdr"]),
            Paragraph("MAE (MPa)", st["cell_hdr"]),
            Paragraph("RMSE (MPa)", st["cell_hdr"]),
            Paragraph("Notes", st["cell_hdr"]),
        ],
        [
            Paragraph("Random Forest (Test Set - Selected)", st["cell_bold"]),
            Paragraph(f"{test['r2']:.4f}", st["cell_bold"]),
            Paragraph(f"{test['mae']:.2f}", st["cell_bold"]),
            Paragraph(f"{test['rmse']:.2f}", st["cell_bold"]),
            Paragraph(f"{ds['test_rows']} unseen test mixes", st["cell"]),
        ],
        [
            Paragraph("Random Forest (Train Set)", st["cell"]),
            Paragraph(f"{train['r2']:.4f}", st["cell"]),
            Paragraph(f"{train['mae']:.2f}", st["cell"]),
            Paragraph(f"{train['rmse']:.2f}", st["cell"]),
            Paragraph(f"{ds['train_rows']} training mixes (overfitting check)", st["cell"]),
        ],
        [
            Paragraph("Random Forest (5-Fold CV)", st["cell"]),
            Paragraph(f"{cv['r2_mean']:.4f} ± {cv['r2_std']:.4f}", st["cell"]),
            Paragraph("—", st["cell"]),
            Paragraph("—", st["cell"]),
            Paragraph("5-fold cross-validation on training set", st["cell"]),
        ],
        [
            Paragraph("Linear Regression (Baseline Test)", st["cell"]),
            Paragraph(f"{base['r2']:.4f}", st["cell"]),
            Paragraph(f"{base['mae']:.2f}", st["cell"]),
            Paragraph(f"{base['rmse']:.2f}", st["cell"]),
            Paragraph("Same 804 / 201 split", st["cell"]),
        ],
    ]
    story.append(Table(perf_rows, colWidths=[2.3 * inch, 1.15 * inch, 0.9 * inch, 0.95 * inch, 1.85 * inch], repeatRows=1, style=_table_style(highlight_row=1)))
    story.append(Spacer(1, 10))
    story.append(
        Paragraph(
            f"<b>Environment:</b> Trained at {metrics['trained_at']} with scikit-learn {metrics['sklearn_version']}. "
            "Verified via <font name='Courier'>python train_model.py</font>, <font name='Courier'>pytest -v</font>, "
            "and <font name='Courier'>streamlit run app.py</font>.",
            st["body"],
        )
    )

    doc.build(story, onFirstPage=_header_footer("Work Breakdown & Dependency Report"), onLaterPages=_header_footer("Work Breakdown & Dependency Report"))
    return BREAKDOWN_PDF


def main():
    p1 = build_assignment_pdf()
    p2 = build_breakdown_pdf()
    print(f"Generated PDF: {p1}")
    print(f"Generated PDF: {p2}")


if __name__ == "__main__":
    main()
