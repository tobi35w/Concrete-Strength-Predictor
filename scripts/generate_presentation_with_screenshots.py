"""Generate the Group 5 Presentation Deck inside presentations/ using live app screenshots.

Outputs locally ONLY (for user inspection before uploading to Google Drive):
    presentations/Group5_Concrete_Strength_Predictor_Presentation.pptx
"""

from __future__ import annotations

import json
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
METRICS_PATH = PROJECT_ROOT / "outputs" / "metrics.json"
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"
PRESENTATIONS_DIR = PROJECT_ROOT / "presentations"
OUTPUT_PPTX = PRESENTATIONS_DIR / "Group5_Concrete_Strength_Predictor_Presentation.pptx"

TOTAL_SLIDES = 15

# Palette
NAVY = RGBColor(0x1B, 0x2A, 0x4A)
NAVY_DARK = RGBColor(0x11, 0x1C, 0x33)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_LIGHT = RGBColor(0xCC, 0xFB, 0xF1)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
SLATE = RGBColor(0x33, 0x41, 0x55)
DARK = RGBColor(0x0F, 0x17, 0x2A)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0x64, 0x74, 0x8B)


MEMBER_DETAILS = [
    {
        "num": 1,
        "name": "Emezue Chukwuebuka Daniel",
        "matric": "24/2672",
        "role": "Project Lead & Data Acquisition",
        "files": "src/data_loader.py, dataset/Concrete_Data.xls",
        "did": [
            "Set up the project architecture and adapted the UCI Concrete dataset (1,030 lab mixes, 9 columns).",
            "Built load_concrete_data() in src/data_loader.py to read dataset/Concrete_Data.xls directly via xlrd with CSV fallback.",
            "Enforced schema validation, standardized column names, and verified numeric data types across all 9 attributes.",
        ],
        "contribution": [
            "Kick-started Phase 1 with a single validated data source so no downstream teammate worked on mismatched columns.",
            "Directly unblocked Member 2 (Data Cleaning & Preprocessing).",
        ],
    },
    {
        "num": 2,
        "name": "Iyinbor Benjamin",
        "matric": "24/2067",
        "role": "Data Cleaning & Preprocessing Engineer",
        "files": "src/preprocessing.py",
        "did": [
            "Audited all 1,030 records, confirming zero missing values and identifying 25 exact duplicate mixtures.",
            "Removed the 25 duplicates (yielding 1,005 unique mixes) while preserving valid 180 to 365 day cured concrete records.",
            "Created reproducible 80/20 train-test splits (804 train, 201 test, random_state=42) and summary statistics.",
        ],
        "contribution": [
            "Eliminated duplicate-row data leakage between training and test sets before any modeling began.",
            "Directly unblocked Member 3 (EDA) and Member 4 (Feature Engineering).",
        ],
    },
    {
        "num": 3,
        "name": "Oarue-Itseuwa Osione Onoarue",
        "matric": "24/2160",
        "role": "EDA & Visualization Lead",
        "files": "src/eda.py, outputs/figures/eda_*.png",
        "did": [
            "Built generate_eda_plots() producing 180-DPI distributions, Pearson correlation heatmaps, and scatter plots.",
            "Quantified key drivers: cement (r = +0.49), superplasticizer (r = +0.34), age (r = +0.34), and water (r = -0.27).",
            "Identified strong right-skewness in curing age (1 to 365 days) and non-linear water-to-cement behavior.",
        ],
        "contribution": [
            "Provided the statistical evidence that guided Member 4's log-age and binder-ratio features.",
            "Supplied the EDA visuals embedded directly inside the Streamlit app's Exploratory Data Analysis tab.",
        ],
    },
    {
        "num": 4,
        "name": "Daodu Oluwaseun James",
        "matric": "24/1370",
        "role": "Feature Engineering Specialist",
        "files": "src/features.py",
        "did": [
            "Implemented ConcreteFeatureEngineer as a scikit-learn BaseEstimator and TransformerMixin.",
            "Engineered 7 civil-engineering features: total_binder, water_cement_ratio, water_binder_ratio, total_aggregate, aggregate_binder_ratio, fine_to_coarse_ratio, and log_age.",
            "Added get_feature_names_out() and zero-division guards for seamless pipeline integration.",
        ],
        "contribution": [
            "Expanded the 8 raw inputs into 15 physically meaningful features inside every model pipeline with zero leakage.",
            "Directly powered Members 5 & 6 (Modeling) and Member 9 (Live Web & CLI Predictions).",
        ],
    },
    {
        "num": 5,
        "name": "Kola-Kareem Oladipupo Tobiloba",
        "matric": "24/1133",
        "role": "Baseline Modeling Engineer",
        "files": "src/models_baseline.py",
        "did": [
            "Built leak-free scikit-learn Pipelines combining ConcreteFeatureEngineer, StandardScaler, and baseline regressors.",
            "Benchmarked Linear Regression, Ridge Regression, KNN Regressor, and SVR (RBF) using single-pass 5-fold cross-validation.",
            "Wrote the shared evaluate_model_suite() utility computing CV R2, CV RMSE, Train/Test R2, RMSE, and MAE.",
        ],
        "contribution": [
            "Established the baseline accuracy floor (0.814 to 0.891 Test R2) and unified evaluation protocol for the team.",
            "Directly unblocked Member 6 (Advanced Ensembles) and Member 7 (Hyperparameter Tuning).",
        ],
    },
    {
        "num": 6,
        "name": "Livi-Uzodinma Ugochukwu Daniel",
        "matric": "24/2128",
        "role": "Advanced & Ensemble Modeling Engineer",
        "files": "src/models_advanced.py",
        "did": [
            "Developed non-linear tree-ensemble pipelines: Random Forest, Extra Trees, Gradient Boosting, and HistGradientBoosting.",
            "Upgraded shallow 16-tree baseline settings to 150-200 estimators capable of modeling complex hydration interactions.",
            "Benchmarked all 4 ensembles on the exact same 5-fold CV and test splits, pushing Test R2 above 0.92-0.94.",
        ],
        "contribution": [
            "Cut prediction RMSE nearly in half compared to linear baselines (from 7.44 MPa down to 4.14 MPa).",
            "Identified Gradient Boosting as the top architecture for Member 7's hyperparameter search.",
        ],
    },
    {
        "num": 7,
        "name": "Dare James Daniel",
        "matric": "24/0781",
        "role": "Hyperparameter Tuning & CV Engineer",
        "files": "src/train_and_tune.py, models/best_model.joblib, outputs/metrics.json",
        "did": [
            "Implemented 5-fold RandomizedSearchCV tuning learning rate, tree count, max depth, and subsampling on Gradient Boosting.",
            "Selected the champion Tuned Gradient Boosting model (CV R2 = 0.9241, Test R2 = 0.9438, RMSE = 4.09 MPa, MAE = 2.66 MPa).",
            "Serialized models/best_model.joblib and exported complete 9-model metrics to outputs/metrics.json.",
        ],
        "contribution": [
            "Delivered the single production model artifact and JSON metrics file consumed by the evaluation and app layers.",
            "Directly unblocked Member 8 (Model Diagnostics) and Member 9 (Streamlit Web App & CLI).",
        ],
    },
    {
        "num": 8,
        "name": "Ebenezer Anjolajesu Semilore",
        "matric": "24/2370",
        "role": "Model Evaluation & Interpretability Analyst",
        "files": "src/evaluate.py, outputs/figures/eval_*.png, dependency_workflow.png",
        "did": [
            "Generated the 9-model benchmark bar chart, Predicted vs. Actual scatter plot, and Residual error diagnostics.",
            "Extracted tree feature importances verifying that curing age, log_age, and water-binder ratios lead predictions.",
            "Created the 10-member dependency_workflow.png diagram mapping all 5 project phases.",
        ],
        "contribution": [
            "Proved model reliability visually and physically, supplying all diagnostic charts shown in the Model Evaluation tab.",
            "Provided core visual evidence for Member 10's presentation deck and technical report.",
        ],
    },
    {
        "num": 9,
        "name": "Daniel Peter",
        "matric": "24/1345",
        "role": "Application & Deployment Engineer",
        "files": "app.py, predict_cli.py",
        "did": [
            "Built the interactive Streamlit web application (app.py) with mix presets (C25, C35, C55), 8 sliders, and 3 analysis tabs.",
            "Built predict_cli.py for fast terminal predictions outputting MPa, psi, w/c ratio, and structural concrete grade.",
            "Connected live user inputs directly to models/best_model.joblib for instant zero-skew inference.",
        ],
        "contribution": [
            "Turned the team's trained ML pipeline into an intuitive product usable by civil engineers and students in real time.",
            "Enabled live classroom demos and end-to-end integration testing by Member 10.",
        ],
    },
    {
        "num": 10,
        "name": "Obregoro Iruo-oghene",
        "matric": "24/0144",
        "role": "Testing, Docs & Presentation Coordinator",
        "files": "tests/test_pipeline.py, README.md, requirements.txt, deliverables/*, presentations/*",
        "did": [
            "Wrote the automated pytest suite (5 integration tests verifying data shape, deduplication, features, model sanity, and artifacts).",
            "Authored clean, standardized README.md, Concrete_Readme.txt, and requirements.txt documentation.",
            "Compiled the Group 5 PowerPoint slides, live app screenshot walkthrough, and PDF Work Breakdown & Dependency Report.",
        ],
        "contribution": [
            "Verified that all 9 upstream members' modules integrate with 5/5 passing tests and zero runtime errors.",
            "Packaged the complete codebase and presentation materials for Group 5's defense.",
        ],
    },
]


