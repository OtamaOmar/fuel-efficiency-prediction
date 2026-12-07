"""
Generates 4 PNG files showing how each model works on the data:
  1. model_internals.png    — DT tree, NN curve, KNN elbow, LR coefficients, RF importance
  2. model_grids.png        — Actual vs Pred / Residuals / Error distribution per model
  3. model_metrics.png      — R², MAE, RMSE bars + accuracy zones + error boxplot
  4. model_cdf.png          — Cumulative error curve (all models overlaid)

Run: python make_visuals.py
"""

import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
from sklearn.ensemble import RandomForestRegressor
from sklearn.tree import DecisionTreeRegressor, plot_tree
from sklearn.linear_model import LinearRegression
from sklearn.neighbors import KNeighborsRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# ── Theme ─────────────────────────────────────────────────────────────────────
COLORS = {
    "Random Forest"     : "#11998e",
    "Decision Tree"     : "#4C78A8",
    "Neural Network"    : "#F58518",
    "KNN"               : "#E45756",
    "Linear Regression" : "#9B59B6",
}
BG = "#0D1B2A"; PANEL = "#16213E"; TEXT = "#E2E8F0"
SUBTEXT = "#94A3B8"; ACCENT = "#00C9A7"; GRID = "#2D3748"

plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": PANEL, "axes.edgecolor": GRID,
    "axes.labelcolor": TEXT, "xtick.color": SUBTEXT, "ytick.color": SUBTEXT,
    "text.color": TEXT, "grid.color": GRID, "grid.alpha": 0.5,
    "axes.titlecolor": TEXT, "font.family": "DejaVu Sans",
})

# ── Load & preprocess ─────────────────────────────────────────────────────────
FILES = [
    "../data/20tstcar-2021-03-02.xlsx", "../data/22-testcar-2023-06-13.xlsx",
    "../data/23-testcar-2024-05-17_0.xlsx", "../data/24-testcar-2025-05.xlsx",
    "../data/25-testcar-2026-01-21.xlsx",   "../data/26-testcar-2026-01-21.xlsx",
]
COLS = [
    "Represented Test Veh Make", "Represented Test Veh Model", "Model Year",
    "Rated Horsepower", "# of Cylinders and Rotors", "# of Gears",
    "Equivalent Test Weight (lbs.)", "RND_ADJ_FE", "Test Fuel Type Description",
    "Test Veh Displacement (L)", "Test Procedure Description", "FE_UNIT",
]
RENAME = {
    "Represented Test Veh Make": "car_make", "Model Year": "year",
    "Rated Horsepower": "rated_horsepower", "# of Cylinders and Rotors": "cylinders_rotors",
    "# of Gears": "gears", "Equivalent Test Weight (lbs.)": "equivalent_test_weight_lbs",
    "RND_ADJ_FE": "fuel_efficiency", "Test Fuel Type Description": "fuel_type",
    "Test Veh Displacement (L)": "engine_size_l", "Test Procedure Description": "driving_cycle",
    "FE_UNIT": "fe_unit",
}
CAT_COLS  = ["car_make", "fuel_type", "driving_cycle", "fe_unit"]
FEAT_TREE = ["car_make", "year", "rated_horsepower", "cylinders_rotors", "gears",
             "equivalent_test_weight_lbs", "fuel_type", "engine_size_l", "driving_cycle", "fe_unit"]
IQR_COLS  = ["fuel_efficiency", "rated_horsepower", "equivalent_test_weight_lbs", "engine_size_l"]

print("Loading & preprocessing data...")
frames = [pd.read_excel(f, usecols=COLS) for f in FILES]
df = pd.concat(frames, ignore_index=True).rename(columns=RENAME)
df = df.drop(columns=["Represented Test Veh Model"]).dropna().reset_index(drop=True)
for col in IQR_COLS:
    Q1, Q3 = df[col].quantile(0.25), df[col].quantile(0.75)
    IQR = Q3 - Q1
    lo = max(Q1 - 1.5*IQR, 0.1) if col == "fuel_efficiency" else Q1 - 1.5*IQR
    df = df[df[col].between(lo, Q3 + 1.5*IQR)]
