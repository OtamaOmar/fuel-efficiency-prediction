"""
Generates FuelML_Report.pdf — a professional project report.
Run: python make_report.py
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether,
)
from reportlab.platypus.flowables import HRFlowable
from reportlab.lib.colors import HexColor

# ── Palette ───────────────────────────────────────────────────────────────────
NAVY    = HexColor("#0D1B2A")
TEAL    = HexColor("#00C9A7")
LIGHT   = HexColor("#F0F4F8")
WHITE   = colors.white
GRAY    = HexColor("#6B7280")
RED     = HexColor("#E45756")
GREEN   = HexColor("#11998e")
BLUE    = HexColor("#4C78A8")
ORANGE  = HexColor("#F58518")

W, H = A4

# ── Styles ────────────────────────────────────────────────────────────────────
styles = getSampleStyleSheet()

def S(name, **kw):
    base = styles["Normal"] if name not in styles.byName else styles[name]
    return ParagraphStyle(name + "_custom", parent=base, **kw)

title_style   = S("h1", fontSize=28, textColor=WHITE,   alignment=TA_CENTER, spaceAfter=6,  fontName="Helvetica-Bold")
sub_style     = S("h2", fontSize=13, textColor=TEAL,    alignment=TA_CENTER, spaceAfter=4,  fontName="Helvetica")
h1_style      = S("H1", fontSize=18, textColor=NAVY,    spaceAfter=8,  spaceBefore=16, fontName="Helvetica-Bold")
h2_style      = S("H2", fontSize=13, textColor=NAVY,    spaceAfter=6,  spaceBefore=10, fontName="Helvetica-Bold")
h3_style      = S("H3", fontSize=11, textColor=TEAL,    spaceAfter=4,  spaceBefore=6,  fontName="Helvetica-Bold")
body_style    = S("Body", fontSize=10, textColor=HexColor("#1F2937"), leading=16, spaceAfter=6, alignment=TA_JUSTIFY)
bullet_style  = S("Bullet", fontSize=10, textColor=HexColor("#1F2937"), leading=15, leftIndent=16, spaceAfter=3)
caption_style = S("Caption", fontSize=9, textColor=GRAY, alignment=TA_CENTER, spaceAfter=4, fontName="Helvetica-Oblique")
metric_style  = S("Metric", fontSize=11, textColor=NAVY, fontName="Helvetica-Bold", alignment=TA_CENTER)

def bullet(text, level=0):
    indent = 16 + level * 16
    return Paragraph(f"• &nbsp; {text}", ParagraphStyle(
        "b", parent=body_style, leftIndent=indent, spaceAfter=3))

def hr(): return HRFlowable(width="100%", thickness=1, color=TEAL, spaceAfter=8, spaceBefore=4)

def section_header(text):
    return [Spacer(1, 0.1*cm), Paragraph(text, h1_style), hr()]

def subsection(text):
    return Paragraph(text, h2_style)

def metric_table(rows, col_widths=None):
    """rows = list of lists of strings"""
    if col_widths is None:
        col_widths = [W / len(rows[0]) - 1*cm] * len(rows[0])
    t = Table(rows, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, 0),  NAVY),
        ("TEXTCOLOR",   (0, 0), (-1, 0),  WHITE),
        ("FONTNAME",    (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, 0),  10),
        ("ALIGN",       (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT, WHITE]),
        ("FONTSIZE",    (0, 1), (-1, -1), 9),
        ("GRID",        (0, 0), (-1, -1), 0.4, HexColor("#CBD5E1")),
        ("TOPPADDING",  (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING",(0,0), (-1,-1),  6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


# ── Cover page builder ────────────────────────────────────────────────────────
def cover_page():
    cover_bg = Table(
        [[Paragraph("", ParagraphStyle("x"))]],
        colWidths=[W - 4*cm], rowHeights=[H - 4*cm]
    )
    cover_bg.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("ROUNDEDCORNERS", [8]),
    ]))

    elems = [
        Spacer(1, 2.5*cm),
        Paragraph("Vehicle Fuel Efficiency", title_style),
        Paragraph("Machine Learning Project Report", sub_style),
        Spacer(1, 0.5*cm),
        HRFlowable(width="60%", thickness=2, color=TEAL, hAlign="CENTER"),
        Spacer(1, 1.2*cm),
        Paragraph(
            "An end-to-end regression study on EPA test-car data (2021–2026)<br/>"
            "comparing five supervised learning algorithms to predict vehicle MPG.",
            ParagraphStyle("cov_body", parent=body_style, alignment=TA_CENTER,
                           fontSize=11, textColor=HexColor("#374151")),
        ),
        Spacer(1, 2*cm),
    ]

    # stat box row
    stats = [
        ["20,827", "Records", TEAL],
        ["5",      "ML Models", BLUE],
        ["0.9693", "Best R²", GREEN],
        ["10",     "Features", ORANGE],
    ]
    cells = []
    for val, lbl, col in stats:
        cell_tbl = Table(
            [[Paragraph(val, ParagraphStyle("sv", fontSize=22, fontName="Helvetica-Bold",
                                            textColor=col, alignment=TA_CENTER))],
             [Paragraph(lbl, ParagraphStyle("sl", fontSize=9, textColor=GRAY,
                                            alignment=TA_CENTER))]],
            colWidths=[3.5*cm],
        )
        cell_tbl.setStyle(TableStyle([
            ("BOX", (0,0),(-1,-1), 1, HexColor("#E2E8F0")),
            ("TOPPADDING",(0,0),(-1,-1),8),
            ("BOTTOMPADDING",(0,0),(-1,-1),8),
        ]))
        cells.append(cell_tbl)

    row_tbl = Table([cells], colWidths=[3.8*cm]*4)
    row_tbl.setStyle(TableStyle([("ALIGN",(0,0),(-1,-1),"CENTER")]))
    elems.append(row_tbl)

    elems += [
        Spacer(1, 2.5*cm),
        Paragraph("Dataset: EPA Test Car Files  ·  Models: RF, DT, NN, LR, KNN",
                  caption_style),
        Spacer(1, 0.3*cm),
        Paragraph("Prepared with Python · scikit-learn · TensorFlow · Streamlit",
                  caption_style),
        PageBreak(),
    ]
    return elems


# ── Table of Contents ─────────────────────────────────────────────────────────
def toc():
    entries = [
        ("1", "Project Overview",          "3"),
        ("2", "Dataset",                   "3"),
        ("3", "Data Preprocessing",        "4"),
        ("4", "Feature Engineering",       "5"),
        ("5", "Machine Learning Models",   "5"),
        ("  5.1", "Random Forest",         "6"),
        ("  5.2", "Decision Tree",         "7"),
        ("  5.3", "Neural Network",        "8"),
        ("  5.4", "Linear Regression",     "9"),
        ("  5.5", "K-Nearest Neighbors",   "10"),
        ("6", "Model Comparison & Ranking","11"),
        ("7", "Web Application",           "12"),
        ("8", "Conclusion",                "12"),
    ]
    rows = [["Section", "Title", "Page"]]
    for num, title, page in entries:
        rows.append([num, title, page])

    col_w = [1.5*cm, 12*cm, 1.5*cm]
    t = Table(rows, colWidths=col_w)
    t.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0), NAVY),
        ("TEXTCOLOR",   (0,0), (-1,0), WHITE),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 9),
        ("ROWBACKGROUNDS", (0,1),(-1,-1), [LIGHT, WHITE]),
        ("GRID",        (0,0),(-1,-1), 0.3, HexColor("#CBD5E1")),
        ("ALIGN",       (2,0),(-1,-1), "CENTER"),
        ("TOPPADDING",  (0,0),(-1,-1), 5),
        ("BOTTOMPADDING",(0,0),(-1,-1),5),
        ("LEFTPADDING", (0,0),(-1,-1), 8),
    ]))
    return [
        *section_header("Table of Contents"),
        t,
        PageBreak(),
    ]


# ── Section builders ──────────────────────────────────────────────────────────
def sec_overview():
    return [
        *section_header("1.  Project Overview"),
        Paragraph(
            "This project builds a regression system to predict the fuel efficiency (MPG) "
            "of vehicles tested by the US Environmental Protection Agency (EPA) between "
            "2021 and 2026. The dataset contains real-world laboratory test measurements "
            "covering hundreds of car makes, engine configurations, and driving cycles.",
            body_style),
        Paragraph(
            "Five supervised machine learning algorithms were implemented and compared: "
            "Random Forest, Decision Tree, Neural Network, Linear Regression, and "
            "K-Nearest Neighbors. The goal was to identify which algorithm best captures "
            "the non-linear relationships in vehicle specifications and produces the most "
            "accurate MPG predictions.",
            body_style),
        bullet("Target variable: <b>fuel_efficiency</b> (MPG — continuous numeric value)"),
        bullet("Task type: <b>Regression</b> (not classification — the output is a number, not a label)"),
        bullet("Evaluation metrics: R² (explained variance), MAE (mean absolute error), RMSE (root mean squared error)"),
        Spacer(1, 0.3*cm),
    ]


def sec_dataset():
    return [
        *section_header("2.  Dataset"),
        subsection("Source Files"),
        Paragraph(
            "Six EPA Excel files were merged, each covering a different model-year range:",
            body_style),
        metric_table(
            [["File", "Year Range"],
             ["20tstcar-2021-03-02.xlsx",   "MY 2020"],
             ["22-testcar-2023-06-13.xlsx", "MY 2022"],
             ["23-testcar-2024-05-17.xlsx", "MY 2023"],
             ["24-testcar-2025-05.xlsx",    "MY 2024"],
             ["25-testcar-2026-01-21.xlsx", "MY 2025"],
             ["26-testcar-2026-01-21.xlsx", "MY 2026"]],
            col_widths=[10*cm, 5*cm],
        ),
        Spacer(1, 0.4*cm),
        subsection("Raw Statistics"),
        metric_table(
            [["Metric", "Value"],
             ["Total rows after merge",        "25,929"],
             ["Rows removed (nulls)",          "3,259"],
             ["Rows removed (IQR outliers)",   "1,843"],
             ["Final rows for modelling",      "20,827"],
             ["Number of input features",      "10"],
             ["Categorical features",          "4  (car_make, fuel_type, driving_cycle, fe_unit)"],
             ["Numeric features",              "6  (year, hp, cylinders, gears, weight, engine_size)"]],
            col_widths=[9*cm, 6*cm],
        ),
        Spacer(1, 0.3*cm),
    ]


def sec_preprocessing():
    return [
        *section_header("3.  Data Preprocessing"),
        subsection("Step 1 — Column Selection & Renaming"),
        Paragraph(
            "Only 12 relevant columns were extracted from each file and renamed to "
            "clean snake_case names (e.g. 'Represented Test Veh Make' → car_make). "
            "The raw model column was combined with make into a car_name string for "
            "display purposes only, then dropped before modelling.",
            body_style),

        subsection("Step 2 — Null Removal"),
        Paragraph(
            "3,259 rows (12.6%) contained at least one null value — primarily in "
            "<b>cylinders_rotors</b> (2,680 nulls) and <b>fuel_efficiency</b> (874 nulls). "
            "These rows were dropped entirely since imputing safety-critical test measurements "
            "would introduce bias.",
            body_style),

        subsection("Step 3 — IQR Outlier Removal"),
        Paragraph(
            "Four continuous features with extreme outliers were filtered using the "
            "Interquartile Range (IQR) method (lower = Q1 − 1.5×IQR, upper = Q3 + 1.5×IQR). "
            "For fuel_efficiency, the lower bound was floored at 0.1 to exclude zero/negative values:",
            body_style),
        metric_table(
            [["Feature", "Lower Bound", "Upper Bound", "Rows Removed"],
             ["fuel_efficiency",            "0.10",     "64.75",    "383"],
             ["rated_horsepower",           "−82.50",   "657.50",   "722"],
             ["equivalent_test_weight_lbs", "1,812.50", "7,312.50", "0"],
             ["engine_size_l",              "−0.18",    "5.64",     "738"]],
            col_widths=[5.5*cm, 3*cm, 3*cm, 3*cm],
        ),
        Spacer(1, 0.3*cm),
        Paragraph(
            "After filtering, fuel_efficiency ranges from 1.5 to 64.7 MPG with a mean of "
            "32.7 MPG and standard deviation of 10.8 MPG — a clean, well-bounded target.",
            body_style),
    ]


def sec_features():
    return [
        *section_header("4.  Feature Engineering"),
        Paragraph(
            "No new features were constructed. The 10 features used by all models are:",
            body_style),
        metric_table(
            [["Feature", "Type", "Description"],
             ["car_make",                   "Categorical", "Vehicle manufacturer (Ford, Toyota, …)"],
             ["year",                       "Numeric",     "Model year (2020–2026)"],
             ["rated_horsepower",           "Numeric",     "Engine power (hp)"],
             ["cylinders_rotors",           "Numeric",     "Engine cylinder/rotor count"],
             ["gears",                      "Numeric",     "Number of transmission gears"],
             ["equivalent_test_weight_lbs", "Numeric",     "Standardised test weight (lbs)"],
             ["fuel_type",                  "Categorical", "Fuel grade (Tier 2 Gasoline, …)"],
             ["engine_size_l",              "Numeric",     "Engine displacement (litres)"],
             ["driving_cycle",              "Categorical", "Test procedure (city/highway/…)"],
             ["fe_unit",                    "Categorical", "Unit of measurement (MPG, …)"]],
            col_widths=[5*cm, 2.8*cm, 7.2*cm],
        ),
        Spacer(1, 0.2*cm),
        Paragraph(
            "<b>Encoding strategy:</b> Categorical features require numeric representation. "
            "Two strategies were applied depending on the model type:",
            body_style),
        bullet("<b>LabelEncoder</b> — used for tree-based models (Random Forest, Decision Tree). "
               "Trees split on thresholds so arbitrary integer codes work fine."),
        bullet("<b>pd.get_dummies + StandardScaler</b> — used for distance/linear models "
               "(Neural Network, Linear Regression, KNN). LabelEncoder would introduce false "
               "ordinal relationships (e.g. Ford=0 < Toyota=5 < BMW=10 makes no mathematical sense "
               "when multiplied by a coefficient)."),
        Spacer(1, 0.3*cm),
    ]


def sec_models():
    elems = [*section_header("5.  Machine Learning Models")]
    elems += [
        Paragraph(
            "All models were trained on an 80/20 train-test split (random_state=42 for "
            "reproducibility). The same preprocessed dataset (df_model, 20,827 rows) was "
            "used for all models to ensure a fair comparison.",
            body_style),
        Spacer(1, 0.3*cm),
    ]
    return elems


def model_block(rank, name, color, results, why_chosen, how_works, why_not_others, plots_desc):
    rank_label = {1:"🥇 Rank 1", 2:"🥈 Rank 2", 3:"🥉 Rank 3", 4:"Rank 4", 5:"Rank 5"}.get(rank, f"Rank {rank}")
    header_tbl = Table(
        [[Paragraph(f"{rank_label}  —  {name}",
                    ParagraphStyle("mh", fontSize=13, fontName="Helvetica-Bold",
                                   textColor=WHITE, alignment=TA_LEFT))]],
        colWidths=[W - 4*cm],
    )
    header_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0),(-1,-1), color),
        ("TOPPADDING", (0,0),(-1,-1), 8),
        ("BOTTOMPADDING",(0,0),(-1,-1),8),
        ("LEFTPADDING",(0,0),(-1,-1),12),
        ("ROUNDEDCORNERS",[6]),
    ]))

    res_tbl = metric_table(
        [["MAE", "RMSE", "R²"],
         [results["MAE"], results["RMSE"], results["R²"]]],
        col_widths=[5*cm, 5*cm, 5*cm],
    )

    elems = [
        KeepTogether([
            header_tbl,
            Spacer(1, 0.3*cm),
            Paragraph("<b>Results</b>", h3_style),
            res_tbl,
            Spacer(1, 0.3*cm),
            Paragraph("<b>Why this model was chosen</b>", h3_style),
            Paragraph(why_chosen, body_style),
            Paragraph("<b>How it works on this data</b>", h3_style),
            Paragraph(how_works, body_style),
            Paragraph("<b>Why it ranks here (vs. other models)</b>", h3_style),
            Paragraph(why_not_others, body_style),
            Paragraph("<b>Plots generated</b>", h3_style),
        ]),
    ]
    for p in plots_desc:
        elems.append(bullet(p))
    elems.append(Spacer(1, 0.5*cm))
    return elems


def sec_rf():
    return [
        subsection("5.1  Random Forest Regressor"),
        *model_block(
            rank=1, name="Random Forest", color=GREEN,
            results={"MAE": "1.1733", "RMSE": "1.9048", "R²": "0.9693"},
            why_chosen=(
                "Random Forest is an ensemble of decision trees trained on random subsets of "
                "data and features (bagging). It was included because it is the most reliable "
                "general-purpose algorithm for tabular regression — robust to outliers, immune "
                "to feature scaling, and capable of capturing complex non-linear interactions "
                "between horsepower, weight, driving cycle, and MPG without any manual tuning."
            ),
            how_works=(
                "100 decision trees were trained (n_estimators=100, random_state=42, n_jobs=−1 "
                "for parallel execution). Each tree sees a bootstrapped sample of the training "
                "data and a random subset of features at each split. Predictions are averaged "
                "across all trees, which reduces variance and prevents overfitting. LabelEncoder "
                "was used for categorical features since trees split on numeric thresholds."
            ),
            why_not_others=(
                "Random Forest outperforms Decision Tree because averaging 100 trees eliminates "
                "the high variance of a single tree. It beats Neural Network on this dataset "
                "because tabular data with mixed feature types (numerics + encoded categoricals) "
                "is a natural fit for tree ensembles — NN requires more data and tuning to reach "
                "the same accuracy. It dominates Linear Regression and KNN because the "
                "fuel_efficiency relationship is highly non-linear (a 600hp sports car at highway "
                "speed behaves very differently from a 150hp compact at city speed)."
            ),
            plots_desc=[
                "Feature importance bar chart — driving_cycle and fe_unit dominate, confirming "
                "that the test procedure (city vs highway) is the strongest predictor of MPG",
                "Actual vs Predicted scatter — points cluster tightly around the diagonal (y=x line)",
            ],
        ),
    ]


def sec_dt():
    return [
        subsection("5.2  Decision Tree Regressor"),
        *model_block(
            rank=2, name="Decision Tree", color=BLUE,
            results={"MAE": "1.2062", "RMSE": "2.0807", "R²": "0.9634"},
            why_chosen=(
                "Decision Tree was included as the interpretable single-tree baseline against "
                "which the Random Forest ensemble is measured. It is fast to train, produces "
                "human-readable if-then rules, and serves as the building block of the "
                "Random Forest. Including it makes the ensemble gain visible — every "
                "improvement in RF over DT comes directly from bagging and feature randomisation."
            ),
            how_works=(
                "A single CART tree was grown to full depth (no max_depth constraint, "
                "random_state=42). The tree recursively splits the training set on the feature "
                "and threshold that minimises the mean squared error of the resulting child nodes. "
                "At prediction time, a vehicle traverses the tree from root to a leaf, and the "
                "leaf's average training MPG is returned."
            ),
            why_not_others=(
                "Decision Tree ranks below Random Forest because a single fully-grown tree "
                "overfits to training noise — its R² is 0.003 lower and RMSE is 0.18 higher. "
                "It still outperforms Neural Network, Linear Regression, and KNN because it "
                "captures non-linear structure natively and handles the mixed feature types well "
                "without needing scaling."
            ),
            plots_desc=[
                "Feature importance bar chart — similar pattern to RF, confirming driving_cycle "
                "and fe_unit are the dominant splits",
                "Actual vs Predicted scatter — slightly more scatter than RF at extreme MPG values",
            ],
        ),
    ]


def sec_nn():
    return [
        subsection("5.3  Neural Network (Keras / TensorFlow)"),
        *model_block(
            rank=3, name="Neural Network", color=ORANGE,
            results={"MAE": "1.8106", "RMSE": "2.6341", "R²": "0.9414"},
            why_chosen=(
                "A feedforward neural network was included to represent the deep learning "
                "paradigm and to test whether the added representational power of multiple "
                "hidden layers could match or exceed the tree ensembles on this dataset. "
                "Neural networks can theoretically learn any function, making them a natural "
                "candidate for a regression problem with complex interactions."
            ),
            how_works=(
                "Architecture: Input → Dense(64, ReLU) → Dense(32, ReLU) → Dense(1, linear). "
                "Compiled with Adam (lr=0.0005) and MSE loss. Trained for up to 100 epochs "
                "with EarlyStopping (patience=10, restore_best_weights=True) — stopped at "
                "epoch 58. Both X and y were StandardScaler-normalised before training; "
                "y predictions were inverse-transformed back to MPG for evaluation. "
                "pd.get_dummies was used for categorical encoding."
            ),
            why_not_others=(
                "The NN ranks third, below both tree models, for two reasons: (1) tabular "
                "datasets with <100k rows and mixed categorical/numeric features are a known "
                "weak spot for neural networks — they lack the inductive bias that trees have "
                "for axis-aligned splits on categorical features; (2) the relatively small "
                "dataset (20k rows) limits the NN's ability to learn subtle patterns without "
                "overfitting. That said, R²=0.9414 is still strong and outperforms the "
                "distance-based and linear methods."
            ),
            plots_desc=[
                "Training vs Validation Loss curve — converges cleanly, no divergence",
                "Training vs Validation MAE curve",
                "Actual vs Predicted scatter",
                "Prediction Error Distribution histogram",
                "Residual Plot",
                "Feature Correlation Heatmap (seaborn)",
            ],
        ),
    ]


def sec_lr():
    return [
        subsection("5.4  Linear Regression"),
        *model_block(
            rank=4, name="Linear Regression", color=GRAY,
            results={"MAE": "3.3487", "RMSE": "4.5741", "R²": "0.8209"},
            why_chosen=(
                "Linear Regression was included as the classical statistical baseline — the "
                "simplest possible model that produces an interpretable equation. It was merged "
                "from a collaborator's notebook (lnearreg.ipynb) and fixed to use the correct "
                "encoding scheme. Its R² sets the lower bound of 'acceptable' performance and "
                "quantifies how much value the non-linear models add."
            ),
            how_works=(
                "pd.get_dummies (drop_first=True) expanded 4 categorical columns into 71 binary "
                "indicator columns, giving 77 total features. StandardScaler normalised all "
                "features to mean=0, std=1 before fitting (required for coefficient "
                "interpretability and numerical stability). The model fits a hyperplane: "
                "MPG = β₀ + β₁×year + β₂×hp + … minimising residual sum of squares. "
                "random_state=0 was kept from the original collaborator's code."
            ),
            why_not_others=(
                "Linear Regression ranks 4th because MPG is fundamentally non-linear — a "
                "turbocharged 4-cylinder and a naturally-aspirated V8 with similar horsepower "
                "have very different efficiency curves that a straight line cannot capture. "
                "The RMSE of 4.57 MPG (vs RF's 1.90) confirms this. It outperforms nothing "
                "except potentially pure random guessing; even KNN beats it slightly in R². "
                "Its main value is interpretability: the coefficient table shows that "
                "rated_horsepower (−4.32) and gears (−2.35) are the strongest negative "
                "predictors of MPG."
            ),
            plots_desc=[
                "Actual vs Predicted scatter — wider spread than tree models",
                "Residual Plot — fanned pattern confirms heteroscedasticity (non-constant variance)",
                "Error Distribution histogram",
                "Top-15 Feature Coefficients bar chart (green = positive, red = negative)",
                "Sample prediction table (5 rows)",
            ],
        ),
    ]


def sec_knn():
    return [
        subsection("5.5  K-Nearest Neighbors Regressor"),
        *model_block(
            rank=5, name="K-Nearest Neighbors", color=RED,
            results={"MAE": "2.0608", "RMSE": "3.1640", "R²": "0.9154"},
            why_chosen=(
                "KNN was added as the instance-based learning representative. Unlike the "
                "other models, KNN makes no assumption about the data distribution — it "
                "simply finds the K most similar training vehicles and averages their MPG. "
                "This makes it a useful sanity check: if very similar cars (same make, "
                "engine size, driving cycle) exist in the training data, KNN should perform well."
            ),
            how_works=(
                "pd.get_dummies + StandardScaler were applied (required — KNN uses Euclidean "
                "distance, so unscaled features like weight in lbs would dominate over engine "
                "size in litres). K=10 was selected after a K-optimisation sweep from K=1 to "
                "K=30. For each test vehicle, the 10 nearest training neighbours (by L2 "
                "distance in the 77-dimensional scaled feature space) are found and their "
                "MPG values are averaged."
            ),
            why_not_others=(
                "KNN ranks last despite its reasonable R²=0.9154. The main limitation is "
                "scalability and the curse of dimensionality: with 77 features after one-hot "
                "encoding, Euclidean distance becomes less meaningful in high dimensions. "
                "It also has no model compression — prediction requires storing and searching "
                "all 16,661 training points. It does beat Linear Regression (R² 0.92 vs 0.82) "
                "because it captures local non-linearities without requiring a global linear fit. "
                "With K=10 and proper scaling it is a solid non-parametric baseline."
            ),
            plots_desc=[
                "K optimisation curve (R² vs K=1 to 30) — shows K=10 is near the optimal plateau",
                "Actual vs Predicted scatter",
                "Residual Plot",
                "Error Distribution histogram",
                "Sample prediction table (5 rows)",
            ],
        ),
    ]


def sec_comparison():
    return [
        PageBreak(),
        *section_header("6.  Model Comparison & Ranking"),
        Paragraph(
            "The table below ranks all five models by R² (descending). All models were "
            "evaluated on the same held-out test set (20% of 20,827 rows = 4,166 rows).",
            body_style),
        Spacer(1, 0.3*cm),
        metric_table(
            [["Rank", "Model", "MAE ↓", "RMSE ↓", "R² ↑", "Encoding"],
             ["🥇 1", "Random Forest",     "1.1733", "1.9048", "0.9693", "LabelEncoder"],
             ["🥈 2", "Decision Tree",     "1.2062", "2.0807", "0.9634", "LabelEncoder"],
             ["🥉 3", "Neural Network",    "1.8106", "2.6341", "0.9414", "get_dummies + Scaler"],
             ["  4",  "K-Nearest Neighbors","2.0608","3.1640", "0.9154", "get_dummies + Scaler"],
             ["  5",  "Linear Regression", "3.3487", "4.5741", "0.8209", "get_dummies + Scaler"]],
            col_widths=[1.5*cm, 4.5*cm, 2.2*cm, 2.2*cm, 2.2*cm, 4.4*cm],
        ),
        Spacer(1, 0.5*cm),
        subsection("Key Takeaways"),
        bullet("<b>Tree-based models dominate</b> — RF and DT both exceed R²=0.96 because "
               "the dataset has strong categorical structure (driving_cycle alone can separate "
               "city from highway MPG) that trees exploit perfectly with LabelEncoder splits."),
        bullet("<b>Neural Network falls short of trees</b> — 20k rows is sufficient but not "
               "large enough for the NN's 7,105 parameters to consistently outperform "
               "well-tuned trees. With 200k+ rows the NN would likely close the gap."),
        bullet("<b>KNN beats LR</b> — the non-linearity in MPG is better captured by "
               "instance-based averaging than a global linear plane. However KNN's high "
               "dimensionality (77 features) limits its potential."),
        bullet("<b>LR is the honest baseline</b> — R²=0.82 means 18% of MPG variance is "
               "unexplainable by a linear combination of features, confirming that non-linear "
               "methods are justified for this dataset."),
        bullet("<b>MAE vs RMSE</b> — the gap between MAE and RMSE widens for weaker models "
               "(LR: MAE=3.35, RMSE=4.57) indicating they make occasional large errors; "
               "RF's gap is narrow (1.17 vs 1.90), meaning its errors are consistently small."),
        Spacer(1, 0.3*cm),
    ]


def sec_webapp():
    return [
        *section_header("7.  Web Application"),
        Paragraph(
            "A Streamlit web application (app.py) provides an interactive interface for "
            "exploring the dataset and getting live predictions.",
            body_style),
        metric_table(
            [["Page", "Description"],
             ["🏠 Home",            "Dataset statistics, MPG distribution chart, Top-10 car makes, model summary table"],
             ["📊 Data Explorer",   "Filter by make/year/MPG range, feature distributions, correlation heatmap"],
             ["🏆 Model Comparison","Ranked results table with colour-coded R²/MAE/RMSE, 3-panel bar chart, best-model badge"],
             ["🔮 Live Prediction", "Select model, enter specs, get instant MPG prediction + distance calculator (miles/km)"]],
            col_widths=[4*cm, 11*cm],
        ),
        Spacer(1, 0.3*cm),
        Paragraph(
            "Run with: <b>python -m streamlit run app.py</b>",
            ParagraphStyle("code", parent=body_style, fontName="Courier", fontSize=10,
                           backColor=HexColor("#F1F5F9"), leftIndent=12, rightIndent=12,
                           borderPadding=6),
        ),
        Spacer(1, 0.3*cm),
    ]


def sec_conclusion():
    return [
        *section_header("8.  Conclusion"),
        Paragraph(
            "This project successfully demonstrates that vehicle fuel efficiency can be "
            "predicted with high accuracy from standard EPA test measurements. The Random "
            "Forest Regressor achieved R²=0.9693, meaning it explains 96.9% of the variance "
            "in MPG — a prediction error of only ±1.17 MPG on average.",
            body_style),
        Paragraph(
            "The central lesson is that <b>model selection must match the data structure</b>. "
            "The strong performance of tree-based models (RF, DT) confirms that fuel "
            "efficiency is governed by discrete categorical thresholds (driving cycle, fuel type) "
            "rather than smooth linear gradients. This is why Linear Regression, despite being "
            "the most theoretically transparent model, produces the weakest predictions.",
            body_style),
        subsection("Potential Future Work"),
        bullet("Add Gradient Boosting (XGBoost/LightGBM) — likely to achieve R²≥0.98"),
        bullet("Hyperparameter optimisation via GridSearchCV for RF and NN"),
        bullet("Expand dataset with pre-2020 EPA files for more training diversity"),
        bullet("Add SHAP explainability plots to interpret individual predictions"),
        bullet("Deploy Streamlit app to Streamlit Cloud or Hugging Face Spaces"),
        Spacer(1, 1*cm),
        HRFlowable(width="100%", thickness=1, color=TEAL),
        Spacer(1, 0.3*cm),
        Paragraph(
            "Report generated automatically from project source code and notebook outputs.",
            caption_style),
    ]


# ── Build PDF ─────────────────────────────────────────────────────────────────
def build():
    out = "../docs/FuelML_Report.pdf"
    doc = SimpleDocTemplate(
        out, pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm,
        title="Vehicle Fuel Efficiency ML Report",
        author="FuelML Project",
    )

    story = []
    story += cover_page()
    story += toc()
    story += sec_overview()
    story += sec_dataset()
    story += sec_preprocessing()
    story += sec_features()
    story += sec_models()
    story += sec_rf()
    story += sec_dt()
    story += [PageBreak()]
    story += sec_nn()
    story += sec_lr()
    story += [PageBreak()]
    story += sec_knn()
    story += sec_comparison()
    story += sec_webapp()
    story += sec_conclusion()

    def on_page(canvas, doc):
        canvas.saveState()
        # header bar
        canvas.setFillColor(NAVY)
        canvas.rect(0, H - 1.2*cm, W, 1.2*cm, fill=1, stroke=0)
        canvas.setFillColor(TEAL)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawString(2*cm, H - 0.8*cm, "Vehicle Fuel Efficiency — ML Project Report")
        # footer
        canvas.setFillColor(LIGHT)
        canvas.rect(0, 0, W, 1*cm, fill=1, stroke=0)
        canvas.setFillColor(GRAY)
        canvas.setFont("Helvetica", 7)
        canvas.drawString(2*cm, 0.35*cm, "FuelML Project  ·  EPA Test Car Data 2021–2026")
        canvas.drawRightString(W - 2*cm, 0.35*cm, f"Page {doc.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f"Saved: {out}")


if __name__ == "__main__":
    build()