def _set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_header(slide, title: str, subtitle: str, page_num: int) -> None:
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.13)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.22), Inches(12.2), Inches(0.46))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Calibri"
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = NAVY

    sb = slide.shapes.add_textbox(Inches(0.55), Inches(0.72), Inches(12.2), Inches(0.30))
    stf = sb.text_frame
    stf.word_wrap = True
    stf.margin_left = stf.margin_top = stf.margin_right = stf.margin_bottom = 0
    sp = stf.paragraphs[0]
    sp.text = subtitle
    sp.font.name = "Calibri"
    sp.font.size = Pt(12.5)
    sp.font.color.rgb = MUTED

    div = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.10), Inches(12.233), Inches(0.02)
    )
    div.fill.solid()
    div.fill.fore_color.rgb = BORDER
    div.line.fill.background()

    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(9.5), Inches(0.28))
    fp = ft.text_frame.paragraphs[0]
    fp.text = "Group 5  |  Concrete Strength Predictor (Python Machine Learning)"
    fp.font.name = "Calibri"
    fp.font.size = Pt(10)
    fp.font.color.rgb = MUTED

    pg = slide.shapes.add_textbox(Inches(11.4), Inches(7.08), Inches(1.38), Inches(0.28))
    pp = pg.text_frame.paragraphs[0]
    pp.alignment = PP_ALIGN.RIGHT
    pp.text = f"{page_num} / {TOTAL_SLIDES}"
    pp.font.name = "Calibri"
    pp.font.size = Pt(10)
    pp.font.bold = True
    pp.font.color.rgb = MUTED


