"""Weights of Evidence (Bonham-Carter 1994) on binary evidence layers.

For an evidence pattern B and deposits D:
  W+ = ln[ P(B|D) / P(B|~D) ]     W- = ln[ P(~B|D) / P(~B|~D) ]     C = W+ - W-  (contrast)
  Studentised C = C / sqrt(1/n(B,D) + 1/n(B,~D) + 1/n(~B,D) + 1/n(~B,~D))  (> ~2 means significant)
Used here as a transparent statistical check of which evidence layers really associate with gold.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def weights(evidence: np.ndarray, deposits: np.ndarray) -> dict:
    B = evidence.astype(bool)
    D = deposits.astype(bool)
    n = {k: max(v, 0.5) for k, v in {
        "BD": np.sum(B & D), "BnD": np.sum(B & ~D), "nBD": np.sum(~B & D), "nBnD": np.sum(~B & ~D)}.items()}
    wp = np.log((n["BD"] / (n["BD"] + n["nBD"])) / (n["BnD"] / (n["BnD"] + n["nBnD"])))
    wm = np.log((n["nBD"] / (n["BD"] + n["nBD"])) / (n["nBnD"] / (n["BnD"] + n["nBnD"])))
    c = wp - wm
    s = np.sqrt(sum(1.0 / v for v in n.values()))
    return {"W+": wp, "W-": wm, "C": c, "stud_C": c / s, "area_pct": 100 * B.mean(),
            "deposit_pct": 100 * (B & D).sum() / max(D.sum(), 1)}


def wofe_table(feats: pd.DataFrame, labels: np.ndarray) -> pd.DataFrame:
    """Binary patterns using simple, explainable thresholds."""
    q = lambda c, f: feats[c].quantile(f)
    patterns = {
        "within 500 m of a fault": feats["dist_fault"] < 500,
        "within 1 km of a fault intersection": feats["dist_intersection"] < 1000,
        "favourable host (andesite/tuff)": feats["host_membership"] >= 0.9,
        "magnetic low (residual < 20th pct)": feats["mag_residual"] < q("mag_residual", 0.2),
        "K/Th high (> 80th pct)": feats["k_th_ratio"] > q("k_th_ratio", 0.8),
    }
    for el, name in [("au", "Au"), ("as", "As"), ("sb", "Sb"), ("hg", "Hg")]:
        if f"{el}_z" in feats.columns:
            patterns[f"soil {name} anomaly (z > 2)"] = feats[f"{el}_z"] > 2
    rows = [{"evidence": k, **weights(v.to_numpy(), labels)} for k, v in patterns.items()]
    return pd.DataFrame(rows).round(3)
