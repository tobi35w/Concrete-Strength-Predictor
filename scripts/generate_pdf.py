"""Generate Group 5 Work Breakdown and Dependency PDF Report.

Assigned To:
    Member 10: Obregoro Iruo-oghene (24/0144)
Outputs:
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
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from scripts.team_metadata import GROUP_MEMBERS

PROJECT_ROOT = Path(__file__).resolve().parent.parent
METRICS_PATH = PROJECT_ROOT / "outputs" / "metrics.json"
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"
OUTPUT_PDF = PROJECT_ROOT / "deliverables" / "Group5_Work_Breakdown_and_Dependencies.pdf"

NAVY = colors.HexColor("#1B2A4A")
TEAL = colors.HexColor("#0F766E")
SLATE = colors.HexColor("#334155")
LIGHT_ROW = colors.HexColor("#F1F5F9")
BORDER = colors.HexColor("#CBD5E1")
HIGHLIGHT_BG = colors.HexColor("#CCFBF1")


def _draw_header_footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    # Header bar
    canvas.setStrokeColor(TEAL)
    canvas.setLineWidth(1.2)
    canvas.line(0.6 * inch, height - 0.55 * inch, width - 0.6 * inch, height - 0.55 * inch)
    canvas.setFont("Helvetica-Bold", 8.5)
    canvas.setFillColor(NAVY)
    canvas.drawString(0.6 * inch, height - 0.48 * inch, "GROUP 5  |  CONCRETE STRENGTH PREDICTOR (PYTHON ML)")

    # Footer
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(0.6 * inch, 0.55 * inch, width - 0.6 * inch, 0.55 * inch)
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(SLATE)
    canvas.drawString(0.6 * inch, 0.38 * inch, "Work Breakdown, Completed Deliverables & Dependency Report")
    canvas.drawRightString(width - 0.6 * inch, 0.38 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf() -> Path:
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    ds = metrics["dataset"]
    best = metrics["best_model"]
    models = metrics["models"]

    OUTPUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=A4,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.72 * inch,
        bottomMargin=0.72 * inch,
        title="Group 5 Work Breakdown and Dependencies",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleCustom",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=NAVY,
        spaceAfter=6,
        alignment=0,
    )
    subtitle_style = ParagraphStyle(
        "SubtitleCustom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=11,
        leading=15,
        textColor=TEAL,
        spaceAfter=14,
    )
    h1_style = ParagraphStyle(
        "H1Custom",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=NAVY,
        spaceBefore=10,
        spaceAfter=6,
    )
    h2_style = ParagraphStyle(
        "H2Custom",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11.5,
        leading=15,
        textColor=TEAL,
        spaceBefore=8,
        spaceAfter=4,
    )
    body_style = ParagraphStyle(
        "BodyCustom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13.5,
        textColor=SLATE,
        spaceAfter=4,
    )
    cell_style = ParagraphStyle(
        "CellCustom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=11.5,
        textColor=SLATE,
    )
    cell_bold = ParagraphStyle(
        "CellBold",
        parent=cell_style,
        fontName="Helvetica-Bold",
        textColor=NAVY,
    )
    cell_header = ParagraphStyle(
        "CellHeader",
        parent=cell_style,
        fontName="Helvetica-Bold",
        textColor=colors.white,
    )

    story = []

    # 1. Cover Header & Executive Summary
    story.append(Paragraph("Concrete Strength Predictor", title_style))
    story.append(
        Paragraph(
            "Group 5 — Member Work Breakdown, Completed Outputs & Task Dependency Report",
            subtitle_style,
        )
    )
    story.append(
        Paragraph(
            f"<b>Executive Summary:</b> Group 5 designed, implemented, tested, and deployed a complete "
            f"Python Machine Learning system predicting concrete compressive strength (MPa) from 8 raw "
            f"material and curing-age inputs using the UCI Concrete Compressive Strength dataset "
            f"({ds['raw_rows']} raw rows, {ds['clean_rows']} unique rows after removing "
            f"{ds['duplicate_rows_removed']} duplicates; {ds['train_rows']} train / {ds['test_rows']} test). "
            f"After benchmarking 9 baseline, ensemble, and hyperparameter-tuned pipelines, "
            f"<b>{best['model']}</b> achieved the top performance with <b>Test R² = {best['test_r2']:.4f}</b>, "
            f"<b>Test RMSE = {best['test_rmse']:.2f} MPa</b>, <b>Test MAE = {best['test_mae']:.2f} MPa</b>, "
            f"and <b>5-Fold CV R² = {best['cv_r2_mean']:.4f}</b>.",
            body_style,
        )
    )
    story.append(Spacer(1, 8))

    # 2. Dependency Workflow Diagram & Master Dependency Matrix
    story.append(Paragraph("1. Project Dependency Workflow & Master Roster Matrix", h1_style))
    wf_img = FIGURES_DIR / "dependency_workflow.png"
    if wf_img.exists():
        story.append(Image(str(wf_img), width=6.9 * inch, height=3.05 * inch))
        story.append(Spacer(1, 8))

    matrix_data = [
        [
            Paragraph("#", cell_header),
            Paragraph("Member Name & Matric", cell_header),
            Paragraph("Assigned Role", cell_header),
            Paragraph("Depended On Before Starting", cell_header),
            Paragraph("Unblocks / Feeds Into", cell_header),
        ]
    ]
    for m in GROUP_MEMBERS:
        matrix_data.append(
            [
                Paragraph(str(m["num"]), cell_bold),
                Paragraph(f"{m['name']}<br/>({m['matric']})", cell_bold),
                Paragraph(m["role"], cell_style),
                Paragraph(m["depends_on"], cell_style),
                Paragraph(m["unblocks"], cell_style),
            ]
        )

    matrix_table = Table(
        matrix_data,
        colWidths=[0.32 * inch, 1.85 * inch, 1.55 * inch, 1.78 * inch, 1.55 * inch],
        repeatRows=1,
    )
    matrix_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_ROW]),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(matrix_table)
    story.append(PageBreak())

    # 3. Detailed Member-by-Member Breakdown
    story.append(Paragraph("2. Detailed Member-by-Member Breakdown (All 10 Members)", h1_style))
    story.append(
        Paragraph(
            "Each section below documents (1) what the member needed to do, (2) what upstream work "
            "it depended on before they could execute, and (3) what they actually built and verified.",
            body_style,
        )
    )

    for m in GROUP_MEMBERS:
        story.append(
            Paragraph(
                f"Member {m['num']}: {m['name']} ({m['matric']}) — {m['role']}",
                h2_style,
            )
        )
        detail_rows = [
            [
                Paragraph("Phase & Owned Files", cell_bold),
                Paragraph(f"{m['phase']}  |  <font name='Courier'>{m['files']}</font>", cell_style),
            ],
            [
                Paragraph("What They Needed To Do", cell_bold),
                Paragraph(m["needed_to_do"], cell_style),
            ],
            [
                Paragraph("What It Depended On", cell_bold),
                Paragraph(f"<b>Upstream Prerequisite:</b> {m['depends_on']}<br/><b>Unblocked Downstream:</b> {m['unblocks']}", cell_style),
            ],
            [
                Paragraph("What They Did (Verified)", cell_bold),
                Paragraph(m["what_they_did"], cell_style),
            ],
        ]
        t = Table(detail_rows, colWidths=[1.65 * inch, 5.4 * inch])
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), LIGHT_ROW),
                    ("BACKGROUND", (1, 0), (1, -1), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(t)
        story.append(Spacer(1, 6))

    story.append(PageBreak())

    # 4. Model Performance Summary Table & Verification Notes
    story.append(Paragraph("3. Model Benchmark Results & Verification Summary", h1_style))
    story.append(
        Paragraph(
            "All 9 regression models were evaluated using identical train/test splits (804 / 201) "
            "and 5-fold cross-validation inside leak-free scikit-learn Pipelines:",
            body_style,
        )
    )
    story.append(Spacer(1, 4))

    perf_rows = [
        [
            Paragraph("Model", cell_header),
            Paragraph("Category", cell_header),
            Paragraph("5-Fold CV R²", cell_header),
            Paragraph("CV RMSE", cell_header),
            Paragraph("Test R²", cell_header),
            Paragraph("Test RMSE (MPa)", cell_header),
            Paragraph("Test MAE (MPa)", cell_header),
        ]
    ]
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    for idx, r in enumerate(models, start=1):
        is_best = r["model"] == best["model"]
        row_bg = HIGHLIGHT_BG if is_best else (colors.white if idx % 2 == 1 else LIGHT_ROW)
        style_cmds.append(("BACKGROUND", (0, idx), (-1, idx), row_bg))
        st = cell_bold if is_best else cell_style
        perf_rows.append(
            [
                Paragraph(r["model"] + (" *" if is_best else ""), st),
                Paragraph(r["category"], st),
                Paragraph(f"{r['cv_r2_mean']:.4f}", st),
                Paragraph(f"{r['cv_rmse_mean']:.2f}", st),
                Paragraph(f"{r['test_r2']:.4f}", st),
                Paragraph(f"{r['test_rmse']:.2f}", st),
                Paragraph(f"{r['test_mae']:.2f}", st),
            ]
        )

    perf_table = Table(
        perf_rows,
        colWidths=[1.8 * inch, 0.9 * inch, 0.92 * inch, 0.85 * inch, 0.82 * inch, 0.9 * inch, 0.86 * inch],
        repeatRows=1,
    )
    perf_table.setStyle(TableStyle(style_cmds))
    story.append(perf_table)
    story.append(Spacer(1, 8))

    comp_img = FIGURES_DIR / "eval_model_comparison.png"
    if comp_img.exists():
        story.append(Image(str(comp_img), width=6.9 * inch, height=2.85 * inch))
        story.append(Spacer(1, 8))

    story.append(
        Paragraph(
            f"<b>Verification Status:</b> The full training pipeline (<font name='Courier'>run_pipeline.py</font>), "
            f"CLI predictor (<font name='Courier'>predict_cli.py</font>), interactive web app "
            f"(<font name='Courier'>app.py</font>), and automated test suite (<font name='Courier'>pytest</font>) "
            f"were executed against the persisted model (<font name='Courier'>{best['model_path']}</font>). "
            f"Selected hyperparameters: <font name='Courier'>{json.dumps(best.get('hyperparameters', {}))}</font>.",
            body_style,
        )
    )

    doc.build(story, onFirstPage=_draw_header_footer, onLaterPages=_draw_header_footer)
    return OUTPUT_PDF


if __name__ == "__main__":
    out = build_pdf()
    print(f"Generated PDF report: {out}")