def _add_info_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    heading: str,
    bullets: list[str],
    accent: RGBColor = NAVY,
    font_size: float = 12.0,
) -> None:
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = BORDER
    card.line.width = Pt(1.2)

    strip = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(0.08),
    )
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(
        Inches(left + 0.20),
        Inches(top + 0.18),
        Inches(width - 0.40),
        Inches(height - 0.30),
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    hp = tf.paragraphs[0]
    hp.text = heading
    hp.font.name = "Calibri"
    hp.font.size = Pt(15)
    hp.font.bold = True
    hp.font.color.rgb = accent
    hp.space_after = Pt(8)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.name = "Calibri"
        p.font.size = Pt(font_size)
        p.font.color.rgb = SLATE
        p.space_after = Pt(6)


def _add_screenshot_slide(
    prs: Presentation,
    page_num: int,
    title: str,
    subtitle: str,
    img_path: Path,
    card_title: str,
    bullets: list[str],
    contrib_banner: str,
) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide, LIGHT_BG)
    _add_header(slide, title, subtitle, page_num)

    # Screenshot frame (1440x900 = 1.60 aspect ratio -> 7.60 x 4.75 in)
    frame = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.55),
        Inches(1.26),
        Inches(7.72),
        Inches(4.87),
    )
    frame.fill.solid()
    frame.fill.fore_color.rgb = DARK
    frame.line.color.rgb = NAVY
    frame.line.width = Pt(1.5)

    slide.shapes.add_picture(
        str(img_path),
        Inches(0.61),
        Inches(1.32),
        width=Inches(7.60),
        height=Inches(4.75),
    )

    _add_info_card(
        slide,
        left=8.45,
        top=1.26,
        width=4.33,
        height=4.87,
        heading=card_title,
        bullets=bullets,
        accent=TEAL,
        font_size=11.8,
    )

    banner = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.55),
        Inches(6.28),
        Inches(12.233),
        Inches(0.58),
    )
    banner.fill.solid()
    banner.fill.fore_color.rgb = RGBColor(0xE2, 0xE8, 0xF0)
    banner.line.color.rgb = BORDER
    banner.line.width = Pt(1.0)
    btf = banner.text_frame
    btf.word_wrap = True
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.text = f"Team Contribution Link:  {contrib_banner}"
    bp.font.name = "Calibri"
    bp.font.size = Pt(11.5)
    bp.font.bold = True
    bp.font.color.rgb = NAVY


