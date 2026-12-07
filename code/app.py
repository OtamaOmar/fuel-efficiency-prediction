import warnings
warnings.filterwarnings("ignore")

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.linear_model import LinearRegression
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# ── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Fuel Efficiency Predictor",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CUSTOM CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    [data-testid="stSidebar"] { background-color: #1a1a2e; }
    [data-testid="stSidebar"] * { color: white !important; }
    [data-testid="stSidebar"] hr { border-color: #555 !important; }
    .block-container { padding-top: 1.5rem; }
    .predict-card {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        border-radius: 16px; padding: 2.5rem; text-align: center;
        color: white; margin: 0.5rem 0;
    }
    .predict-val { font-size: 4rem; font-weight: 900; line-height: 1.1; }
    .predict-lbl { font-size: 1.1rem; opacity: 0.85; margin-top: 0.4rem; }
    .dist-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid #00C9A7; border-radius: 12px;
        padding: 1.2rem 1.5rem; margin: 0.4rem 0; color: white;
    }
    .dist-row { display: flex; justify-content: space-between; align-items: center; padding: 0.3rem 0; }
    .dist-label { font-size: 0.95rem; opacity: 0.75; }
    .dist-value { font-size: 1.4rem; font-weight: 700; color: #00C9A7; }
</style>
""", unsafe_allow_html=True)

# ── CONSTANTS ────────────────────────────────────────────────────────────────
FILES = [
    "../data/20tstcar-2021-03-02.xlsx",
    "../data/22-testcar-2023-06-13.xlsx",
    "../data/23-testcar-2024-05-17_0.xlsx",
    "../data/24-testcar-2025-05.xlsx",
    "../data/25-testcar-2026-01-21.xlsx",
    "../data/26-testcar-2026-01-21.xlsx",
]
COLS_LOAD = [
    "Represented Test Veh Make", "Represented Test Veh Model", "Model Year",
    "Rated Horsepower", "# of Cylinders and Rotors", "# of Gears",
    "Equivalent Test Weight (lbs.)", "RND_ADJ_FE", "Test Fuel Type Description",
    "Test Veh Displacement (L)", "Test Procedure Description", "FE_UNIT",
]
RENAME = {
    "Represented Test Veh Make":     "car_make",
    "Model Year":                    "year",
    "Rated Horsepower":              "rated_horsepower",
    "# of Cylinders and Rotors":     "cylinders_rotors",
    "# of Gears":                    "gears",
    "Equivalent Test Weight (lbs.)": "equivalent_test_weight_lbs",
    "RND_ADJ_FE":                    "fuel_efficiency",
    "Test Fuel Type Description":    "fuel_type",
    "Test Veh Displacement (L)":     "engine_size_l",
    "Test Procedure Description":    "driving_cycle",
    "FE_UNIT":                       "fe_unit",
}
CAT_COLS  = ["car_make", "fuel_type", "driving_cycle", "fe_unit"]
FEAT_TREE = [
    "car_make", "year", "rated_horsepower", "cylinders_rotors", "gears",
    "equivalent_test_weight_lbs", "fuel_type", "engine_size_l", "driving_cycle", "fe_unit",
]
IQR_COLS = ["fuel_efficiency", "rated_horsepower", "equivalent_test_weight_lbs", "engine_size_l"]


# ── DATA LOADING & PREPROCESSING ─────────────────────────────────────────────
@st.cache_data
def load_data():
    frames = [pd.read_excel(f, usecols=COLS_LOAD) for f in FILES]
    df = pd.concat(frames, ignore_index=True).rename(columns=RENAME)
    df = df.drop(columns=["Represented Test Veh Model"]).dropna().reset_index(drop=True)
    for col in IQR_COLS:
        Q1, Q3 = df[col].quantile(0.25), df[col].quantile(0.75)
        IQR = Q3 - Q1
        lo  = max(Q1 - 1.5 * IQR, 0.1) if col == "fuel_efficiency" else Q1 - 1.5 * IQR
        hi  = Q3 + 1.5 * IQR
        df  = df[df[col].between(lo, hi)]
    return df.reset_index(drop=True)


# ── MODEL TRAINING ────────────────────────────────────────────────────────────
@st.cache_resource
def train_models(_df):
    y = _df["fuel_efficiency"]

    # tree group: LabelEncoder, no scaling
    df_t = _df.copy()
    le_map = {}
    for col in CAT_COLS:
        le = LabelEncoder()
        df_t[col] = le.fit_transform(df_t[col].astype(str))
        le_map[col] = le
    X_t = df_t[FEAT_TREE]
    Xtr_t, Xte_t, ytr, yte = train_test_split(X_t, y, test_size=0.2, random_state=42)

    # linear/KNN group: get_dummies + StandardScaler
    X_d = pd.get_dummies(_df.drop(columns=["fuel_efficiency"]),
                         columns=CAT_COLS, drop_first=True)
    dum_cols = X_d.columns.tolist()
    Xtr_d, Xte_d, ytr_d, yte_d = train_test_split(X_d, y, test_size=0.2, random_state=42)
    sc = StandardScaler()
    Xtr_sc = sc.fit_transform(Xtr_d)
    Xte_sc = sc.transform(Xte_d)

    specs = [
        ("Random Forest",     RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1),
         "tree",   Xtr_t, Xte_t, ytr,   yte),
        ("Decision Tree",     DecisionTreeRegressor(random_state=42),
         "tree",   Xtr_t, Xte_t, ytr,   yte),
        ("KNN",               KNeighborsRegressor(n_neighbors=10, n_jobs=-1),
         "linear", Xtr_sc, Xte_sc, ytr_d, yte_d),
           ("Neural Network",    MLPRegressor(hidden_layer_sizes=(64, 32),
                                        activation="relu",
                                        max_iter=1000,
                                        random_state=42),
            "linear", Xtr_sc, Xte_sc, ytr_d, yte_d),
        ("Linear Regression", LinearRegression(),
         "linear", Xtr_sc, Xte_sc, ytr_d, yte_d),
    ]
    result = {}
    for name, mdl, kind, Xtr, Xte, ytr_i, yte_i in specs:
        mdl.fit(Xtr, ytr_i)
        p = mdl.predict(Xte)
        result[name] = {
            "model": mdl, "type": kind,
            "le_map": le_map, "scaler": sc, "dum_cols": dum_cols,
            "MAE":  round(mean_absolute_error(yte_i, p), 4),
            "RMSE": round(np.sqrt(mean_squared_error(yte_i, p)), 4),
            "R²":   round(r2_score(yte_i, p), 4),
        }
    return result


# ── PREDICTION HELPER ─────────────────────────────────────────────────────────
def predict_mpg(row_dict, info):
    if info["type"] == "tree":
        row = {}
        for col in FEAT_TREE:
            if col in info["le_map"]:
                try:
                    row[col] = info["le_map"][col].transform([str(row_dict[col])])[0]
                except ValueError:
                    row[col] = 0
            else:
                row[col] = row_dict[col]
        return float(info["model"].predict(pd.DataFrame([row])[FEAT_TREE])[0])
    else:
        X = np.zeros((1, len(info["dum_cols"])))
        idx = {c: i for i, c in enumerate(info["dum_cols"])}
        for col in ["year", "rated_horsepower", "cylinders_rotors",
                    "gears", "equivalent_test_weight_lbs", "engine_size_l"]:
            if col in idx:
                X[0, idx[col]] = row_dict[col]
        for cat in CAT_COLS:
            key = f"{cat}_{row_dict[cat]}"
            if key in idx:
                X[0, idx[key]] = 1
        return float(info["model"].predict(info["scaler"].transform(X))[0])


# ── LOAD DATA & MODELS ────────────────────────────────────────────────────────
with st.spinner("Loading dataset and training models — first run may take ~30 s…"):
    df_model = load_data()
    models   = train_models(df_model)


# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🚗 FuelML")
    st.markdown("---")
    page = st.radio("", [
        "🏠  Home",
        "📊  Data Explorer",
        "🏆  Model Comparison",
        "🔮  Live Prediction",
    ], label_visibility="collapsed")
    st.markdown("---")
    st.caption("EPA Test Car Dataset")
    st.caption(f"📅 Years: 2021 – 2026")
    st.caption(f"📄 Records after cleaning: {len(df_model):,}")
    st.caption(f"🏷️ Car Makes: {df_model['car_make'].nunique()}")
    st.caption(f"🤖 Models trained: {len(models)}")


# ═════════════════════════════════════════════════════════════════════════════
# 🏠 HOME
# ═════════════════════════════════════════════════════════════════════════════
if page == "🏠  Home":
    st.title("🚗 Fuel Efficiency Predictor")
    st.markdown("*Predict vehicle MPG from EPA test car data (2021–2026) using Machine Learning.*")
    st.markdown("---")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Records",  f"{len(df_model):,}")
    c2.metric("Car Makes",      f"{df_model['car_make'].nunique()}")
    c3.metric("Average MPG",    f"{df_model['fuel_efficiency'].mean():.1f}")
    c4.metric("Best Model R²",  f"{max(v['R²'] for v in models.values()):.4f}")

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 MPG Distribution")
        fig, ax = plt.subplots(figsize=(6, 3))
        ax.hist(df_model["fuel_efficiency"], bins=40, color="#4c78a8", edgecolor="white")
        ax.set_xlabel("Fuel Efficiency (MPG)")
        ax.set_ylabel("Count")
        ax.set_title("Distribution of Fuel Efficiency")
        st.pyplot(fig)
        plt.close(fig)

    with col2:
        st.subheader("🏎️ Top Car Makes")
        top_makes = df_model["car_make"].value_counts().head(10).sort_values()
        fig2, ax2 = plt.subplots(figsize=(6, 3))
        top_makes.plot(kind="barh", ax=ax2, color="#f58518")
        ax2.set_xlabel("Number of Records")
        ax2.set_title("Top 10 Car Makes")
        st.pyplot(fig2)
        plt.close(fig2)

    st.markdown("---")
    st.subheader("🤖 Model Summary")
    smry = pd.DataFrame([
        {"Model": k, "MAE": v["MAE"], "RMSE": v["RMSE"], "R²": v["R²"]}
        for k, v in models.items()
    ]).sort_values("R²", ascending=False).reset_index(drop=True)
    smry.index = range(1, len(smry) + 1)
    st.dataframe(smry, use_container_width=True)


# ═════════════════════════════════════════════════════════════════════════════
# 📊 DATA EXPLORER
# ═════════════════════════════════════════════════════════════════════════════
elif page == "📊  Data Explorer":
    st.title("📊 Data Explorer")
    st.markdown("---")

    with st.expander("🔍 Filter Dataset", expanded=False):
        f1, f2, f3 = st.columns(3)
        makes    = f1.multiselect("Car Make", sorted(df_model["car_make"].unique()))
        years    = f2.multiselect("Year",     sorted(df_model["year"].unique()))
        mpg_min  = float(df_model["fuel_efficiency"].min())
        mpg_max  = float(df_model["fuel_efficiency"].max())
        mpg_r    = f3.slider("MPG Range", mpg_min, mpg_max, (mpg_min, mpg_max))

    dv = df_model.copy()
    if makes: dv = dv[dv["car_make"].isin(makes)]
    if years: dv = dv[dv["year"].isin(years)]
    dv = dv[dv["fuel_efficiency"].between(*mpg_r)]

    st.subheader(f"Dataset Preview — {len(dv):,} rows")
    st.dataframe(dv.head(200), use_container_width=True)
    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Feature Distribution")
        feat = st.selectbox("Select feature",
                            [c for c in df_model.columns if c != "fuel_efficiency"])
        fig, ax = plt.subplots(figsize=(6, 3))
        if df_model[feat].dtype == object:
            df_model[feat].value_counts().head(15).sort_values().plot(
                kind="barh", ax=ax, color="#4c78a8")
            ax.set_xlabel("Count")
        else:
            ax.hist(df_model[feat], bins=30, color="#4c78a8", edgecolor="white")
            ax.set_xlabel(feat)
        ax.set_title(f"Distribution of {feat}")
        st.pyplot(fig)
        plt.close(fig)

    with col2:
        st.subheader("Average MPG by Category")
        grp = st.selectbox("Group by",
                           ["driving_cycle", "fuel_type", "year", "fe_unit", "car_make"])
        avg_data = df_model.groupby(grp)["fuel_efficiency"].mean().sort_values()
        if len(avg_data) > 20:
            avg_data = avg_data.tail(20)
        fig2, ax2 = plt.subplots(figsize=(6, 3))
        avg_data.plot(kind="barh", ax=ax2, color="#f58518")
        ax2.set_xlabel("Average MPG")
        ax2.set_title(f"Average MPG by {grp}")
        st.pyplot(fig2)
        plt.close(fig2)

    st.markdown("---")
    st.subheader("Feature Correlation Heatmap")
    fig3, ax3 = plt.subplots(figsize=(10, 6))
    sns.heatmap(df_model.corr(numeric_only=True), annot=True, fmt=".2f",
                cmap="coolwarm", ax=ax3, linewidths=0.5)
    ax3.set_title("Feature Correlation Matrix")
    st.pyplot(fig3)
    plt.close(fig3)

    st.markdown("---")
    st.subheader("Summary Statistics")
    st.dataframe(df_model.describe().round(3), use_container_width=True)


# ═════════════════════════════════════════════════════════════════════════════
# 🏆 MODEL COMPARISON
# ═════════════════════════════════════════════════════════════════════════════
elif page == "🏆  Model Comparison":
    st.title("🏆 Model Comparison")
    st.markdown("---")

    df_res = pd.DataFrame([
        {"Model": k, "MAE": v["MAE"], "RMSE": v["RMSE"], "R²": v["R²"]}
        for k, v in models.items()
    ]).sort_values("R²", ascending=False).reset_index(drop=True)
    df_res.index = range(1, len(df_res) + 1)

    st.subheader("Ranked Results")
    st.dataframe(
        df_res.style
              .background_gradient(subset=["R²"],        cmap="Greens")
              .background_gradient(subset=["MAE","RMSE"], cmap="Reds_r"),
        use_container_width=True,
    )

    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    for ax_col, metric, color, asc in [
        (col1, "R²",   "#4c78a8", False),
        (col2, "MAE",  "#f58518", True),
        (col3, "RMSE", "#e45756", True),
    ]:
        sdf = df_res.sort_values(metric, ascending=asc)
        fig, ax = plt.subplots(figsize=(5, 3))
        ax.barh(sdf["Model"], sdf[metric], color=color)
        ax.set_title(f"Models Ranked by {metric}")
        ax.set_xlabel(metric)
        ax.invert_yaxis()
        ax_col.pyplot(fig)
        plt.close(fig)

    st.markdown("---")
    best = df_res.iloc[0]
    st.success(
        f"🥇 **Best Model: {best['Model']}** "
        f"— R² = {best['R²']}  |  MAE = {best['MAE']}  |  RMSE = {best['RMSE']}"
    )


# ═════════════════════════════════════════════════════════════════════════════
# 🔮 LIVE PREDICTION
# ═════════════════════════════════════════════════════════════════════════════
elif page == "🔮  Live Prediction":
    st.title("🔮 Live MPG Prediction")
    st.markdown("Enter vehicle specifications to get a real-time fuel efficiency prediction.")
    st.markdown("---")

    col_form, col_res = st.columns([1, 1], gap="large")

    with col_form:
        st.subheader("Vehicle Specifications")
        model_choice = st.selectbox("🤖 Prediction Model", list(models.keys()))
        st.markdown("---")
        car_make  = st.selectbox("Car Make",           sorted(df_model["car_make"].unique()))
        year      = st.selectbox("Model Year",         sorted(df_model["year"].unique(), reverse=True))
        hp        = st.slider("Rated Horsepower",      1, 650, 250)
        cyls      = st.selectbox("Cylinders / Rotors", sorted(df_model["cylinders_rotors"].unique()))
        gears     = st.selectbox("Number of Gears",    sorted(df_model["gears"].unique()))
        weight    = st.slider("Test Weight (lbs)",     2375, 7313, 4000, step=125)
        fuel_type = st.selectbox("Fuel Type",          sorted(df_model["fuel_type"].unique()))
        engine    = st.number_input("Engine Size (L)", min_value=0.6, max_value=5.6,
                                    value=2.5, step=0.1, format="%.1f")
        drv_cycle = st.selectbox("Driving Cycle",      sorted(df_model["driving_cycle"].unique()))

        predict_btn = st.button("🔮 Predict MPG", use_container_width=True, type="primary")

    with col_res:
        st.subheader("Result")
        if predict_btn:
            row = {
                "car_make": car_make, "year": int(year),
                "rated_horsepower": int(hp), "cylinders_rotors": float(cyls),
                "gears": int(gears), "equivalent_test_weight_lbs": int(weight),
                "fuel_type": fuel_type, "engine_size_l": float(engine),
                "driving_cycle": drv_cycle, "fe_unit": "MPG",
            }
            pred = float(np.clip(predict_mpg(row, models[model_choice]), 1.0, 65.0))
            avg  = float(df_model["fuel_efficiency"].mean())

            st.markdown(f"""
            <div class="predict-card">
                <div class="predict-val">{pred:.1f}</div>
                <div class="predict-lbl">MPG &nbsp;·&nbsp; {model_choice}</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("")
            delta_str = f"{pred - avg:+.1f} MPG vs avg ({avg:.1f})"
            st.metric("Prediction vs Dataset Average", f"{pred:.1f} MPG", delta=delta_str)

            fig, ax = plt.subplots(figsize=(5, 2))
            colors_bar = ["#d3d3d3", "#11998e" if pred >= avg else "#e45756"]
            ax.barh(["Dataset Average", "Your Prediction"], [avg, pred], color=colors_bar)
            ax.set_xlim(0, 70)
            ax.set_xlabel("MPG")
            ax.set_title("Your Car vs Dataset Average")
            for i, v in enumerate([avg, pred]):
                ax.text(v + 0.5, i, f"{v:.1f}", va="center", fontweight="bold")
            st.pyplot(fig)
            plt.close(fig)

            with st.expander("📋 Input Summary"):
                st.json(row)

            with st.expander("📊 All Models Comparison for This Input"):
                preds_all = {
                    name: float(np.clip(predict_mpg(row, info), 1.0, 65.0))
                    for name, info in models.items()
                }
                df_preds = pd.DataFrame(
                    list(preds_all.items()), columns=["Model", "Predicted MPG"]
                ).sort_values("Predicted MPG", ascending=False).reset_index(drop=True)
                st.dataframe(df_preds, use_container_width=True)

            # ── Distance Calculator ───────────────────────────────────────
            st.markdown("---")
            st.subheader("⛽ Distance Calculator")
            st.markdown("How far can you go with your predicted MPG?")

            dc1, dc2 = st.columns(2)
            unit      = dc1.radio("Unit", ["Miles", "Kilometers"], horizontal=True)
            gallons   = dc2.number_input("Fuel in tank (gallons)", min_value=0.1,
                                          max_value=200.0, value=10.0, step=0.5)

            mpg_for_calc = pred
            if unit == "Kilometers":
                km_per_gallon = mpg_for_calc * 1.60934
                dist = km_per_gallon * gallons
                dist_label = "km"
                per_unit = f"{km_per_gallon:.1f} km/gallon"
            else:
                dist = mpg_for_calc * gallons
                dist_label = "miles"
                per_unit = f"{mpg_for_calc:.1f} miles/gallon"

            st.markdown(f"""
            <div class="dist-card">
                <div class="dist-row">
                    <span class="dist-label">Predicted MPG</span>
                    <span class="dist-value">{mpg_for_calc:.1f} MPG</span>
                </div>
                <div class="dist-row">
                    <span class="dist-label">Fuel</span>
                    <span class="dist-value">{gallons:.1f} gallons</span>
                </div>
                <div class="dist-row">
                    <span class="dist-label">Efficiency</span>
                    <span class="dist-value">{per_unit}</span>
                </div>
                <div class="dist-row" style="border-top:1px solid #00C9A7; margin-top:0.5rem; padding-top:0.8rem;">
                    <span class="dist-label" style="font-size:1.1rem;">Estimated Range</span>
                    <span class="dist-value" style="font-size:2rem;">{dist:,.0f} {dist_label}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # reverse: how much fuel needed for a target distance
            st.markdown("")
            target = st.number_input(f"Or: enter target distance ({dist_label})",
                                      min_value=1.0, value=100.0, step=10.0)
            if unit == "Kilometers":
                fuel_needed = target / km_per_gallon
            else:
                fuel_needed = target / mpg_for_calc
            st.info(f"To travel **{target:,.0f} {dist_label}** you need **{fuel_needed:.2f} gallons**.")

        else:
            st.info("👈 Fill in the vehicle specs on the left and click **Predict MPG**.")
            st.markdown("---")
            st.markdown("**How it works:**")
            st.markdown("- Select any trained model (Random Forest gives the highest accuracy)")
            st.markdown("- Fill in the vehicle specifications")
            st.markdown("- Click Predict MPG to see the result instantly")
            st.markdown("- Expand **All Models Comparison** to compare predictions across models")
