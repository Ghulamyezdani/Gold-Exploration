"""Demo app:  streamlit run app/streamlit_app.py
Pick a blind well and see predicted vs actual porosity; browse the maps and scores.
Reads the files written by scripts/run_pipeline.py (default: outputs/synthetic)."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
runs = sorted(p.name for p in (ROOT / "outputs").iterdir() if (p / "results.json").exists())
st.set_page_config(page_title="Volve porosity", layout="wide")
st.title("Porosity from seismic: blind-well validation and maps")
run = st.sidebar.selectbox("Run", runs)
out = ROOT / "outputs" / run
res = json.loads((out / "results.json").read_text())
if run == "synthetic":
    st.info("These results come from a SYNTHETIC Volve-like field, used to test the workflow. They are not real Volve results.")

oof = pd.read_csv(out / "blind_well_predictions.csv")
summ = pd.read_csv(out / "cv_summary.csv", index_col=0)
models = [c for c in oof.columns if c not in ("well", "twt", "md", "PHIE", "PHI_TRUE")]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Wells used", len(res["wells_used"]))
c2.metric("Mean tie correlation", f"{res['tie_corr_mean']:.2f}")
best = res["best_model"]
c3.metric(f"Blind-well RMSE ({best})", f"{summ.loc[best, 'rmse_mean_pu']:.2f} p.u.")
c4.metric("Baseline RMSE", f"{summ.loc['Baseline: linear on rel. AI', 'rmse_mean_pu']:.2f} p.u.")

tab1, tab2, tab3 = st.tabs(["Blind wells", "Maps", "Scores"])
with tab1:
    well = st.selectbox("Blind well", oof["well"].unique())
    chosen = st.multiselect("Models", models, default=[models[0], best])
    d = oof[oof["well"] == well].sort_values("twt")
    fig, ax = plt.subplots(figsize=(4, 6))
    ax.plot(d["PHIE"], d["twt"], color="black", lw=2, label="PHIE from logs (upscaled)")
    for m in chosen:
        ax.plot(d[m], d["twt"], lw=1.3, label=m)
    ax.invert_yaxis()
    ax.set_xlabel("PHIE (v/v)")
    ax.set_ylabel("TWT (ms)")
    ax.legend(fontsize=7)
    a, b = st.columns([1, 1])
    a.pyplot(fig)
    m = pd.read_csv(out / "cv_metrics_per_well.csv")
    b.dataframe(m[m["blind_well"] == well].set_index("model")[["rmse_pu", "r2", "corr", "n"]].round(3))
with tab2:
    figs = out / "figures"
    names = {"Predicted porosity": "map_porosity.png", "Total uncertainty (P90-P10)": "map_uncertainty_total.png",
             "Model uncertainty (ensemble)": "map_uncertainty.png", "Extrapolation": "map_extrapolation.png",
             "True porosity (synthetic only)": "map_truth.png", "Top Hugin": "map_top_hugin.png"}
    pick = st.radio("Map", [k for k, v in names.items() if (figs / v).exists()], horizontal=True)
    st.image(str(figs / names[pick]), width=650)
    sp = out / "sweet_spots.csv"
    if sp.exists():
        st.subheader("Ranked sweet spots (high porosity, low uncertainty, no extrapolation)")
        st.dataframe(pd.read_csv(sp).round(3))
with tab3:
    st.dataframe(summ.round(3))
    st.caption("rmse in porosity units (%). r2 inside one well is harsh; r2_pooled scores all blind predictions together.")
    st.image(str(out / "figures" / "cv_rmse_by_model.png"), width=650)
    st.image(str(out / "figures" / "importance.png"), width=550)
