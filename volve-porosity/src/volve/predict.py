"""Phase 6: field-wide prediction, uncertainty and extrapolation flags.

* Ensemble: B models, each trained on a bootstrap sample of *wells* (not rows), so the
  spread reflects "what if we had drilled a different set of wells".
* For every trace, porosity is averaged over the samples between top and base Hugin.
* P10/P90 of the ensemble's map values give the uncertainty (P90 - P10 width).
* Extrapolation: share of samples whose features fall outside the training P1-P99 range,
  and distance to the nearest well at reservoir level.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import clone


def bootstrap_ensemble(table: pd.DataFrame, est, feats, label="PHIE", n: int = 20, seed: int = 0):
    rng = np.random.default_rng(seed)
    wells = table["well"].unique()
    models = []
    for b in range(n):
        pick = rng.choice(wells, size=len(wells), replace=True)
        boot = pd.concat([table[table["well"] == w] for w in pick], ignore_index=True)
        m = clone(est)
        if hasattr(m, "random_state"):
            m.set_params(random_state=seed + b)
        models.append(m.fit(boot[feats].to_numpy(), boot[label].to_numpy()))
    return models


def predict_maps(attrs: dict[str, np.ndarray], top_t, base_t, samples, models, feats, train_table: pd.DataFrame,
                 chunk: int = 16) -> dict[str, np.ndarray]:
    """Predict every sample inside the Hugin, chunked by inline to limit memory."""
    n_il, n_xl, _ = next(iter(attrs.values())).shape
    B = len(models)
    member_maps = np.full((B, n_il, n_xl), np.nan, np.float32)
    extrap = np.full((n_il, n_xl), np.nan, np.float32)
    lo = train_table[feats].quantile(0.01).to_numpy()
    hi = train_table[feats].quantile(0.99).to_numpy()
    for a in range(0, n_il, chunk):
        b = min(a + chunk, n_il)
        T = samples[None, None, :]
        mask = (T >= top_t[a:b, :, None]) & (T <= base_t[a:b, :, None])
        if not mask.any():
            continue
        thick = np.maximum(base_t[a:b, :, None] - top_t[a:b, :, None], 1e-3)
        cols = []
        for f in feats:
            if f == "rel_pos":
                cols.append(((T - top_t[a:b, :, None]) / thick)[mask])
            else:
                cols.append(attrs[f][a:b][mask])
        X = np.column_stack(cols)
        out = (X < lo) | (X > hi)
        trace_id = np.broadcast_to(np.arange((b - a) * n_xl).reshape(b - a, n_xl, 1), mask.shape)[mask]
        counts = np.bincount(trace_id, minlength=(b - a) * n_xl)
        has = counts > 0
        ex = np.bincount(trace_id, out.any(1).astype(float), minlength=(b - a) * n_xl)
        extrap[a:b] = np.where(has, ex / np.maximum(counts, 1), np.nan).reshape(b - a, n_xl)
        for m_i, m in enumerate(models):
            p = m.predict(X)
            s = np.bincount(trace_id, p, minlength=(b - a) * n_xl)
            member_maps[m_i, a:b] = np.where(has, s / np.maximum(counts, 1), np.nan).reshape(b - a, n_xl)
    return {
        "phi_mean": np.nanmean(member_maps, 0),
        "phi_p10": np.nanpercentile(member_maps, 10, 0),
        "phi_p90": np.nanpercentile(member_maps, 90, 0),
        "phi_width": np.nanpercentile(member_maps, 90, 0) - np.nanpercentile(member_maps, 10, 0),
        "extrapolation": extrap,
    }


def distance_to_wells(cube, well_xy: np.ndarray) -> np.ndarray:
    I, J = np.meshgrid(cube.ilines, cube.xlines, indexing="ij")
    X, Y = cube.transform.to_xy(I, J)
    d = np.min(np.hypot(X[..., None] - well_xy[:, 0], Y[..., None] - well_xy[:, 1]), axis=-1)
    return d


def rank_sweet_spots(maps: dict, cube, n: int = 3, min_cells: int = 20, max_width=None, max_extrap: float = 0.2):
    """Connected high-porosity, low-uncertainty zones: top 10 % porosity where width is in the
    lower half and extrapolation is low. Returns a table ranked by mean porosity."""
    from scipy import ndimage

    phi, w, ex = maps["phi_mean"], maps["phi_width"], maps["extrapolation"]
    max_width = np.nanpercentile(w, 50) if max_width is None else max_width
    good = (phi >= np.nanpercentile(phi, 90)) & (w <= max_width) & (np.nan_to_num(ex, nan=1) <= max_extrap)
    lab, k = ndimage.label(good)
    rows = []
    for z in range(1, k + 1):
        cells = lab == z
        if cells.sum() < min_cells:
            continue
        ii, jj = np.nonzero(cells)
        x, y = cube.transform.to_xy(cube.ilines[ii].mean(), cube.xlines[jj].mean())
        rows.append({"zone": z, "cells": int(cells.sum()), "phi_mean": float(np.nanmean(phi[cells])),
                     "p10_p90_width": float(np.nanmean(w[cells])), "il": float(cube.ilines[ii].mean()),
                     "xl": float(cube.xlines[jj].mean()), "x": float(x), "y": float(y)})
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df = df.sort_values("phi_mean", ascending=False).head(n).reset_index(drop=True)
    df.index = df.index + 1
    df.index.name = "rank"
    return df


def blind_coverage(table: pd.DataFrame, est, feats, oof_pred: np.ndarray, label="PHIE", n: int = 10,
                   seed: int = 0) -> pd.DataFrame:
    """Is the P10-P90 band honest? For each blind well, build the ensemble WITHOUT that well and
    count how many of its samples fall inside P10-P90. A calibrated band covers ~80 %.

    * ensemble only: spread of bootstrap models (model uncertainty)
    * ensemble + residual: also adds the scatter left after fitting, estimated from the
      blind-well residuals of the OTHER wells (so the held-out well is never used).
    """
    z = 1.2816  # P90 of a standard normal
    rows = []
    for w in table["well"].unique():
        other = (table["well"] != w).to_numpy()
        tr, te = table[other], table[~other]
        ens = bootstrap_ensemble(tr, est, feats, label, n, seed)
        P = np.stack([m.predict(te[feats].to_numpy()) for m in ens])
        p10, p90 = np.percentile(P, [10, 90], axis=0)
        s_res = np.std(tr[label].to_numpy() - oof_pred[other])
        sd = np.sqrt(((p90 - p10) / (2 * z)) ** 2 + s_res ** 2)
        mu = P.mean(0)
        y = te[label].to_numpy()
        rows.append({"well": w, "n": len(te),
                     "coverage_ensemble_only": float(np.mean((y >= p10) & (y <= p90))),
                     "coverage_ensemble_plus_residual": float(np.mean(np.abs(y - mu) <= z * sd)),
                     "width_ensemble_only_pu": float(np.mean(p90 - p10) * 100),
                     "width_total_pu": float(np.mean(2 * z * sd) * 100)})
    return pd.DataFrame(rows)


def map_residual_sd(oof: pd.DataFrame, pred_col: str, label="PHIE") -> float:
    """Map-level error term: spread of each blind well's *interval-average* error. Errors are
    correlated along a well, so averaging over the interval does not shrink them much."""
    e = (oof[pred_col] - oof[label]).groupby(oof["well"]).mean()
    return float(np.sqrt(np.mean(e ** 2)))