def _add_member_pair_slide(
    prs: Presentation,
    page_num: int,
    phase_title: str,
    subtitle: str,
    m_left: dict,
    m_right: dict,
) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide, LIGHT_BG)
    _add_header(slide, phase_title, subtitle, page_num)

    for idx, (m, left_x) in enumerate([(m_left, 0.55), (m_right, 6.83)]):
        accent = NAVY if idx == 0 else TEAL
        card = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(left_x),
            Inches(1.28),
            Inches(5.95),
            Inches(5.56),
        )
        card.fill.solid()
        card.fill.fore_color.rgb = WHITE
        card.line.color.rgb = BORDER
        card.line.width = Pt(1.2)

        hdr = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(left_x),
            Inches(1.28),
            Inches(5.95),
            Inches(0.76),
        )
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = accent
        hdr.line.fill.background()

        htf = hdr.text_frame
        htf.word_wrap = True
        htf.margin_left = Inches(0.18)
        htf.margin_top = Inches(0.10)
        hp = htf.paragraphs[0]
        hp.text = f"Member {m['num']}: {m['name']}  ({m['matric']})"
        hp.font.name = "Calibri"
        hp.font.size = Pt(14.5)
        hp.font.bold = True
        hp.font.color.rgb = WHITE

        rp = htf.add_paragraph()
        rp.text = m["role"]
        rp.font.name = "Calibri"
        rp.font.size = Pt(11.5)
        rp.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

        body = slide.shapes.add_textbox(
            Inches(left_x + 0.20),
            Inches(2.14),
            Inches(5.55),
            Inches(4.56),
        )
        btf = body.text_frame
        btf.word_wrap = True
        btf.margin_left = btf.margin_right = btf.margin_top = btf.margin_bottom = 0

        fp = btf.paragraphs[0]
        fp.text = f"Owned Deliverables: {m['files']}"
        fp.font.name = "Calibri"
        fp.font.size = Pt(11)
        fp.font.bold = True
        fp.font.color.rgb = BLUE
        fp.space_after = Pt(8)

        s1 = btf.add_paragraph()
        s1.text = "What They Did:"
        s1.font.name = "Calibri"
        s1.font.size = Pt(12.5)
        s1.font.bold = True
        s1.font.color.rgb = NAVY
        s1.space_after = Pt(4)

        for item in m["did"]:
            p = btf.add_paragraph()
            p.text = f"•  {item}"
            p.font.name = "Calibri"
            p.font.size = Pt(11.2)
            p.font.color.rgb = SLATE
            p.space_after = Pt(4)

        s2 = btf.add_paragraph()
        s2.text = "How It Contributed to Building the Project:"
        s2.font.name = "Calibri"
        s2.font.size = Pt(12.5)
        s2.font.bold = True
        s2.font.color.rgb = TEAL
        s2.space_before = Pt(6)
        s2.space_after = Pt(4)

        for item in m["contribution"]:
            p = btf.add_paragraph()
            p.text = f"→  {item}"
            p.font.name = "Calibri"
            p.font.size = Pt(11.2)
            p.font.color.rgb = DARK
            p.space_after = Pt(4)


def _style_cell(
    cell,
    text: str,
    size: float = 10.5,
    bold: bool = False,
    color: RGBColor = DARK,
    bg: RGBColor | None = None,
) -> None:
    if bg is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf = cell.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.07)
    tf.margin_right = Inches(0.07)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = "Calibri"
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color


