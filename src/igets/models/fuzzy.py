"""Knowledge-driven model: fuzzy logic (workflow step 5, right-hand side of the 'two models' slide).

Each evidence layer becomes a 0-1 *membership* ("how much does this cell look like ore-related
evidence?") through a logistic function. The geologist chooses the DIRECTION (e.g. closer to a fault
is better) and the approximate threshold; the inflection point is set at a data percentile so the same
rules transfer to a new licence with different units or survey levels (Yousefi & Carranza 2015).

Memberships are combined per mineral-system component, then across components with the fuzzy
GAMMA operator:  mu = (fuzzy algebraic sum)^gamma * (fuzzy algebraic product)^(1-gamma)
  gamma = 0 -> pure product (very strict AND), gamma = 1 -> pure sum (lenient OR).
No training labels are needed, so it works where there are few known deposits.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def logistic_membership(x: np.ndarray, direction: str, inflection_pct: float, slope_pct: float,
                        mask: np.ndarray | None = None) -> np.ndarray:
    """Logistic membership in percentile space (robust to units and outliers).
    If `mask` is given, percentiles are computed only over those cells (e.g. cells with soil samples)."""
    x = np.asarray(x, float)
    if mask is not None:
        x = np.where(mask, x, np.nan)
    ranks = pd.Series(x).rank(pct=True).to_numpy() * 100
    s = 1.0 / (1.0 + np.exp(-(ranks - inflection_pct) / slope_pct))
    return 1.0 - s if direction == "decreasing" else s


def fuzzy_or(*ms):
    return np.maximum.reduce(ms)


def fuzzy_and(*ms):
    return np.minimum.reduce(ms)


def fuzzy_gamma(ms: list[np.ndarray], gamma: float) -> np.ndarray:
    M = np.vstack(ms)
    alg_sum = 1.0 - np.prod(1.0 - M, axis=0)
    alg_prod = np.prod(M, axis=0)
    return alg_sum ** gamma * alg_prod ** (1.0 - gamma)


def fuzzy_model(feats: pd.DataFrame, cfg: dict) -> tuple[np.ndarray, pd.DataFrame]:
    fz = cfg["fuzzy"]
    cov = feats["geochem_coverage"].to_numpy() == 1
    geochem = {c for c in feats.columns if c.endswith("_z")}
    m = {name: logistic_membership(feats[name].to_numpy(), *params, mask=cov if name in geochem else None)
         for name, params in fz["memberships"].items() if name in feats.columns}

    pathway = fuzzy_or(m["dist_fault"], m["dist_intersection"])
    trap = feats["host_membership"].to_numpy(float)
    # alteration: magnetite destruction AND potassic gain are both expected; use the mean of the two OR's
    alteration = 0.5 * (fuzzy_or(m["mag_residual"], m["tilt"]) + fuzzy_or(m["k_th_ratio"], m["k_residual"]))
    if {"au_z", "as_z", "sb_z"} <= set(m):
        leakage = fuzzy_or(m["au_z"], 0.5 * (m["as_z"] + m["sb_z"]))
    else:  # real data: whichever pathfinders exist (e.g. As, Hg) — the strongest counts
        leakage = fuzzy_or(*[m[c] for c in m if c in geochem])
    # sampled but no anomaly -> weak negative evidence only (blind deposits leak little): floor of 0.2
    # no soil samples        -> we genuinely don't know: neutral 0.5, not 'barren'
    leakage = np.where(cov, 0.2 + 0.8 * np.nan_to_num(leakage), 0.5)

    comps = pd.DataFrame({"pathway": pathway, "trap": trap, "alteration": alteration, "leakage": leakage})
    score = fuzzy_gamma([comps[c].to_numpy() for c in comps.columns], fz["gamma"])
    return score, comps
