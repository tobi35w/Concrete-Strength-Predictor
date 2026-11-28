"""Generate Group 5 Concrete Strength Predictor PowerPoint presentation.

Assigned To:
    Member 10: Obregoro Iruo-oghene (24/0144)
Outputs:
    deliverables/Group5_Concrete_Strength_Predictor.pptx (12 widescreen slides)
"""

from __future__ import annotations

import json
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from scripts.team_metadata import GROUP_MEMBERS

PROJECT_ROOT = Path(__file__).resolve().parent.parent
METRICS_PATH = PROJECT_ROOT / "outputs" / "metrics.json"
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"
OUTPUT_PPTX = PROJECT_ROOT / "deliverables" / "Group5_Concrete_Strength_Predictor.pptx"

NAVY = RGBColor(0x1B, 0x2A, 0x4A)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
SLATE = RGBColor(0x33, 0x41, 0x55)
DARK = RGBColor(0x0F, 0x17, 0x2A)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
CARD_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0x64, 0x74, 0x8B)
ACCENT_BLUE = RGBColor(0x1D, 0x4E, 0xD8)


def _set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_header(slide, title: str, subtitle: str, page_num: int) -> None:
    # Top accent bar
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.14)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.28), Inches(11.4), Inches(0.55))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Calibri"
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = NAVY

    sub_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.82), Inches(11.8), Inches(0.35))
    stf = sub_box.text_frame
    stf.word_wrap = True
    sp = stf.paragraphs[0]
    sp.text = subtitle
    sp.font.name = "Calibri"
    sp.font.size = Pt(13)
    sp.font.color.rgb = MUTED

    # Divider line
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.22), Inches(12.133), Inches(0.02)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = CARD_BORDER
    line.line.fill.background()

    # Footer
    footer = slide.shapes.add_textbox(Inches(0.6), Inches(7.08), Inches(10.0), Inches(0.3))
    fp = footer.text_frame.paragraphs[0]
    fp.text = "Group 5 | Concrete Strength Predictor (Python ML)"
    fp.font.name = "Calibri"
    fp.font.size = Pt(10)
    fp.font.color.rgb = MUTED

    pg = slide.shapes.add_textbox(Inches(11.5), Inches(7.08), Inches(1.2), Inches(0.3))
    pp = pg.text_frame.paragraphs[0]
    pp.alignment = PP_ALIGN.RIGHT
    pp.text = f"{page_num} / 12"
    pp.font.name = "Calibri"
    pp.font.size = Pt(10)
    pp.font.color.rgb = MUTED


def _add_card(slide, left, top, width, height, title: str, bullets: list[str], accent: RGBColor = NAVY):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = CARD_BORDER
    card.line.width = Pt(1.2)

    tb = slide.shapes.add_textbox(
        Inches(left + 0.2), Inches(top + 0.14), Inches(width - 0.4), Inches(height - 0.28)
    )
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = "Calibri"
    p0.font.size = Pt(15)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = Pt(6)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"• {b}"
        p.font.name = "Calibri"
        p.font.size = Pt(12)
        p.font.color.rgb = SLATE
        p.space_after = Pt(4)


def _style_table_cell(cell, text: str, font_size: int = 11, bold: bool = False, color: RGBColor = DARK, bg: RGBColor | None = None):
    if bg is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
    tf = cell.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.05)
    tf.margin_bottom = Inches(0.05)
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = "Calibri"
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color


def _add_member_table_slide(prs, members_slice: list[dict], slide_title: str, sub: str, page_num: int):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(slide, LIGHT_BG)
    _add_header(slide, slide_title, sub, page_num)

    rows = len(members_slice) + 1
    table_shape = slide.shapes.add_table(
        rows, 5, Inches(0.5), Inches(1.42), Inches(12.333), Inches(5.35)
    )
    table = table_shape.table
    widths = [Inches(0.55), Inches(2.6), Inches(1.15), Inches(3.85), Inches(4.183)]
    for i, w in enumerate(widths):
        table.columns[i].width = w

    headers = ["#", "Member Name", "Matric No.", "Assigned Role & Deliverables", "Depends On"]
    for c_idx, h in enumerate(headers):
        _style_table_cell(table.cell(0, c_idx), h, font_size=12, bold=True, color=WHITE, bg=NAVY)

    for r_idx, m in enumerate(members_slice, start=1):
        row_bg = WHITE if r_idx % 2 == 1 else RGBColor(0xF1, 0xF5, 0xF9)
        _style_table_cell(table.cell(r_idx, 0), str(m["num"]), font_size=12, bold=True, color=TEAL, bg=row_bg)
        _style_table_cell(table.cell(r_idx, 1), m["name"], font_size=12, bold=True, color=DARK, bg=row_bg)
        _style_table_cell(table.cell(r_idx, 2), m["matric"], font_size=12, color=SLATE, bg=row_bg)
        _style_table_cell(
            table.cell(r_idx, 3),
            f"{m['role']}\n[{m['files']}]",
            font_size=11.5,
            color=SLATE,
            bg=row_bg,
        )
        _style_table_cell(table.cell(r_idx, 4), m["depends_on"], font_size=11.5, color=SLATE, bg=row_bg)