df = df.reset_index(drop=True)
print(f"Clean rows: {len(df):,}")

# Tree encoding
df_tree = df.copy()
le_map = {}
for col in CAT_COLS:
    le = LabelEncoder()
    df_tree[col] = le.fit_transform(df_tree[col].astype(str))
    le_map[col] = le
X_tree = df_tree[FEAT_TREE]
y = df["fuel_efficiency"]
X_tr_t, X_te_t, y_tr, y_te = train_test_split(X_tree, y, test_size=0.2, random_state=42)

# Linear encoding
X_dum = pd.get_dummies(df.drop(columns=["fuel_efficiency"]), columns=CAT_COLS, drop_first=True)
dum_cols = X_dum.columns.tolist()
X_tr_d, X_te_d, y_tr_d, y_te_d = train_test_split(X_dum, y, test_size=0.2, random_state=42)
sc = StandardScaler()
X_tr_sc = sc.fit_transform(X_tr_d)
X_te_sc = sc.transform(X_te_d)

# ── Train all models & store results ──────────────────────────────────────────
print("Training models...")
results = {}

rf = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
rf.fit(X_tr_t, y_tr)
pred_rf = rf.predict(X_te_t)
results["Random Forest"] = dict(actual=y_te.values, pred=pred_rf,
    errors=y_te.values-pred_rf,
    MAE=mean_absolute_error(y_te,pred_rf),
    RMSE=np.sqrt(mean_squared_error(y_te,pred_rf)),
    R2=r2_score(y_te,pred_rf))

# DT with full depth for evaluation, limited depth for visualization
dt_full = DecisionTreeRegressor(random_state=42)
dt_full.fit(X_tr_t, y_tr)
pred_dt = dt_full.predict(X_te_t)
results["Decision Tree"] = dict(actual=y_te.values, pred=pred_dt,
    errors=y_te.values-pred_dt,
    MAE=mean_absolute_error(y_te,pred_dt),
    RMSE=np.sqrt(mean_squared_error(y_te,pred_dt)),
    R2=r2_score(y_te,pred_dt))

dt_viz = DecisionTreeRegressor(max_depth=4, random_state=42)  # shallow copy for viz
dt_viz.fit(X_tr_t, y_tr)

knn = KNeighborsRegressor(n_neighbors=10, n_jobs=-1)
knn.fit(X_tr_sc, y_tr_d)
pred_knn = knn.predict(X_te_sc)
results["KNN"] = dict(actual=y_te_d.values, pred=pred_knn,
    errors=y_te_d.values-pred_knn,
    MAE=mean_absolute_error(y_te_d,pred_knn),
    RMSE=np.sqrt(mean_squared_error(y_te_d,pred_knn)),
    R2=r2_score(y_te_d,pred_knn))

lr = LinearRegression()
lr.fit(X_tr_sc, y_tr_d)
pred_lr = lr.predict(X_te_sc)
results["Linear Regression"] = dict(actual=y_te_d.values, pred=pred_lr,
    errors=y_te_d.values-pred_lr,
    MAE=mean_absolute_error(y_te_d,pred_lr),
    RMSE=np.sqrt(mean_squared_error(y_te_d,pred_lr)),
    R2=r2_score(y_te_d,pred_lr))

# KNN elbow data
print("  Computing KNN elbow curve...")
k_vals = range(1, 31)
k_r2   = []
for k in k_vals:
    m = KNeighborsRegressor(n_neighbors=k, n_jobs=-1)
    m.fit(X_tr_sc, y_tr_d)
    k_r2.append(r2_score(y_te_d, m.predict(X_te_sc)))
best_k = list(k_vals)[np.argmax(k_r2)]

