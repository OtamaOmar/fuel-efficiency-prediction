from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

# ── THEME COLORS ─────────────────────────────────────────────────────────────
DARK_BG   = RGBColor(0x0D, 0x1B, 0x2A)   # deep navy
ACCENT    = RGBColor(0x00, 0xC9, 0xA7)   # teal/green
ACCENT2   = RGBColor(0x4C, 0x78, 0xA8)   # steel blue
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT     = RGBColor(0xB0, 0xC4, 0xDE)   # light steel blue
GOLD      = RGBColor(0xFF, 0xD7, 0x00)

W = Inches(13.33)   # widescreen 16:9
H = Inches(7.5)

prs = Presentation()
prs.slide_width  = W
prs.slide_height = H
blank_layout = prs.slide_layouts[6]   # completely blank


def add_slide():
    return prs.slides.add_slide(blank_layout)


def bg(slide, color=DARK_BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def rect(slide, left, top, width, height, fill_color, alpha=None):
    shape = slide.shapes.add_shape(
        1, left, top, width, height)   # MSO_SHAPE_TYPE.RECTANGLE = 1
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    return shape


def textbox(slide, text, left, top, width, height,
            font_size=18, bold=False, color=WHITE,
            align=PP_ALIGN.LEFT, wrap=True):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return txBox


def bullet_box(slide, items, left, top, width, height,
               font_size=16, color=WHITE, bullet_color=None):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    first = True
    for item in items:
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        p.space_before = Pt(4)
        run = p.add_run()
        run.text = ("▸  " if not item.startswith("  ") else "     ") + item.lstrip()
        run.font.size = Pt(font_size)
        run.font.color.rgb = color if not item.startswith("  ") else LIGHT
    return txBox


def accent_bar(slide, vertical=False):
    if vertical:
        rect(slide, Inches(0), Inches(0), Inches(0.12), H, ACCENT)
    else:
        rect(slide, Inches(0), H - Inches(0.1), W, Inches(0.1), ACCENT)


def slide_number(slide, n, total):
    textbox(slide, f"{n} / {total}",
            W - Inches(1.2), H - Inches(0.45), Inches(1.1), Inches(0.35),
            font_size=11, color=LIGHT, align=PP_ALIGN.RIGHT)


TOTAL = 9

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 1 — TITLE
# ═══════════════════════════════════════════════════════════════════════════
s = add_slide(); bg(s)
rect(s, Inches(0), Inches(0), W, Inches(3.2), RGBColor(0x07, 0x11, 0x1A))
rect(s, Inches(0), Inches(3.2), W, Inches(0.08), ACCENT)

textbox(s, "🚗  FUEL EFFICIENCY PREDICTOR",
        Inches(0.7), Inches(0.7), Inches(11.5), Inches(1.5),
        font_size=40, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

textbox(s, "Machine Learning on EPA Test Car Data  ·  2021 – 2026",
        Inches(0.7), Inches(1.9), Inches(11.5), Inches(0.8),
        font_size=22, color=ACCENT, align=PP_ALIGN.CENTER)

textbox(s, "Predicting Miles Per Gallon (MPG) from vehicle specifications",
        Inches(1), Inches(3.6), Inches(11), Inches(0.7),
        font_size=18, color=LIGHT, align=PP_ALIGN.CENTER)

textbox(s, "Machine Learning Course  ·  Team Project",
        Inches(1), Inches(4.4), Inches(11), Inches(0.6),
        font_size=16, color=LIGHT, align=PP_ALIGN.CENTER)

rect(s, Inches(4.5), Inches(5.2), Inches(4.3), Inches(0.08), ACCENT2)

textbox(s, "Random Forest  ·  Decision Tree  ·  Neural Network  ·  KNN  ·  Linear Regression",
        Inches(0.5), Inches(5.5), Inches(12), Inches(0.6),
        font_size=13, color=LIGHT, align=PP_ALIGN.CENTER)

accent_bar(s)
slide_number(s, 1, TOTAL)

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 2 — PROJECT OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════
s = add_slide(); bg(s)
accent_bar(s, vertical=True)

rect(s, Inches(0.12), Inches(0.2), Inches(12.9), Inches(1.1), RGBColor(0x07, 0x11, 0x1A))
textbox(s, "PROJECT OVERVIEW", Inches(0.35), Inches(0.3), Inches(10), Inches(0.8),
        font_size=28, bold=True, color=WHITE)
rect(s, Inches(0.35), Inches(1.25), Inches(3.5), Inches(0.06), ACCENT)

items = [
    "Goal: Predict fuel efficiency (MPG) for any vehicle",
    "Data Source: U.S. EPA Official Test Car Files  (6 files, 2021 – 2026)",
    "Problem Type: Supervised Regression",
    "Input: Vehicle specs — make, horsepower, engine size, weight, gears...",
    "Output: Predicted fuel efficiency in MPG",
    "Final product: Interactive web application for live predictions",
]
bullet_box(s, items, Inches(0.5), Inches(1.5), Inches(12.5), Inches(5.5), font_size=18)

accent_bar(s)
slide_number(s, 2, TOTAL)

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 3 — DATASET
# ═══════════════════════════════════════════════════════════════════════════
s = add_slide(); bg(s)
accent_bar(s, vertical=True)

rect(s, Inches(0.12), Inches(0.2), Inches(12.9), Inches(1.1), RGBColor(0x07, 0x11, 0x1A))
textbox(s, "DATASET", Inches(0.35), Inches(0.3), Inches(10), Inches(0.8),
        font_size=28, bold=True, color=WHITE)
rect(s, Inches(0.35), Inches(1.25), Inches(2), Inches(0.06), ACCENT)

# stat cards
cards = [
    ("25,929", "Raw Rows"),
    ("20,827", "After Cleaning"),
    ("10", "Features"),
    ("57", "Car Makes"),
]
for i, (val, lbl) in enumerate(cards):
    x = Inches(0.5 + i * 3.1)
    rect(s, x, Inches(1.5), Inches(2.8), Inches(1.5), RGBColor(0x14, 0x2A, 0x40))
    textbox(s, val, x, Inches(1.6), Inches(2.8), Inches(0.8),
            font_size=30, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
    textbox(s, lbl, x, Inches(2.3), Inches(2.8), Inches(0.6),
            font_size=13, color=LIGHT, align=PP_ALIGN.CENTER)

items = [
    "6 EPA Excel files spanning model years 2021 to 2026",
    "Features: car_make, year, rated_horsepower, cylinders, gears, weight, fuel_type, engine_size, driving_cycle, fe_unit",
    "Target variable: fuel_efficiency (MPG)",
    "Wide range: economy cars to high-performance vehicles",
    "57 unique car manufacturers represented in the dataset",
]
bullet_box(s, items, Inches(0.5), Inches(3.2), Inches(12.5), Inches(4), font_size=16)

accent_bar(s)
slide_number(s, 3, TOTAL)

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 4 — DATA PREPROCESSING
# ═══════════════════════════════════════════════════════════════════════════
s = add_slide(); bg(s)
accent_bar(s, vertical=True)

rect(s, Inches(0.12), Inches(0.2), Inches(12.9), Inches(1.1), RGBColor(0x07, 0x11, 0x1A))
textbox(s, "DATA PREPROCESSING", Inches(0.35), Inches(0.3), Inches(10), Inches(0.8),
        font_size=28, bold=True, color=WHITE)
rect(s, Inches(0.35), Inches(1.25), Inches(3.8), Inches(0.06), ACCENT)

steps = [
    ("01", "Merge",    "Combined 6 xlsx files into one unified dataset  →  25,929 rows"),
    ("02", "Clean",    "Removed 3,259 rows with missing values (dropna)  →  22,670 rows"),
    ("03", "Drop",     "Dropped car_name column — high cardinality, redundant with car_make"),
    ("04", "IQR Filter", "Outlier removal on 4 features: fuel_efficiency, horsepower, engine_size, weight"),
    ("05", "Result",   "Final clean dataset: 20,827 records  (removed 1,843 outliers)"),
]
for i, (num, title, desc) in enumerate(steps):
    y = Inches(1.5 + i * 1.1)
    rect(s, Inches(0.4), y, Inches(0.55), Inches(0.75), ACCENT)
    textbox(s, num, Inches(0.4), y + Pt(4), Inches(0.55), Inches(0.6),
            font_size=13, bold=True, color=DARK_BG, align=PP_ALIGN.CENTER)
    textbox(s, title, Inches(1.1), y, Inches(2), Inches(0.4),
            font_size=14, bold=True, color=ACCENT)
    textbox(s, desc,  Inches(1.1), y + Inches(0.38), Inches(11.5), Inches(0.55),
            font_size=14, color=LIGHT)

accent_bar(s)
slide_number(s, 4, TOTAL)

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 5 — MACHINE LEARNING MODELS
# ═══════════════════════════════════════════════════════════════════════════
s = add_slide(); bg(s)
accent_bar(s, vertical=True)

rect(s, Inches(0.12), Inches(0.2), Inches(12.9), Inches(1.1), RGBColor(0x07, 0x11, 0x1A))
textbox(s, "MACHINE LEARNING MODELS", Inches(0.35), Inches(0.3), Inches(11), Inches(0.8),
        font_size=28, bold=True, color=WHITE)
rect(s, Inches(0.35), Inches(1.25), Inches(5), Inches(0.06), ACCENT)

models_info = [
    ("🌲", "Random Forest",     "100 trees  ·  LabelEncoder  ·  n_jobs=-1",          ACCENT),
    ("🌿", "Decision Tree",     "Single tree  ·  LabelEncoder  ·  random_state=42",  RGBColor(0x54, 0xA0, 0x5C)),
    ("🧠", "Neural Network",    "Dense(64)→Dense(32)→Dense(1)  ·  Keras/TF  ·  EarlyStopping(patience=10)", ACCENT2),
    ("📏", "Linear Regression", "One-hot encoding  ·  StandardScaler  ·  L2 comparison", RGBColor(0xF5, 0x85, 0x18)),
    ("🔍", "KNN",               "k=10 neighbors  ·  One-hot encoding  ·  StandardScaler", RGBColor(0xE4, 0x57, 0x56)),
]
for i, (icon, name, detail, color) in enumerate(models_info):
    y = Inches(1.5 + i * 1.08)
    rect(s, Inches(0.4), y + Inches(0.05), Inches(12.5), Inches(0.9), RGBColor(0x0A, 0x16, 0x24))
    rect(s, Inches(0.4), y + Inches(0.05), Inches(0.08), Inches(0.9), color)
    textbox(s, f"{icon}  {name}", Inches(0.65), y + Inches(0.08), Inches(4), Inches(0.5),
            font_size=16, bold=True, color=WHITE)
    textbox(s, detail, Inches(4.5), y + Inches(0.12), Inches(8.2), Inches(0.6),
            font_size=14, color=LIGHT)

textbox(s, "All models: 80% train / 20% test split  ·  random_state fixed for reproducibility",
        Inches(0.5), Inches(7.0), Inches(12), Inches(0.4),
        font_size=13, color=LIGHT, align=PP_ALIGN.CENTER)

accent_bar(s)
slide_number(s, 5, TOTAL)

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 6 — MODEL RESULTS
# ═══════════════════════════════════════════════════════════════════════════
s = add_slide(); bg(s)
accent_bar(s, vertical=True)

rect(s, Inches(0.12), Inches(0.2), Inches(12.9), Inches(1.1), RGBColor(0x07, 0x11, 0x1A))
textbox(s, "MODEL RESULTS & COMPARISON", Inches(0.35), Inches(0.3), Inches(11), Inches(0.8),
        font_size=28, bold=True, color=WHITE)
rect(s, Inches(0.35), Inches(1.25), Inches(5.2), Inches(0.06), ACCENT)

# header row
headers = ["Model", "R²", "MAE", "RMSE", "Rank"]
widths  = [Inches(4.5), Inches(1.8), Inches(1.8), Inches(1.8), Inches(1.5)]
xs = [Inches(0.4)]
for w in widths[:-1]:
    xs.append(xs[-1] + w)

rect(s, Inches(0.4), Inches(1.4), sum(widths), Inches(0.55), RGBColor(0x14, 0x2A, 0x40))
for h, x, w in zip(headers, xs, widths):
    textbox(s, h, x + Inches(0.05), Inches(1.45), w, Inches(0.45),
            font_size=14, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)

rows = [
    ("Random Forest",     "0.9693", "1.17", "1.90", "🥇 1st", ACCENT),
    ("Decision Tree",     "0.9634", "1.21", "2.08", "🥈 2nd", RGBColor(0x54, 0xA0, 0x5C)),
    ("Neural Network",    "0.9501", "1.63", "2.40", "🥉 3rd", ACCENT2),
    ("KNN",               "0.93+",  "~1.8", "~2.5", "  4th",  RGBColor(0xF5, 0x85, 0x18)),
    ("Linear Regression", "0.8209", "3.35", "4.57", "  5th",  RGBColor(0xE4, 0x57, 0x56)),
]
for j, (name, r2, mae, rmse, rank, color) in enumerate(rows):
    y = Inches(1.95 + j * 0.92)
    row_bg = RGBColor(0x0A, 0x16, 0x24) if j % 2 == 0 else RGBColor(0x0D, 0x1D, 0x30)
    rect(s, Inches(0.4), y, sum(widths), Inches(0.85), row_bg)
    rect(s, Inches(0.4), y, Inches(0.07), Inches(0.85), color)
    vals = [name, r2, mae, rmse, rank]
    for val, x, w in zip(vals, xs, widths):
        textbox(s, val, x + Inches(0.1), y + Inches(0.18), w - Inches(0.1), Inches(0.5),
                font_size=15, color=WHITE,
                align=PP_ALIGN.LEFT if val == name else PP_ALIGN.CENTER)

accent_bar(s)
slide_number(s, 6, TOTAL)

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 7 — KEY FINDINGS
# ═══════════════════════════════════════════════════════════════════════════
s = add_slide(); bg(s)
accent_bar(s, vertical=True)

rect(s, Inches(0.12), Inches(0.2), Inches(12.9), Inches(1.1), RGBColor(0x07, 0x11, 0x1A))
textbox(s, "KEY FINDINGS", Inches(0.35), Inches(0.3), Inches(10), Inches(0.8),
        font_size=28, bold=True, color=WHITE)
rect(s, Inches(0.35), Inches(1.25), Inches(2.8), Inches(0.06), ACCENT)

findings = [
    ("✅", "Best Accuracy",   "Random Forest achieved R² = 0.9693 — predicts MPG within ±1.17 MPG on average"),
    ("🔑", "Top Feature",     "driving_cycle (HWFE vs city test) is the #1 most important predictor across all models"),
    ("⚡", "Next Features",   "rated_horsepower and engine_size_l are the next strongest predictors"),
    ("📉", "Linear Limits",   "Linear Regression scored only R²=0.82 — vehicle data has non-linear relationships"),
    ("🧹", "Preprocessing",   "IQR outlier removal on 4 features significantly improved all model performance"),
    ("🧠", "NN vs RF",        "Neural Network (R²=0.95) did not beat Random Forest on this structured tabular data"),
]
for i, (icon, title, desc) in enumerate(findings):
    y = Inches(1.5 + i * 0.95)
    textbox(s, icon, Inches(0.5), y, Inches(0.5), Inches(0.7), font_size=20, align=PP_ALIGN.CENTER)
    textbox(s, title + ":", Inches(1.1), y, Inches(2.6), Inches(0.4),
            font_size=15, bold=True, color=ACCENT)
    textbox(s, desc, Inches(3.7), y, Inches(9.1), Inches(0.7),
            font_size=15, color=LIGHT)

accent_bar(s)
slide_number(s, 7, TOTAL)

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 8 — WEB APPLICATION
# ═══════════════════════════════════════════════════════════════════════════
s = add_slide(); bg(s)
accent_bar(s, vertical=True)

rect(s, Inches(0.12), Inches(0.2), Inches(12.9), Inches(1.1), RGBColor(0x07, 0x11, 0x1A))
textbox(s, "INTERACTIVE WEB APPLICATION", Inches(0.35), Inches(0.3), Inches(11), Inches(0.8),
        font_size=28, bold=True, color=WHITE)
rect(s, Inches(0.35), Inches(1.25), Inches(5.5), Inches(0.06), ACCENT)

textbox(s, "Built with Streamlit (Python)  ·  4 pages  ·  Dark sidebar navigation",
        Inches(0.5), Inches(1.4), Inches(12), Inches(0.5),
        font_size=16, color=LIGHT)

pages_info = [
    ("🏠", "Home",             "Dataset stats · MPG distribution chart · Top car makes · Model summary table"),
    ("📊", "Data Explorer",    "Filter by make / year / MPG range · Feature distributions · Correlation heatmap"),
    ("🏆", "Model Comparison", "Color-coded ranked table · 3 bar charts (R², MAE, RMSE) · Best model highlight"),
    ("🔮", "Live Prediction",  "Input any car specs → instant MPG result · Compare all models side-by-side"),
]
for i, (icon, title, desc) in enumerate(pages_info):
    x = Inches(0.4 + (i % 2) * 6.3)
    y = Inches(2.0 + (i // 2) * 2.4)
    rect(s, x, y, Inches(6.0), Inches(2.1), RGBColor(0x0A, 0x16, 0x24))
    rect(s, x, y, Inches(6.0), Inches(0.08), ACCENT if i % 2 == 0 else ACCENT2)
    textbox(s, f"{icon}  {title}", x + Inches(0.2), y + Inches(0.2), Inches(5.5), Inches(0.55),
            font_size=18, bold=True, color=WHITE)
    textbox(s, desc, x + Inches(0.2), y + Inches(0.75), Inches(5.6), Inches(1.1),
            font_size=14, color=LIGHT)

accent_bar(s)
slide_number(s, 8, TOTAL)

# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 9 — CONCLUSION
# ═══════════════════════════════════════════════════════════════════════════
s = add_slide(); bg(s)

rect(s, Inches(0), Inches(0), W, Inches(2.2), RGBColor(0x07, 0x11, 0x1A))
rect(s, Inches(0), Inches(2.2), W, Inches(0.08), ACCENT)

textbox(s, "CONCLUSION", Inches(0.5), Inches(0.4), Inches(12), Inches(1.0),
        font_size=36, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
textbox(s, "Successfully predicted vehicle fuel efficiency with Machine Learning",
        Inches(0.5), Inches(1.3), Inches(12), Inches(0.7),
        font_size=18, color=ACCENT, align=PP_ALIGN.CENTER)

results = [
    ("96.93%", "Best R² Score\n(Random Forest)"),
    ("±1.17",  "MPG Avg Error\n(MAE)"),
    ("20,827", "Clean Records\nProcessed"),
    ("5",      "ML Models\nCompared"),
]
for i, (val, lbl) in enumerate(results):
    x = Inches(0.5 + i * 3.1)
    rect(s, x, Inches(2.5), Inches(2.8), Inches(1.7), RGBColor(0x0A, 0x16, 0x24))
    rect(s, x, Inches(2.5), Inches(2.8), Inches(0.07), ACCENT)
    textbox(s, val, x, Inches(2.65), Inches(2.8), Inches(0.8),
            font_size=28, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
    textbox(s, lbl, x, Inches(3.4), Inches(2.8), Inches(0.75),
            font_size=13, color=LIGHT, align=PP_ALIGN.CENTER)

future = [
    "▸  Add Gradient Boosting / XGBoost for higher accuracy",
    "▸  Include electric vehicle data (MPGe)",
    "▸  Deploy the Streamlit app online (Streamlit Cloud)",
]
textbox(s, "Future Improvements", Inches(0.6), Inches(4.5), Inches(4), Inches(0.5),
        font_size=16, bold=True, color=ACCENT)
for i, f in enumerate(future):
    textbox(s, f, Inches(0.6), Inches(5.1 + i * 0.55), Inches(12), Inches(0.5),
            font_size=15, color=LIGHT)

accent_bar(s)
slide_number(s, 9, TOTAL)

# ── SAVE ─────────────────────────────────────────────────────────────────────
out = "../docs/FuelML_Presentation.pptx"
prs.save(out)
print(f"Saved: {out}")