def build_presentation() -> Path:
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    ds = metrics["dataset"]
    best = metrics["best_model"]
    models = metrics["models"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # SLIDE 1: Title Slide
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(s1, NAVY)

    accent_strip = s1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.32), Inches(7.5)
    )
    accent_strip.fill.solid()
    accent_strip.fill.fore_color.rgb = TEAL
    accent_strip.line.fill.background()

    badge = s1.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(1.35), Inches(4.4), Inches(0.48)
    )
    badge.fill.solid()
    badge.fill.fore_color.rgb = TEAL
    badge.line.fill.background()
    bp = badge.text_frame.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    bp.text = "GROUP 5  •  MACHINE LEARNING PROJECT"
    bp.font.name = "Calibri"
    bp.font.size = Pt(13)
    bp.font.bold = True
    bp.font.color.rgb = WHITE

    tbox = s1.shapes.add_textbox(Inches(1.0), Inches(2.15), Inches(11.3), Inches(1.6))
    ttf = tbox.text_frame
    ttf.word_wrap = True
    tp = ttf.paragraphs[0]
    tp.text = "Concrete Strength\nPredictor"
    tp.font.name = "Calibri"
    tp.font.size = Pt(46)
    tp.font.bold = True
    tp.font.color.rgb = WHITE

    sub = s1.shapes.add_textbox(Inches(1.0), Inches(4.05), Inches(10.8), Inches(0.9))
    stf = sub.text_frame
    stf.word_wrap = True
    sp = stf.paragraphs[0]
    sp.text = (
        "End-to-End Python Machine Learning Pipeline (Upgraded from AxelSeanCP Base), "
        "9-Model Benchmark, and Interactive Streamlit/CLI Deployment"
    )
    sp.font.name = "Calibri"
    sp.font.size = Pt(17)
    sp.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    kpi_box = s1.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(5.35), Inches(11.3), Inches(1.25)
    )
    kpi_box.fill.solid()
    kpi_box.fill.fore_color.rgb = RGBColor(0x24, 0x37, 0x5E)
    kpi_box.line.color.rgb = TEAL
    kpi_box.line.width = Pt(1.5)
    ktf = kpi_box.text_frame
    ktf.word_wrap = True
    kp = ktf.paragraphs[0]
    kp.alignment = PP_ALIGN.CENTER
    kp.text = (
        f"Best Model: {best['model']}   |   Test R²: {best['test_r2']:.4f}   |   "
        f"Test RMSE: {best['test_rmse']:.2f} MPa   |   Team: 10 Group 5 Members"
    )
    kp.font.name = "Calibri"
    kp.font.size = Pt(16)
    kp.font.bold = True
    kp.font.color.rgb = WHITE

    # SLIDE 2: Problem Statement & Dataset Overview
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(s2, LIGHT_BG)
    _add_header(
        s2,
        "Problem Statement & UCI Dataset Overview",
        "Predicting concrete compressive strength (MPa) from mix ingredients and curing age",
        2,
    )
    _add_card(
        s2,
        0.6,
        1.45,
        5.9,
        2.6,
        "Why Predict Concrete Strength with ML?",
        [
            "Traditional 28-day cylinder compression lab tests are slow and destructive.",
            "Concrete strength follows highly non-linear chemical hydration dynamics.",
            "ML enables instant mix optimization before pouring, reducing cement waste and cost.",
        ],
        accent=NAVY,
    )
    _add_card(
        s2,
        0.6,
        4.25,
        5.9,
        2.55,
        "UCI Concrete Dataset Profile",
        [
            f"Raw Samples: {ds['raw_rows']} rows x 9 numeric columns (0 missing values).",
            f"Cleaned Unique Samples: {ds['clean_rows']} rows ({ds['duplicate_rows_removed']} exact duplicates removed).",
            f"Reproducible Split: {ds['train_rows']} Train (80%) / {ds['test_rows']} Test (20%).",
            "Target: Compressive Strength in MPa (range ~2.33 to 82.60 MPa).",
        ],
        accent=TEAL,
    )
    _add_card(
        s2,
        6.8,
        1.45,
        5.9,
        5.35,
        "8 Raw Input Variables (kg/m³ & Days)",
        [
            "Cement (kg/m³): Primary hydraulic binder driving early & ultimate strength.",
            "Blast Furnace Slag (kg/m³): Supplementary cementitious material.",
            "Fly Ash (kg/m³): Pozzolanic industrial by-product improving durability.",
            "Water (kg/m³): Essential for hydration; excess water increases porosity.",
            "Superplasticizer (kg/m³): Chemical admixture lowering water demand.",
            "Coarse Aggregate (kg/m³): Crushed stone/gravel structural skeleton.",
            "Fine Aggregate (kg/m³): Sand filling voids between coarse aggregates.",
            "Age (days): Curing duration (1 to 365 days) controlling hydration progress.",
        ],
        accent=ACCENT_BLUE,
    )

    # SLIDE 3: Group 5 Members 1-5
    _add_member_table_slide(
        prs,
        GROUP_MEMBERS[:5],
        "Group 5 Members & Assigned Tasks (Members 1–5)",
        "Data Acquisition, Cleaning, Exploratory Analysis, Feature Engineering & Baseline Modeling",
        3,
    )

    # SLIDE 4: Group 5 Members 6-10
    _add_member_table_slide(
        prs,
        GROUP_MEMBERS[5:],
        "Group 5 Members & Assigned Tasks (Members 6–10)",
        "Advanced Ensembles, Tuning, Evaluation, App/CLI Deployment & Project Coordination",
        4,
    )

    # SLIDE 5: Dependency Workflow Diagram
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(s5, LIGHT_BG)
    _add_header(
        s5,
        "Project Workflow & Member Dependency Map",
        "Five-phase dependency chain ensuring each deliverable feeds cleanly into the next",
        5,
    )
    s5.shapes.add_picture(
        str(FIGURES_DIR / "dependency_workflow.png"),
        Inches(0.55),
        Inches(1.42),
        width=Inches(12.23),
    )

    # SLIDE 6: Data Cleaning & EDA
    s6 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(s6, LIGHT_BG)
    _add_header(
        s6,
        "Data Cleaning & Exploratory Data Analysis",
        "Led by Iyinbor Benjamin (24/2067) & Oarue-Itseuwa Osione Onoarue (24/2160)",
        6,
    )
    s6.shapes.add_picture(
        str(FIGURES_DIR / "eda_correlation.png"),
        Inches(0.6),
        Inches(1.42),
        height=Inches(5.35),
    )
    _add_card(
        s6,
        6.9,
        1.45,
        5.8,
        5.32,
        "Key EDA & Cleaning Findings",
        [
            f"Removed {ds['duplicate_rows_removed']} duplicate rows to prevent train/test data leakage.",
            "Cement (r ≈ +0.49), Superplasticizer (r ≈ +0.37), and Age (r ≈ +0.33) correlate positively with strength.",
            "Water correlates negatively with strength (r ≈ -0.29), confirming Abram's water-cement law.",
            "Curing Age is strongly right-skewed (1–365 days), motivating log(1 + age) transformation.",
            "Non-linear saturation curves justify tree-based ensembles over pure linear regression.",
        ],
        accent=TEAL,
    )

    # SLIDE 7: Feature Engineering
    s7 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(s7, LIGHT_BG)
    _add_header(
        s7,
        "Civil-Engineering Feature Engineering",
        "Led by Daodu Oluwaseun James (24/1370) — src/features.py (ConcreteFeatureEngineer)",
        7,
    )
    _add_card(
        s7,
        0.6,
        1.45,
        7.5,
        5.35,
        "7 Domain Features Added Inside Leak-Free Pipeline (8 -> 15 Features)",
        [
            "total_binder = cement + slag + ash (total cementitious paste).",
            "water_cement_ratio = water / cement (Abram's classical strength predictor).",
            "water_binder_ratio = water / total_binder (effective w/b across pozzolans).",
            "total_aggregate = coarseagg + fineagg (granular skeleton volume).",
            "aggregate_binder_ratio = total_aggregate / total_binder (paste-to-aggregate balance).",
            "fine_to_coarse_ratio = fineagg / coarseagg (workability & packing density).",
            "log_age = log(1 + age) (linearizes rapid early hydration vs. late curing).",
        ],
        accent=NAVY,
    )
    _add_card(
        s7,
        8.35,
        1.45,
        4.38,
        5.35,
        "Engineering Safeguards",
        [
            "Implemented as a scikit-learn BaseEstimator & TransformerMixin.",
            "Zero data leakage: embedded directly inside every Pipeline before scaling/fitting.",
            "Epsilon guard (+1e-5) prevents division-by-zero on zero-slag/zero-ash mixes.",
            "Exposes get_feature_names_out() for transparent feature importance.",
        ],
        accent=TEAL,
    )

    # SLIDE 8: Model Benchmarking & Comparison
    s8 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(s8, LIGHT_BG)
    _add_header(
        s8,
        "Model Benchmarking & Comparison",
        "Led by Kola-Kareem O. Tobiloba (24/1133), Livi-Uzodinma U. Daniel (24/2128) & Dare J. Daniel (24/0781)",
        8,
    )
    s8.shapes.add_picture(
        str(FIGURES_DIR / "eval_model_comparison.png"),
        Inches(0.55),
        Inches(1.42),
        width=Inches(7.35),
    )

    top_models = models[:6]
    t_shape = s8.shapes.add_table(
        len(top_models) + 1, 4, Inches(8.05), Inches(1.45), Inches(4.75), Inches(4.0)
    )
    tbl = t_shape.table
    for i, w in enumerate([Inches(1.95), Inches(0.9), Inches(0.95), Inches(0.95)]):
        tbl.columns[i].width = w
    for c_i, h in enumerate(["Top Models", "CV R²", "Test R²", "RMSE"]):
        _style_table_cell(tbl.cell(0, c_i), h, font_size=11.5, bold=True, color=WHITE, bg=NAVY)
    for r_i, m in enumerate(top_models, start=1):
        bg = RGBColor(0xCC, 0xFB, 0xF1) if m["model"] == best["model"] else WHITE
        _style_table_cell(tbl.cell(r_i, 0), m["model"], font_size=11, bold=(m["model"] == best["model"]), bg=bg)
        _style_table_cell(tbl.cell(r_i, 1), f"{m['cv_r2_mean']:.4f}", font_size=11, bg=bg)
        _style_table_cell(tbl.cell(r_i, 2), f"{m['test_r2']:.4f}", font_size=11, bold=True, bg=bg)
        _style_table_cell(tbl.cell(r_i, 3), f"{m['test_rmse']:.2f}", font_size=11, bg=bg)

    _add_card(
        s8,
        8.05,
        5.55,
        4.75,
        1.3,
        "Benchmark Takeaway",
        [
            f"Tree ensembles outperform linear/KNN/SVR baselines by a wide margin.",
            f"Best: {best['model']} ({best['test_r2']:.4f} Test R²).",
        ],
        accent=TEAL,
    )

    # SLIDE 9: Best Model Diagnostics
    s9 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(s9, LIGHT_BG)
    _add_header(
        s9,
        f"Best Model Performance & Diagnostics ({best['model']})",
        "Led by Ebenezer Anjolajesu Semilore (24/2370) — Predicted vs. Actual & Residual Analysis",
        9,
    )
    s9.shapes.add_picture(
        str(FIGURES_DIR / "eval_predicted_vs_actual.png"),
        Inches(0.55),
        Inches(1.48),
        width=Inches(5.65),
    )
    s9.shapes.add_picture(
        str(FIGURES_DIR / "eval_residuals.png"),
        Inches(6.35),
        Inches(1.62),
        width=Inches(6.45),
    )
    note = s9.shapes.add_textbox(Inches(0.6), Inches(6.48), Inches(12.1), Inches(0.45))
    np_p = note.text_frame.paragraphs[0]
    np_p.text = (
        f"5-Fold CV R² = {best['cv_r2_mean']:.4f} ± {best['cv_r2_std']:.4f}   |   "
        f"Test R² = {best['test_r2']:.4f}   |   Test RMSE = {best['test_rmse']:.2f} MPa   |   "
        f"Test MAE = {best['test_mae']:.2f} MPa (residuals centered symmetrically around 0)"
    )
    np_p.font.name = "Calibri"
    np_p.font.size = Pt(12.5)
    np_p.font.bold = True
    np_p.font.color.rgb = NAVY

    # SLIDE 10: Feature Importance
    s10 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(s10, LIGHT_BG)
    _add_header(
        s10,
        "Feature Importance & Key Strength Drivers",
        "Physical validation of engineered civil ratios vs. raw mix ingredients",
        10,
    )
    s10.shapes.add_picture(
        str(FIGURES_DIR / "eval_feature_importance.png"),
        Inches(0.55),
        Inches(1.45),
        width=Inches(7.35),
    )
    _add_card(
        s10,
        8.1,
        1.45,
        4.65,
        5.32,
        "Engineering Interpretation",
        [
            "Curing age / log_age and water-binder ratios dominate strength predictions.",
            "Confirms civil engineering theory (Abram's Law & hydration kinetics).",
            "Engineered ratios (water_binder_ratio, water_cement_ratio, total_binder) rank among top predictors.",
            "Cement and superplasticizer remain key direct material levers for high-strength concrete.",
        ],
        accent=TEAL,
    )

    # SLIDE 11: Deployment (Web App & CLI)
    s11 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(s11, LIGHT_BG)
    _add_header(
        s11,
        "Deployment: Interactive Web App & CLI Predictor",
        "Led by Daniel Peter (24/1345) — app.py & predict_cli.py",
        11,
    )
    _add_card(
        s11,
        0.6,
        1.5,
        5.9,
        5.25,
        "Interactive Web Application (app.py)",
        [
            "Real-time controls for all 8 concrete mix ingredients & curing age.",
            "Quick mix presets: Standard C25, Structural C35, and High-Strength C55.",
            "Displays predicted compressive strength in MPa and psi simultaneously.",
            "Classifies concrete grade (Non-Structural, Normal C20–C35, High C40–C50, Ultra-High >=55).",
            "Interactive tabs showcasing Group 5 EDA & Model Evaluation visualizations.",
        ],
        accent=NAVY,
    )
    _add_card(
        s11,
        6.8,
        1.5,
        5.9,
        5.25,
        "Command-Line Predictor (predict_cli.py)",
        [
            "Lightweight argparse CLI for batch/terminal predictions using models/best_model.joblib.",
            "Example: python predict_cli.py --cement 350 --slag 50 --ash 0 --water 175 --superplastic 5 --coarseagg 1000 --fineagg 800 --age 28",
            "Computes water-to-cement (w/c) ratio automatically alongside MPa/psi.",
            "Shared predict_strength() function imported directly by automated pytest tests.",
        ],
        accent=TEAL,
    )

    # SLIDE 12: Summary & Deliverables
    s12 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(s12, LIGHT_BG)
    _add_header(
        s12,
        "Summary of Deliverables & Conclusion",
        "Led by Obregoro Iruo-oghene (24/0144) — Verified, Reproducible Group 5 ML System",
        12,
    )
    _add_card(
        s12,
        0.6,
        1.5,
        5.9,
        5.25,
        "Completed Project Artifacts",
        [
            "8 modular Python source files in src/ mapped 1-to-1 to team roles.",
            "Serialized production pipeline: models/best_model.joblib.",
            "8 high-DPI EDA, benchmark, diagnostic, and workflow figures in outputs/figures/.",
            "Interactive Web App (app.py) + CLI Predictor (predict_cli.py).",
            "Automated pytest suite (tests/test_pipeline.py), PPTX deck, and PDF Dependency Report.",
        ],
        accent=NAVY,
    )
    _add_card(
        s12,
        6.8,
        1.5,
        5.9,
        5.25,
        "Key Results & Conclusion",
        [
            f"Best Model: {best['model']} achieving Test R² = {best['test_r2']:.4f} and MAE = {best['test_mae']:.2f} MPa.",
            "All 10 Group 5 members delivered distinct, verifiable modules following strict dependencies.",
            "Domain-informed features (w/c, w/b, log_age) boosted accuracy and physical interpretability.",
            "Ready for classroom demonstration, live mix testing, and further lab dataset expansion.",
        ],
        accent=TEAL,
    )

    OUTPUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUTPUT_PPTX)
    return OUTPUT_PPTX


if __name__ == "__main__":
    out = build_presentation()
    print(f"Generated PowerPoint presentation: {out}")