# Neural Network
nn_history = None
print("  Training Neural Network...")
try:
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Dense, Input
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping

    y_sc2 = StandardScaler()
    y_tr_sc2 = y_sc2.fit_transform(y_tr_d.values.reshape(-1,1))

    nn = Sequential([Input(shape=(X_tr_sc.shape[1],)),
                     Dense(64, activation="relu"),
                     Dense(32, activation="relu"),
                     Dense(1)])
    nn.compile(optimizer=Adam(0.0005), loss="mse", metrics=["mae"])
    hist = nn.fit(X_tr_sc, y_tr_sc2, validation_split=0.2, epochs=100, batch_size=32,
                  callbacks=[EarlyStopping(patience=10, restore_best_weights=True)], verbose=0)
    nn_history = hist.history

    pred_nn = y_sc2.inverse_transform(nn.predict(X_te_sc, verbose=0)).flatten()
    results["Neural Network"] = dict(actual=y_te_d.values, pred=pred_nn,
        errors=y_te_d.values-pred_nn,
        MAE=mean_absolute_error(y_te_d,pred_nn),
        RMSE=np.sqrt(mean_squared_error(y_te_d,pred_nn)),
        R2=r2_score(y_te_d,pred_nn))
    nn_available = True
except Exception as e:
    print(f"  NN skipped: {e}")
    nn_available = False

MODEL_ORDER = ["Random Forest", "Decision Tree", "Neural Network", "KNN", "Linear Regression"]
MODEL_ORDER = [m for m in MODEL_ORDER if m in results]


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 1 — Model Internals: how each model "sees" the data
# ═══════════════════════════════════════════════════════════════════════════════
print("\nBuilding Figure 1: model internals...")
fig1 = plt.figure(figsize=(24, 16), facecolor=BG)
fig1.suptitle("How Each Model Works Internally on Our Data",
              fontsize=17, fontweight="bold", color=TEXT, y=0.995)

# Layout: DT tree takes the full top row; bottom 4 panels side by side
gs = gridspec.GridSpec(2, 4, figure=fig1,
                       top=0.96, bottom=0.04, left=0.04, right=0.98,
                       hspace=0.42, wspace=0.35)

# ── Panel A: Decision Tree (max_depth=4) ─────────────────────────────────────
ax_dt = fig1.add_subplot(gs[0, :])  # full top row
ax_dt.set_facecolor(PANEL)

# Map label-encoded feature names back to readable labels
readable = {
    "car_make": "car_make (brand code)",
    "year": "year",
    "rated_horsepower": "horsepower",
    "cylinders_rotors": "cylinders",
    "gears": "gears",
    "equivalent_test_weight_lbs": "weight_lbs",
    "fuel_type": "fuel_type (code)",
    "engine_size_l": "engine_L",
    "driving_cycle": "driving_cycle (code)",
    "fe_unit": "fe_unit (code)",
}
feat_labels = [readable.get(f, f) for f in FEAT_TREE]

plot_tree(
    dt_viz,
    feature_names=feat_labels,
    filled=True,
    rounded=True,
    max_depth=4,
    ax=ax_dt,
    fontsize=6,
    impurity=False,
    precision=1,
)
ax_dt.set_title(
    f"Decision Tree — Top 4 Levels of Splits  "
    f"(full tree has {dt_full.get_depth()} levels, {dt_full.get_n_leaves()} leaves)\n"
    f"Each node shows: split condition | samples | avg MPG",
    fontsize=11, fontweight="bold", color=COLORS["Decision Tree"], pad=10,
)

# colour the tree boxes to match our palette
for artist in ax_dt.get_children():
    if hasattr(artist, "set_facecolor"):
        fc = artist.get_facecolor()
        if fc and fc != (0,0,0,0):
            artist.set_edgecolor(COLORS["Decision Tree"])

