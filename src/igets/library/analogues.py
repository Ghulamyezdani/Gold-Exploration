"""Analogue-driven approach: compare every cell with the Library's empirical deposit-type models.

In the company's full system the type models come from 10,000+ extracted reports (cluster statistics).
Here they are coded from published deposit-model descriptions (Hedenquist et al. 2000; Sillitoe 2010;
Cox & Singer 1986) as EXPECTED evidence memberships (0-1) for the same seven evidence dimensions
that are computed for every cell. They are deliberately coarse and are listed openly below so a
geologist can challenge them.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from ..models.fuzzy import fuzzy_or, logistic_membership

DIMENSIONS = ["near_structure", "volcanic_host", "mag_low", "mag_high", "k_alteration",
              "au_leakage", "as_sb_leakage"]

# expected evidence for each deposit type (rows) on each dimension (columns)
TYPE_MODELS = pd.DataFrame(
    {
        #                 struct volc  magLo magHi K-alt Au   As/Sb
        "LS_epithermal":  [0.9, 0.9, 0.8, 0.1, 0.8, 0.8, 0.7],   # adularia-sericite, magnetite destroyed
        "HS_epithermal":  [0.7, 0.9, 0.8, 0.1, 0.2, 0.6, 0.6],   # advanced argillic: K leached
        "porphyry_Cu_Au": [0.5, 0.4, 0.2, 0.8, 0.8, 0.4, 0.3],   # magnetite-rich potassic core
        "orogenic":       [0.9, 0.3, 0.5, 0.3, 0.5, 0.6, 0.7],   # shear zones, As-rich
        "carlin":         [0.7, 0.05, 0.4, 0.1, 0.2, 0.5, 0.9],  # carbonate host, As-Sb-Hg
    },
    index=DIMENSIONS,
).T

DEPTH_WINDOW_M = {  # typical depth range of ore below present surface (order of magnitude, for planning)
    "LS_epithermal": (0, 500), "HS_epithermal": (0, 500), "porphyry_Cu_Au": (200, 1500),
    "orogenic": (0, 1000), "carlin": (0, 800),
}


def load_library() -> pd.DataFrame:
    return pd.read_csv(Path(__file__).with_name("deposits.csv"))


def cell_evidence(feats: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    mp = cfg["fuzzy"]["memberships"]
    cov = feats["geochem_coverage"].to_numpy() == 1
    m = lambda c: np.nan_to_num(logistic_membership(feats[c].to_numpy(), *mp[c],
                                                    mask=cov if c in ("au_z", "as_z", "sb_z") else None))
    mag_low = fuzzy_or(m("mag_residual"), m("tilt"))
    ev = pd.DataFrame({
        "near_structure": fuzzy_or(m("dist_fault"), m("dist_intersection")),
        "volcanic_host": feats["unit"].isin(["andesite", "tuff", "rhyolite"]).astype(float).to_numpy(),
        "mag_low": mag_low,
        "mag_high": logistic_membership(feats["mag_residual"].to_numpy(), "increasing", 80, 8),
        "k_alteration": fuzzy_or(m("k_th_ratio"), m("k_residual")),
        "au_leakage": np.where(cov, 0.2 + 0.8 * m("au_z"), 0.5),
        "as_sb_leakage": np.where(cov, 0.2 + 0.8 * 0.5 * (m("as_z") + m("sb_z")), 0.5),
    })
    return ev


def similarity(ev: pd.DataFrame) -> pd.DataFrame:
    """1 - RMS difference between the cell's evidence and each type model (1 = identical)."""
    out = {}
    E = ev[DIMENSIONS].to_numpy()
    for t, row in TYPE_MODELS.iterrows():
        out[t] = 1.0 - np.sqrt(np.mean((E - row.to_numpy()) ** 2, axis=1))
    return pd.DataFrame(out)


def analogue_model(feats: pd.DataFrame, cfg: dict) -> tuple[np.ndarray, pd.DataFrame]:
    ev = cell_evidence(feats, cfg)
    sim = similarity(ev)
    target = cfg["deposit_type"]
    # score: similarity to the target type, penalised if another type fits clearly better
    best_other = sim.drop(columns=target).max(axis=1)
    score = sim[target] - 0.5 * np.clip(best_other - sim[target], 0, None)
    return score.to_numpy().copy(), pd.concat([ev, sim.add_prefix("sim_")], axis=1)


def nearest_analogues(best_type: str, host_unit: str, k: int = 3) -> list[str]:
    lib = load_library()
    host_class = "volcanic" if host_unit in ("andesite", "tuff", "rhyolite") else host_unit
    cand = lib[lib["deposit_type"] == best_type].copy()
    cand["match"] = (cand["host_class"] == host_class).astype(int)
    cand = cand.sort_values("match", ascending=False)
    return [f"{r.name} ({r.country})" for r in cand.head(k).itertuples()]
