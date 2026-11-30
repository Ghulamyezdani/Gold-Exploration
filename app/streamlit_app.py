"""IGETS explorer.  Run:  streamlit run app/streamlit_app.py
If no results exist yet (e.g. on Streamlit Community Cloud), the app runs the pipeline itself once."""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))  # works without 'pip install -e .' (needed online)
OUT = ROOT / "outputs" / "demo"
st.set_page_config(page_title="IGETS - Gold Targeting", layout="wide")


@st.cache_resource(show_spinner=False)
def ensure_results():
    if not (OUT / "metrics.json").exists():
        from igets.pipeline import run
        run("config/demo.yaml", root=str(ROOT), synthetic=True, quick=True)
    return True


with st.spinner("First start: generating the district and running all models (about 1 minute)..."):
    ensure_results()

metrics = json.load(open(OUT / "metrics.json"))
targets = pd.read_csv(OUT / "targets.csv")
cells = pd.read_csv(OUT / "cells.csv.gz")

st.title("Integrated Gold Exploration Targeting System")
st.caption("SYNTHETIC demo district - prototype of the workflow. Not real data.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("ML spatial-CV AUC", f"{metrics['auc']['ml']:.3f}")
c2.metric("Fuzzy AUC (no training)", f"{metrics['auc']['fuzzy']:.3f}")
c3.metric("Blind deposits found (top 10%)", f"{metrics['blind_deposits_top10pct']['combined']:.0%}")
c4.metric("Targets", metrics["n_targets"])

tab_map, tab_targets, tab_valid, tab_lib = st.tabs(["Map", "Targets", "Validation", "Library"])

with tab_map:
    layer = st.selectbox("Layer", ["prospectivity", "confidence", "rank_ml", "rank_fuzzy", "rank_analogue",
                                   "rtp", "tilt", "k_th_ratio", "au_z", "as_z", "dist_fault",
                                   "fz_pathway", "fz_trap", "fz_alteration", "fz_leakage"])
    nx = int(np.sqrt(len(cells)))
    arr = cells[layer].to_numpy(float).reshape(-1, nx)
    ext = [cells.x.min() / 1e3, cells.x.max() / 1e3, cells.y.min() / 1e3, cells.y.max() / 1e3]
    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(arr, extent=ext, cmap="inferno" if layer == "prospectivity" else "viridis")
    pos = cells[cells.label == 1]
    ax.scatter(pos.x / 1e3, pos.y / 1e3, s=6, c="red", label="labelled cells (workings)")
    ax.scatter(targets.x / 1e3, targets.y / 1e3, marker="o", s=60, facecolor="none", edgecolor="cyan")
    for r in targets.itertuples():
        ax.annotate(str(r.rank), (r.x / 1e3, r.y / 1e3), color="cyan", fontsize=8)
    ax.set_xlabel("Easting (km)"); ax.set_ylabel("Northing (km)")
    fig.colorbar(im, ax=ax); ax.legend(fontsize=7)
    st.pyplot(fig)

with tab_targets:
    st.dataframe(targets.drop(columns=["explanation"]), use_container_width=True)
    pick = st.selectbox("Target card", targets["rank"])
    t = targets[targets["rank"] == pick].iloc[0]
    st.subheader(f"Target {pick} - {t.confidence_class} confidence")
    a, b = st.columns(2)
    a.markdown(f"**Location:** {t.x} E, {t.y} N  \n**Area:** {t.area_km2} km2  \n**Status:** {t.status}  \n"
               f"**Host:** {t.host}")
    a.markdown(f"**Drill:** azimuth {t.drill_azimuth} deg, dip {t.drill_dip} deg  \n"
               f"**Structure:** strike {t.structure_strike}, dip {t.structure_dip}  \n"
               f"**Depth window:** {t.depth_window_m} m - {t.depth_basis}")
    b.markdown(f"**Scores (ML / fuzzy / analogue rank):** {t.ml_rank} / {t.fuzzy_rank} / {t.analogue_rank}  \n"
               f"**Mineral-system components:** pathway {t.pathway}, trap {t.trap}, "
               f"alteration {t.alteration}, leakage {t.leakage}  \n"
               f"**Key evidence:** {t.key_evidence}  \n**Deposit model:** {t.best_deposit_model}  \n"
               f"**Analogues:** {t.analogues}  \n**Red flags:** {t.red_flags}")
    st.info(t.explanation)

with tab_valid:
    st.dataframe(pd.DataFrame(metrics["cv"]), use_container_width=True)
    for f in ["04_spatial_vs_random_cv.png", "03_success_rate.png", "05_shap_importance.png"]:
        st.image(str(OUT / "figures" / f))
    st.json({k: metrics[k] for k in ["hide_and_rediscover_top10pct", "blind_deposits_top10pct",
                                     "workings_in_top10pct_area"]})
    st.dataframe(pd.read_csv(OUT / "wofe.csv"))

with tab_lib:
    from igets.library.analogues import TYPE_MODELS, load_library
    st.markdown("**Empirical deposit-type models** (expected evidence, 0-1)")
    st.dataframe(TYPE_MODELS)
    st.markdown("**Named deposits in the demo Library**")
    st.dataframe(load_library())