# ── Panel B: Random Forest — Feature Importances ─────────────────────────────
ax_rf = fig1.add_subplot(gs[1, 0])
rf_imp = pd.Series(rf.feature_importances_, index=feat_labels).sort_values()
bars = ax_rf.barh(rf_imp.index, rf_imp.values, color=COLORS["Random Forest"], alpha=0.85)
for bar, val in zip(bars, rf_imp.values):
    ax_rf.text(val + 0.003, bar.get_y() + bar.get_height()/2,
               f"{val:.3f}", va="center", fontsize=7, color=TEXT)
ax_rf.set_title(
    f"Random Forest\n100 trees, avg feature importance\nR² = {results['Random Forest']['R2']:.4f}",
    fontsize=9, fontweight="bold", color=COLORS["Random Forest"],
)
ax_rf.set_xlabel("Importance (mean decrease in MSE)", fontsize=7)
ax_rf.grid(True, axis="x", alpha=0.3)

# ── Panel C: Neural Network — Training Curve ──────────────────────────────────
ax_nn = fig1.add_subplot(gs[1, 1])
if nn_available and nn_history:
    epochs = range(1, len(nn_history["loss"]) + 1)
    ax_nn.plot(epochs, nn_history["loss"],     color=COLORS["Neural Network"], lw=2, label="Train Loss")
    ax_nn.plot(epochs, nn_history["val_loss"], color=COLORS["Neural Network"], lw=2,
               linestyle="--", alpha=0.7, label="Val Loss")
    best_ep = np.argmin(nn_history["val_loss"]) + 1
    ax_nn.axvline(best_ep, color="white", lw=1, linestyle=":", alpha=0.7)
    ax_nn.text(best_ep + 0.5, ax_nn.get_ylim()[1]*0.9,
               f"Best epoch\n= {best_ep}", fontsize=7, color=SUBTEXT)
    ax_nn.set_xlabel("Epoch", fontsize=7)
    ax_nn.set_ylabel("MSE Loss (scaled y)", fontsize=7)
    ax_nn.legend(fontsize=7, facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT)
    r2_nn = results["Neural Network"]["R2"]
else:
    ax_nn.text(0.5, 0.5, "NN not available\n(TensorFlow not installed)",
               ha="center", va="center", fontsize=10, color=SUBTEXT,
               transform=ax_nn.transAxes)
    r2_nn = "N/A"
ax_nn.set_title(
    f"Neural Network\nInput→Dense(64,ReLU)→Dense(32,ReLU)→Output\nR² = {r2_nn if isinstance(r2_nn,str) else f'{r2_nn:.4f}'}",
    fontsize=9, fontweight="bold", color=COLORS["Neural Network"],
)
ax_nn.grid(True, alpha=0.3)

# ── Panel D: KNN — K Optimisation Elbow ──────────────────────────────────────
ax_knn = fig1.add_subplot(gs[1, 2])
ax_knn.plot(list(k_vals), k_r2, color=COLORS["KNN"], lw=2.2, marker="o",
            markersize=3.5, markerfacecolor=COLORS["KNN"])
ax_knn.axvline(best_k, color="white", lw=1.2, linestyle="--", alpha=0.8)
ax_knn.axhline(k_r2[best_k-1], color="white", lw=0.7, linestyle=":", alpha=0.5)
ax_knn.scatter([best_k], [k_r2[best_k-1]], color="white", s=60, zorder=5)
ax_knn.text(best_k + 0.5, k_r2[best_k-1] - 0.003,
            f"Best K={best_k}\nR²={k_r2[best_k-1]:.4f}", fontsize=7.5, color=TEXT)
ax_knn.set_xlabel("Number of Neighbours (K)", fontsize=7)
ax_knn.set_ylabel("R² on Test Set", fontsize=7)
ax_knn.set_title(
    f"K-Nearest Neighbours\nElbow curve: finding optimal K\nR² at K=10 = {results['KNN']['R2']:.4f}",
    fontsize=9, fontweight="bold", color=COLORS["KNN"],
)
ax_knn.grid(True, alpha=0.3)

