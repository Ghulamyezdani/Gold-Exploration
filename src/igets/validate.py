"""Validation (workflow step 6): success-rate curves, hide-and-rediscover, independent drill check."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.metrics import roc_auc_score


def pct_rank(score: np.ndarray, valid: np.ndarray) -> np.ndarray:
    r = np.full(len(score), np.nan)
    r[valid] = pd.Series(score[valid]).rank(pct=True).to_numpy()
    return r


def success_rate(score: np.ndarray, positives: np.ndarray, valid: np.ndarray):
    """Fraction of positives captured vs fraction of licence area, scanning from the highest score."""
    s, p = score[valid], positives[valid].astype(bool)
    order = np.argsort(-s)
    area = np.arange(1, len(s) + 1) / len(s)
    captured = np.cumsum(p[order]) / max(p.sum(), 1)
    return area, captured


def captured_at(area, captured, frac):
    return float(captured[np.searchsorted(area, frac)])


def auc_vs_background(score, labels, neg_mask, valid):
    m = valid & ((labels == 1) | neg_mask)
    return float(roc_auc_score(labels[m], score[m]))


def in_top(score, valid, idx, frac):
    thr = np.nanquantile(score[valid], 1 - frac)
    return score[idx] >= thr


def hide_and_rediscover(feats, X, labels, workings_xy, grid, retrain_fn, other_scores: dict,
                        valid, frac=0.10, eps=2500.0):
    """Hide one district of historical workings at a time, retrain the ML model without it, and ask
    whether the hidden district still lands in the top `frac` of the licence area.

    Fuzzy and analogue scores never see labels, so for them the test is simply whether each district
    lands in the top `frac`.
    """
    clusters = DBSCAN(eps=eps, min_samples=1).fit_predict(workings_xy)
    cell_of_work = grid.cell_index(workings_xy[:, 0], workings_xy[:, 1])
    rows = []
    for c in np.unique(clusters):
        hidden_cells = np.unique(cell_of_work[(clusters == c) & (cell_of_work >= 0)])
        if len(hidden_cells) == 0:
            continue
        lab = labels.copy()
        cx, cy = workings_xy[clusters == c].mean(0)
        near = np.hypot(feats["x"] - cx, feats["y"] - cy).to_numpy() < 1500
        lab[near] = 0  # district becomes unknown ground
        ml_score = retrain_fn(lab)
        row = {"district": int(c), "n_workings": int((clusters == c).sum()), "x": cx, "y": cy,
               "ml": bool(in_top(ml_score, valid, hidden_cells, frac).any())}
        for name, s in other_scores.items():
            row[name] = bool(in_top(s, valid, hidden_cells, frac).any())
        rows.append(row)
    return pd.DataFrame(rows)


def blind_deposit_check(score_dict: dict, truth: pd.DataFrame, grid, valid, frac=0.10) -> pd.DataFrame:
    """SYNTHETIC ONLY: blind deposits (no workings, weak soil signal) were never used anywhere.
    How many of them fall in the top `frac` area of each map?"""
    blind = truth[truth["blind"]]
    idx = grid.cell_index(blind["x"].to_numpy(), blind["y"].to_numpy())
    out = {}
    for name, s in score_dict.items():
        # a deposit counts as found if any cell within 250 m (3x3 neighbourhood) is in the top area
        thr = np.nanquantile(s[valid], 1 - frac)
        S = s.reshape(grid.shape)
        found = 0
        for i in idx:
            r, c = divmod(i, grid.nx)
            win = S[max(r - 1, 0):r + 2, max(c - 1, 0):c + 2]
            found += int(np.any(win >= thr))
        out[name] = found / max(len(idx), 1)
    return pd.DataFrame({"method": list(out), "blind_found_top10pct": list(out.values()),
                         "n_blind": len(idx)})


def drill_check(score, valid, collars: pd.DataFrame, grid, good_gpt=1.0) -> dict:
    """Independent check with drill holes (never used as features or labels)."""
    idx = grid.cell_index(collars["x"].to_numpy(), collars["y"].to_numpy())
    ok = idx >= 0
    r = pct_rank(score, valid)[idx[ok]]
    good = collars["best_au_gpt"].to_numpy()[ok] >= good_gpt
    return {"n_holes": int(ok.sum()), "n_good_holes": int(good.sum()),
            "mean_pct_rank_good": float(np.nanmean(r[good])) if good.any() else np.nan,
            "mean_pct_rank_poor": float(np.nanmean(r[~good])) if (~good).any() else np.nan,
            "good_holes_in_top20pct": float(np.nanmean(r[good] >= 0.8)) if good.any() else np.nan}