def build_deck() -> Path:
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    ds = metrics["dataset"]
    best = metrics["best_model"]

    shots = {
        "s1": PRESENTATIONS_DIR / "01_live_predictor_overview.png",
        "s2": PRESENTATIONS_DIR / "02_high_strength_c55_preset.png",
        "s3": PRESENTATIONS_DIR / "03_eda_correlations_view.png",
        "s4": PRESENTATIONS_DIR / "04_model_benchmark_comparison.png",
        "s5": PRESENTATIONS_DIR / "05_predicted_vs_actual_diagnostics.png",
        "wf": FIGURES_DIR / "dependency_workflow.png",
    }
    for key, p in shots.items():
        if not p.exists():
            raise FileNotFoundError(f"Required image missing ({key}): {p}")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # ------------------------------------------------------------------
    # SLIDE 1: Title Slide
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s1, NAVY)

    strip = s1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.30), Inches(7.5)
    )
    strip.fill.solid()
    strip.fill.fore_color.rgb = TEAL
    strip.line.fill.background()

    badge = s1.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(1.15), Inches(4.9), Inches(0.46)
    )
    badge.fill.solid()
    badge.fill.fore_color.rgb = TEAL
    badge.line.fill.background()
    bp = badge.text_frame.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    bp.text = "GROUP 5  •  PYTHON MACHINE LEARNING PROJECT"
    bp.font.name = "Calibri"
    bp.font.size = Pt(12.5)
    bp.font.bold = True
    bp.font.color.rgb = WHITE

    tb = s1.shapes.add_textbox(Inches(0.95), Inches(1.90), Inches(11.4), Inches(1.5))
    ttf = tb.text_frame
    ttf.word_wrap = True
    tp = ttf.paragraphs[0]
    tp.text = "Concrete Strength Predictor"
    tp.font.name = "Calibri"
    tp.font.size = Pt(48)
    tp.font.bold = True
    tp.font.color.rgb = WHITE

    sub = s1.shapes.add_textbox(Inches(0.95), Inches(3.20), Inches(11.2), Inches(1.1))
    stf = sub.text_frame
    stf.word_wrap = True
    sp = stf.paragraphs[0]
    sp.text = (
        "Project Explanation, Live Application Screenshot Walkthrough, and "
        "Complete Breakdown of How All 10 Group 5 Members Built the System Together"
    )
    sp.font.name = "Calibri"
    sp.font.size = Pt(18)
    sp.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    kpi = s1.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(4.85), Inches(11.4), Inches(1.55)
    )
    kpi.fill.solid()
    kpi.fill.fore_color.rgb = NAVY_DARK
    kpi.line.color.rgb = TEAL
    kpi.line.width = Pt(1.5)
    ktf = kpi.text_frame
    ktf.word_wrap = True
    ktf.margin_top = Inches(0.22)
    kp1 = ktf.paragraphs[0]
    kp1.alignment = PP_ALIGN.CENTER
    kp1.text = (
        f"Champion Model: {best['model']}   |   Test R² = {best['test_r2']:.4f}   |   "
        f"Test RMSE = {best['test_rmse']:.2f} MPa   |   Test MAE = {best['test_mae']:.2f} MPa"
    )
    kp1.font.name = "Calibri"
    kp1.font.size = Pt(16)
    kp1.font.bold = True
    kp1.font.color.rgb = WHITE

    kp2 = ktf.add_paragraph()
    kp2.alignment = PP_ALIGN.CENTER
    kp2.space_before = Pt(8)
    kp2.text = "Dataset: 1,030 UCI Lab Concrete Mixes (1,005 Unique)  •  15 Engineered & Raw Features  •  10 Group Members"
    kp2.font.name = "Calibri"
    kp2.font.size = Pt(13)
    kp2.font.color.rgb = TEAL_LIGHT

    # ------------------------------------------------------------------
    # SLIDE 2: What the Project Does
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s2, LIGHT_BG)
    _add_header(
        s2,
        "What the Concrete Strength Predictor Does",
        "Solving slow, destructive concrete testing with instant machine learning predictions",
        2,
    )
    _add_info_card(
        s2,
        0.55,
        1.32,
        3.90,
        5.50,
        "1. The Real-World Problem",
        [
            "Concrete strength determines whether buildings and bridges stand safely.",
            "Physical lab cylinder crushing requires waiting up to 28 days of curing.",
            "On-site mixing errors (excess water or low binder) cause costly re-pours or structural failure.",
            "Relationship between 8 mix components and strength is highly non-linear.",
        ],
        accent=NAVY,
    )
    _add_info_card(
        s2,
        4.71,
        1.32,
        3.90,
        5.50,
        "2. What Our Application Does",
        [
            "Accepts 8 mix inputs: Cement, Slag, Fly Ash, Water, Superplasticizer, Coarse & Fine Aggregate (kg/m³), and Age (days).",
            "Instantly predicts compressive strength in both MPa and psi.",
            "Computes Water/Cement (w/c) and Water/Binder (w/b) ratios automatically.",
            "Classifies mixes into engineering grades (Non-Structural, C20-C35, High C40-C50, Ultra-High >=55 MPa).",
        ],
        accent=TEAL,
    )
    _add_info_card(
        s2,
        8.88,
        1.32,
        3.90,
        5.50,
        "3. How the ML Pipeline Works",
        [
            f"Cleans {ds['raw_rows']} UCI lab mixes -> {ds['clean_rows']} unique mixes ({ds['duplicate_rows_removed']} duplicates removed).",
            "Engineers 7 civil-engineering ratios inside a leak-free scikit-learn Pipeline.",
            "Benchmarks 9 baseline & ensemble regressors with 5-fold cross-validation.",
            "Deploys Tuned Gradient Boosting (0.9438 Test R²) via Streamlit UI & CLI.",
        ],
        accent=BLUE,
    )

    # ------------------------------------------------------------------
    # SLIDES 3-7: Project Walkthrough Using All 5 App Screenshots
    # ------------------------------------------------------------------
    _add_screenshot_slide(
        prs,
        page_num=3,
        title="App Walkthrough (1/5): Live Strength Predictor Interface",
        subtitle="Real-time compressive strength prediction, civil ratios, and structural grade classification",
        img_path=shots["s1"],
        card_title="Live Predictor Features",
        bullets=[
            "Left sidebar gives interactive sliders for all 8 concrete mix ingredients & curing age.",
            "Displays predicted strength in MPa (40.78 MPa) and psi (5,914 psi) side by side.",
            "Automatically calculates Water/Cement (0.500) and Water/Binder (0.437) ratios.",
            "Assigns structural grade: High-Strength Structural Concrete (C40-C50) + mix summary table.",
        ],
        contrib_banner="UI built by Member 9 (Daniel Peter), powered by Member 4's feature transformer & Member 7's saved model.",
    )

    _add_screenshot_slide(
        prs,
        page_num=4,
        title="App Walkthrough (2/5): Mix Design Presets in Action",
        subtitle="Testing High-Strength C55 concrete before pouring a single batch in the lab",
        img_path=shots["s2"],
        card_title="Instant Mix Optimization",
        bullets=[
            "Built-in presets let engineers switch between Standard C25, Structural C35, and High-Strength C55.",
            "Selecting High-Strength C55 raises cement (460 kg/m³) & slag (110 kg/m³) and lowers water (155 kg/m³).",
            "Water/Cement ratio drops to 0.337 and Water/Binder drops to 0.272.",
            "Predicted strength jumps to 65.80 MPa (9,544 psi) -> Ultra-High-Strength Concrete (>= 55 MPa).",
        ],
        contrib_banner="Validates Abram's water-cement law engineered in src/features.py (Member 4) & tested in pytest (Member 10).",
    )

    _add_screenshot_slide(
        prs,
        page_num=5,
        title="App Walkthrough (3/5): Exploratory Data Analysis Tab",
        subtitle="Embedded statistical correlation analysis guiding feature engineering decisions",
        img_path=shots["s3"],
        card_title="EDA Insights in the Dashboard",
        bullets=[
            "Dedicated Exploratory Data Analysis tab lets users inspect dataset patterns directly inside the app.",
            "Pearson heatmap shows Cement (+0.49), Superplasticizer (+0.34), and Age (+0.34) drive strength upward.",
            "Water (-0.27) lowers strength, while Superplasticizer strongly reduces water demand (-0.65).",
            "Motivated total_binder, water_cement_ratio, water_binder_ratio, and log_age features.",
        ],
        contrib_banner="Cleaned data from Member 2 (Iyinbor Benjamin) -> Visualized by Member 3 (Oarue-Itseuwa Osione Onoarue).",
    )

    _add_screenshot_slide(
        prs,
        page_num=6,
        title="App Walkthrough (4/5): 9-Model Benchmark Comparison",
        subtitle="Transparent side-by-side comparison across linear, kernel, bagging, and boosting models",
        img_path=shots["s4"],
        card_title="Why Ensembles Outperformed",
        bullets=[
            "Model Evaluation tab displays the full 9-model metrics table and dual Test R² / RMSE bar chart.",
            "Linear & Ridge (~0.815 R², 7.4 MPa RMSE) and KNN (0.847 R²) underfit non-linear curing behavior.",
            "Random Forest (0.920 R²), Extra Trees (0.927 R²), and HistGradientBoosting (0.936 R²) excel.",
            "Tuned Gradient Boosting achieves the top Test R² (0.9438) and lowest RMSE (4.09 MPa).",
        ],
        contrib_banner="Baselines by Member 5 (Kola-Kareem O. Tobiloba) -> Ensembles by Member 6 (Livi-Uzodinma U. Daniel) -> Tuned by Member 7 (Dare J. Daniel).",
    )

    _add_screenshot_slide(
        prs,
        page_num=7,
        title="App Walkthrough (5/5): Model Accuracy & Diagnostics",
        subtitle="Verifying generalization on unseen concrete mixtures across 2 MPa to 82 MPa",
        img_path=shots["s5"],
        card_title="Diagnostic Verification",
        bullets=[
            "Predicted vs. Actual scatter plot shows 201 unseen test mixes hugging the ideal y = x line.",
            "Close alignment between 5-Fold CV R² (0.9241) and Test R² (0.9438) rules out overfitting.",
            "Mean Absolute Error (MAE) of just 2.66 MPa provides laboratory-grade estimation accuracy.",
            "Paired with residual error distributions and feature importance rankings below on the same tab.",
        ],
        contrib_banner="Diagnostics authored by Member 8 (Ebenezer Anjolajesu Semilore) & regression-tested by Member 10 (Obregoro Iruo-oghene).",
    )

    # ------------------------------------------------------------------
    # SLIDE 8: How All 10 Members Connected Together (Workflow Diagram)
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s8, LIGHT_BG)
    _add_header(
        s8,
        "How All 10 Members Built the Project Together",
        "Five-stage dependency workflow where every member's deliverable unblocked the next phase",
        8,
    )
    s8.shapes.add_picture(
        str(shots["wf"]),
        Inches(0.58),
        Inches(1.30),
        width=Inches(12.17),
    )

    # ------------------------------------------------------------------
    # SLIDES 9-13: Detailed Member Contributions (2 Members Per Slide)
    # ------------------------------------------------------------------
    pair_specs = [
        (
            9,
            "Team Contributions — Phase 1: Data Foundation (Members 1 & 2)",
            "Acquiring, validating, deduplicating, and splitting the 1,030-sample UCI Concrete dataset",
            0,
            1,
        ),
        (
            10,
            "Team Contributions — Phase 2: EDA & Feature Engineering (Members 3 & 4)",
            "Uncovering physical correlations and encoding civil-engineering domain ratios",
            2,
            3,
        ),
        (
            11,
            "Team Contributions — Phase 3: Baseline & Ensemble Modeling (Members 5 & 6)",
            "Benchmarking linear/kernel baselines against non-linear bagging and boosting ensembles",
            4,
            5,
        ),
        (
            12,
            "Team Contributions — Phase 4 & 5A: Tuning & Evaluation (Members 7 & 8)",
            "Optimizing the champion Gradient Boosting pipeline and auditing generalization",
            6,
            7,
        ),
        (
            13,
            "Team Contributions — Phase 5B: App Deployment & QA (Members 9 & 10)",
            "Shipping the interactive Streamlit web app, CLI predictor, automated tests, and documentation",
            8,
            9,
        ),
    ]
    for pg, p_title, p_sub, i_left, i_right in pair_specs:
        _add_member_pair_slide(
            prs, pg, p_title, p_sub, MEMBER_DETAILS[i_left], MEMBER_DETAILS[i_right]
        )

    # ------------------------------------------------------------------
    # SLIDE 14: Complete 10-Member Summary Matrix
    # ------------------------------------------------------------------
    s14 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s14, LIGHT_BG)
    _add_header(
        s14,
        "Group 5 Complete Roster & Contribution Summary",
        "Single-glance accountability matrix across all 10 Group 5 members",
        14,
    )
    t_shape = s14.shapes.add_table(
        11, 5, Inches(0.55), Inches(1.28), Inches(12.233), Inches(5.55)
    )
    tbl = t_shape.table
    col_w = [Inches(0.48), Inches(2.65), Inches(1.05), Inches(3.15), Inches(4.903)]
    for idx, w in enumerate(col_w):
        tbl.columns[idx].width = w

    headers = ["#", "Member Name", "Matric No.", "Role", "Primary Deliverable & Contribution"]
    for c_idx, h in enumerate(headers):
        _style_cell(tbl.cell(0, c_idx), h, size=11, bold=True, color=WHITE, bg=NAVY)

    short_contribs = [
        "Loaded & validated 1,030-row Concrete_Data.xls (src/data_loader.py)",
        "Removed 25 duplicates -> 1,005 rows & 80/20 split (src/preprocessing.py)",
        "Generated 3 high-DPI EDA distribution, heatmap & scatter plots (src/eda.py)",
        "Built ConcreteFeatureEngineer adding 7 civil ratios -> 15 features (src/features.py)",
        "Benchmarked Linear, Ridge, KNN & SVR pipelines with 5-fold CV (src/models_baseline.py)",
        "Built Random Forest, Extra Trees, GB & HistGB ensembles (src/models_advanced.py)",
        "Tuned champion GB model (0.9438 R²) & saved best_model.joblib (src/train_and_tune.py)",
        "Created model comparison, residual, importance & workflow plots (src/evaluate.py)",
        "Built Streamlit web app (app.py) & CLI predictor with grade labels (predict_cli.py)",
        "Wrote 5 pytest tests, clean READMEs, PDF report & presentation slides",
    ]
    for r_idx, m in enumerate(MEMBER_DETAILS, start=1):
        bg = WHITE if r_idx % 2 == 1 else ROW_ALT
        _style_cell(tbl.cell(r_idx, 0), str(m["num"]), size=10.5, bold=True, color=TEAL, bg=bg)
        _style_cell(tbl.cell(r_idx, 1), m["name"], size=10.5, bold=True, color=DARK, bg=bg)
        _style_cell(tbl.cell(r_idx, 2), m["matric"], size=10.5, color=SLATE, bg=bg)
        _style_cell(tbl.cell(r_idx, 3), m["role"], size=10.5, color=NAVY, bg=bg)
        _style_cell(tbl.cell(r_idx, 4), short_contribs[r_idx - 1], size=10.2, color=SLATE, bg=bg)

    # ------------------------------------------------------------------
    # SLIDE 15: Conclusion & Takeaways
    # ------------------------------------------------------------------
    s15 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(s15, LIGHT_BG)
    _add_header(
        s15,
        "Conclusion & Key Takeaways",
        "End-to-end engineering collaboration delivering accurate, instant concrete strength predictions",
        15,
    )
    _add_info_card(
        s15,
        0.55,
        1.35,
        5.95,
        4.35,
        "Technical Achievements",
        [
            f"Achieved Test R² = {best['test_r2']:.4f}, RMSE = {best['test_rmse']:.2f} MPa, and MAE = {best['test_mae']:.2f} MPa with Tuned Gradient Boosting.",
            "Eliminated data leakage via deduplication and unified scikit-learn Pipelines.",
            "Domain ratios (w/c, w/b, total_binder, log_age) grounded ML predictions in civil-engineering physics.",
            "5/5 automated pytest checks verify data, features, saved model sanity, and deliverables.",
        ],
        accent=NAVY,
    )
    _add_info_card(
        s15,
        6.83,
        1.35,
        5.95,
        4.35,
        "Teamwork & Practical Impact",
        [
            "All 10 Group 5 members owned clear, modular Python files connected in a 5-phase pipeline.",
            "Interactive Streamlit app and CLI let engineers test C25, C35, C55, or custom mixes in milliseconds.",
            "Reduces trial-batch cement waste and supports safer structural mix decisions.",
            "Ready for live classroom demonstration and Q&A.",
        ],
        accent=TEAL,
    )

    closing = s15.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(5.92), Inches(12.233), Inches(0.92)
    )
    closing.fill.solid()
    closing.fill.fore_color.rgb = NAVY
    closing.line.fill.background()
    ctf = closing.text_frame
    ctf.vertical_anchor = MSO_ANCHOR.MIDDLE
    cp = ctf.paragraphs[0]
    cp.alignment = PP_ALIGN.CENTER
    cp.text = "Thank You!  •  Group 5 — Concrete Strength Predictor  •  Questions & Live Demo"
    cp.font.name = "Calibri"
    cp.font.size = Pt(18)
    cp.font.bold = True
    cp.font.color.rgb = WHITE

    PRESENTATIONS_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(OUTPUT_PPTX)
    return OUTPUT_PPTX


if __name__ == "__main__":
    out = build_deck()
    print(f"Saved local presentation deck: {out}")