# ── Panel E: Linear Regression — Top Coefficients ────────────────────────────
ax_lr = fig1.add_subplot(gs[1, 3])
coef_series = pd.Series(lr.coef_, index=dum_cols)
# show only numeric features + top 5 positive/negative dummies
num_feats = ["year", "rated_horsepower", "cylinders_rotors", "gears",
             "equivalent_test_weight_lbs", "engine_size_l"]
top_pos = coef_series[~coef_series.index.isin(num_feats)].nlargest(4)
top_neg = coef_series[~coef_series.index.isin(num_feats)].nsmallest(4)
num_coef = coef_series[coef_series.index.isin(num_feats)]
show_coef = pd.concat([top_neg, num_coef, top_pos]).sort_values()

colors_lr = [COLORS["Linear Regression"] if v >= 0 else "#E45756"
             for v in show_coef.values]
ax_lr.barh(range(len(show_coef)), show_coef.values, color=colors_lr, alpha=0.85)
ax_lr.set_yticks(range(len(show_coef)))
labels_lr = [lbl if len(lbl) <= 25 else lbl[:22] + "…" for lbl in show_coef.index]
ax_lr.set_yticklabels(labels_lr, fontsize=6.5)
ax_lr.axvline(0, color="white", lw=0.8, alpha=0.6)
ax_lr.set_xlabel("Coefficient value (standardised features)", fontsize=7)
ax_lr.set_title(
    f"Linear Regression\nTop coefficients (how each feature affects MPG)\nR² = {results['Linear Regression']['R2']:.4f}",
    fontsize=9, fontweight="bold", color=COLORS["Linear Regression"],
)
ax_lr.grid(True, axis="x", alpha=0.3)

fig1.savefig("../docs/model_internals.png", dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(fig1)
print("  Saved model_internals.png")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 2 — Prediction grids per model
# ═══════════════════════════════════════════════════════════════════════════════
print("Building Figure 2: prediction grids...")
n_m = len(MODEL_ORDER)
fig2 = plt.figure(figsize=(5*n_m, 14), facecolor=BG)
fig2.suptitle("Prediction Quality — All 5 Models on the Same Test Set",
              fontsize=14, fontweight="bold", color=TEXT, y=0.995)
gs2 = gridspec.GridSpec(3, n_m, figure=fig2, hspace=0.5, wspace=0.32,
                        top=0.96, bottom=0.05, left=0.05, right=0.98)

for col, name in enumerate(MODEL_ORDER):
    r = results[name]; c = COLORS[name]
    actual, pred, errors = r["actual"], r["pred"], r["errors"]
    mn, mx = actual.min(), actual.max()
    rank = col + 1
    badge = {1:"🥇",2:"🥈",3:"🥉"}.get(rank, f"#{rank}")

    # Actual vs Predicted
    ax = fig2.add_subplot(gs2[0, col])
    ax.scatter(actual, pred, alpha=0.15, s=4, color=c, rasterized=True)
    ax.plot([mn,mx],[mn,mx],"w--",lw=1.0,alpha=0.6)
    ax.set_xlim(mn-1,mx+1); ax.set_ylim(mn-1,mx+1)
    if col == 0: ax.set_ylabel("Predicted MPG", fontsize=7)
    ax.set_xlabel("Actual MPG", fontsize=7)
    ax.set_title(f"{badge} {name}\nR² = {r['R2']:.4f}", fontsize=9,
                 fontweight="bold", color=c, pad=5)
    ax.grid(True, alpha=0.25)
    # tight-band annotation
    within2 = np.mean(np.abs(errors) <= 2) * 100
    ax.text(0.03, 0.93, f"{within2:.0f}% within ±2 MPG",
            transform=ax.transAxes, fontsize=6.5, color=TEXT,
            bbox=dict(boxstyle="round,pad=0.3", facecolor=PANEL, edgecolor=c, alpha=0.8))

    # Residuals
    ax2 = fig2.add_subplot(gs2[1, col])
    ax2.scatter(pred, errors, alpha=0.15, s=4, color=c, rasterized=True)
    ax2.axhline(0, color="white", lw=1, linestyle="--", alpha=0.6)
    if col == 0: ax2.set_ylabel("Residual (Actual − Pred)", fontsize=7)
    ax2.set_xlabel("Predicted MPG", fontsize=7)
    ax2.set_title(f"RMSE = {r['RMSE']:.4f}", fontsize=8, color=SUBTEXT)
    ax2.grid(True, alpha=0.25)

    # Error Distribution
    ax3 = fig2.add_subplot(gs2[2, col])
    ax3.hist(errors, bins=45, color=c, alpha=0.85, edgecolor="none", density=True)
    ax3.axvline(0, color="white", lw=1.2, linestyle="--")
    ax3.axvline(errors.mean(), color="#FFD700", lw=1.0, linestyle=":", label=f"mean={errors.mean():.2f}")
    if col == 0: ax3.set_ylabel("Density", fontsize=7)
    ax3.set_xlabel("Error (MPG)", fontsize=7)
    ax3.set_title(f"MAE = {r['MAE']:.4f}  |  std = {errors.std():.2f}", fontsize=8, color=SUBTEXT)
    ax3.legend(fontsize=6.5, facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT)
    ax3.grid(True, alpha=0.25)

for row_i, lbl in enumerate(["Actual vs Predicted", "Residuals", "Error Distribution"]):
    fig2.text(0.005, 0.855 - row_i*0.30, lbl, fontsize=9, color=ACCENT,
              fontweight="bold", rotation=90, va="center")

fig2.savefig("../docs/model_grids.png", dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(fig2)
print("  Saved model_grids.png")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 3 — Metrics Dashboard + Accuracy Zones + CDF
# ═══════════════════════════════════════════════════════════════════════════════
print("Building Figure 3: metrics + CDF...")
fig3 = plt.figure(figsize=(20, 11), facecolor=BG)
fig3.suptitle("Model Performance Summary", fontsize=14, fontweight="bold",
              color=TEXT, y=0.995)
gs3 = gridspec.GridSpec(2, 4, figure=fig3, hspace=0.5, wspace=0.4,
                        top=0.94, bottom=0.07, left=0.07, right=0.97)

names   = MODEL_ORDER
bar_col = [COLORS[n] for n in names]

def hbar(ax, values, label, xlim=None):
    y_pos = range(len(names))
    bars  = ax.barh(y_pos, values, color=bar_col, height=0.55)
    ax.set_yticks(y_pos); ax.set_yticklabels(names, fontsize=8)
    ax.set_xlabel(label, fontsize=8)
    ax.set_title(label, fontsize=10, fontweight="bold", color=ACCENT)
    if xlim: ax.set_xlim(*xlim)
    span = (ax.get_xlim()[1] - ax.get_xlim()[0])
    for bar, val in zip(bars, values):
        ax.text(bar.get_width() + span*0.01,
                bar.get_y() + bar.get_height()/2,
                f"{val:.4f}", va="center", fontsize=7.5, color=TEXT)
    ax.grid(True, axis="x", alpha=0.25); ax.invert_yaxis()

hbar(fig3.add_subplot(gs3[0,0]), [results[n]["R2"]   for n in names], "R²  (higher = better)",  (0.78, 1.01))
hbar(fig3.add_subplot(gs3[0,1]), [results[n]["MAE"]  for n in names], "MAE  (lower = better)")
hbar(fig3.add_subplot(gs3[0,2]), [results[n]["RMSE"] for n in names], "RMSE  (lower = better)")

# Error box plot
ax_box = fig3.add_subplot(gs3[0,3])
box_data = [results[n]["errors"] for n in names]
bp = ax_box.boxplot(box_data, patch_artist=True, vert=True,
                    medianprops=dict(color="white", lw=2),
                    whiskerprops=dict(color=SUBTEXT), capprops=dict(color=SUBTEXT),
                    flierprops=dict(marker=".", markersize=1.5, color=SUBTEXT, alpha=0.3))
for patch, col in zip(bp["boxes"], bar_col):
    patch.set_facecolor(col); patch.set_alpha(0.75)
ax_box.set_xticks(range(1, len(names)+1))
ax_box.set_xticklabels([n.replace(" ","\n") for n in names], fontsize=6.5)
ax_box.axhline(0, color="white", lw=0.8, linestyle="--", alpha=0.5)
ax_box.set_ylabel("Error (MPG)", fontsize=8)
ax_box.set_title("Error Spread\n(narrower + centred = better)", fontsize=9,
                 fontweight="bold", color=ACCENT)
ax_box.set_ylim(-20, 20); ax_box.grid(True, axis="y", alpha=0.25)

# Accuracy zones
ax_zone = fig3.add_subplot(gs3[1,:2])
x = np.arange(len(names)); w = 0.25
thresholds = [1.0, 2.0, 5.0]
zone_colors = [ACCENT, "#4C78A8", "#F58518"]
for i, (thr, zc) in enumerate(zip(thresholds, zone_colors)):
    vals = [np.mean(np.abs(results[n]["errors"]) <= thr) * 100 for n in names]
    bars = ax_zone.bar(x + (i-1)*w, vals, w, label=f"Within ±{int(thr)} MPG",
                       color=zc, alpha=0.88)
    for bar, val in zip(bars, vals):
        ax_zone.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.8,
                     f"{val:.0f}%", ha="center", va="bottom", fontsize=6.5, color=TEXT)
ax_zone.set_xticks(x); ax_zone.set_xticklabels(names, fontsize=8, rotation=10, ha="right")
ax_zone.set_ylabel("% of test predictions", fontsize=8)
ax_zone.set_ylim(0, 113)
ax_zone.set_title("Prediction Accuracy Zones — what % of predictions are within tolerance",
                  fontsize=10, fontweight="bold", color=ACCENT)
ax_zone.legend(fontsize=8, facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT, loc="lower right")
ax_zone.grid(True, axis="y", alpha=0.25)

# CDF overlay
ax_cdf = fig3.add_subplot(gs3[1,2:])
x_range = np.linspace(0, 15, 600)
for name in names:
    ae = np.abs(results[name]["errors"])
    cdf = np.array([np.mean(ae <= x)*100 for x in x_range])
    ax_cdf.plot(x_range, cdf, color=COLORS[name], lw=2.2,
                label=f"{name}  (R²={results[name]['R2']:.3f})")
ax_cdf.axhline(90, color="white", lw=0.7, linestyle=":", alpha=0.5)
ax_cdf.axhline(95, color="white", lw=0.7, linestyle=":", alpha=0.5)
ax_cdf.text(14.5, 91, "90 %", color=SUBTEXT, fontsize=7, ha="right")
ax_cdf.text(14.5, 96, "95 %", color=SUBTEXT, fontsize=7, ha="right")
ax_cdf.set_xlabel("Absolute Error Threshold (MPG)", fontsize=8)
ax_cdf.set_ylabel("% of predictions within threshold", fontsize=8)
ax_cdf.set_title("Cumulative Error Curve\n(left & up = better — reaches 90% faster)",
                 fontsize=10, fontweight="bold", color=ACCENT)
ax_cdf.legend(fontsize=8, facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT, loc="lower right")
ax_cdf.grid(True, alpha=0.25); ax_cdf.set_xlim(0,15); ax_cdf.set_ylim(0,101)

fig3.savefig("../docs/model_metrics.png", dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(fig3)
print("  Saved model_metrics.png")

print("\nDone! 3 image files saved in project folder:")
print("  model_internals.png  — Decision tree structure, RF importance, NN training curve,")
print("                          KNN elbow, LR coefficients")
print("  model_grids.png      — Actual vs Pred / Residuals / Error dist per model")
print("  model_metrics.png    — R²/MAE/RMSE bars, accuracy zones, cumulative error curve")
