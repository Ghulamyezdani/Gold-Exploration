"""Data-driven model: Random Forest / Gradient Boosting on labelled cells (workflow step 5).

Key points
* Positive labels  = cells near historical workings.
* Negative labels  = unlabelled cells far (> 2 km) from any working  ("positive-unlabelled" framing:
                     we never really know a cell is barren, we only know nobody found anything there).
* Validation       = spatial block cross-validation (GroupKFold on 5 km blocks). A random split puts
                     neighbouring, near-identical cells in train and test and inflates the score.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import GroupKFold, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def make_models(seed: int = 0) -> dict:
    return {
        "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced", C=0.3)),
        "random_forest": RandomForestClassifier(n_estimators=400, min_samples_leaf=3, max_features="sqrt",
                                                class_weight="balanced_subsample", n_jobs=-1, random_state=seed),
        "extra_trees": ExtraTreesClassifier(n_estimators=400, min_samples_leaf=3, class_weight="balanced",
                                            n_jobs=-1, random_state=seed),
        "lightgbm": LGBMClassifier(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=10,
                                   subsample=0.8, subsample_freq=1, colsample_bytree=0.8, reg_lambda=1.0,
                                   class_weight="balanced", random_state=seed, verbose=-1),
    }


def training_set(feats: pd.DataFrame, labels: np.ndarray, dist_to_positive: np.ndarray,
                 neg_min_dist: float, seed: int = 0, neg_ratio: int = 10) -> np.ndarray:
    """Indices of training cells: all positives + random negatives far from positives."""
    rng = np.random.default_rng(seed)
    valid = feats["valid"].to_numpy() == 1
    pos = np.flatnonzero((labels == 1) & valid)
    neg_pool = np.flatnonzero((labels == 0) & valid & (dist_to_positive > neg_min_dist))
    n_neg = min(len(neg_pool), neg_ratio * len(pos))
    neg = rng.choice(neg_pool, n_neg, replace=False)
    return np.sort(np.concatenate([pos, neg]))


def cross_validate(model_fn, Xtr, ytr, groups, n_splits=5, spatial=True, seed=0) -> dict:
    if spatial:
        splits = GroupKFold(n_splits=n_splits).split(Xtr, ytr, groups)
    else:
        splits = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed).split(Xtr, ytr)
    oof = np.full(len(ytr), np.nan)
    aucs = []
    for tr, te in splits:
        if ytr[te].sum() == 0 or ytr[te].sum() == len(te):
            continue
        m = model_fn()
        m.fit(Xtr[tr], ytr[tr])
        p = m.predict_proba(Xtr[te])[:, 1]
        oof[te] = p
        aucs.append(roc_auc_score(ytr[te], p))
    ok = ~np.isnan(oof)
    return {"auc_mean": float(np.mean(aucs)), "auc_std": float(np.std(aucs)),
            "auc_oof": float(roc_auc_score(ytr[ok], oof[ok])),
            "pr_auc_oof": float(average_precision_score(ytr[ok], oof[ok])), "n_folds": len(aucs)}


def compare_models(Xtr, ytr, groups, seed=0) -> pd.DataFrame:
    rows = []
    for name in make_models(seed):
        fn = lambda name=name: make_models(seed)[name]
        sp = cross_validate(fn, Xtr, ytr, groups, spatial=True, seed=seed)
        rd = cross_validate(fn, Xtr, ytr, groups, spatial=False, seed=seed)
        rows.append({"model": name, "spatial_auc": sp["auc_oof"], "spatial_auc_std": sp["auc_std"],
                     "spatial_pr_auc": sp["pr_auc_oof"], "random_auc": rd["auc_oof"],
                     "optimism": rd["auc_oof"] - sp["auc_oof"]})
    return pd.DataFrame(rows).sort_values("spatial_auc", ascending=False).reset_index(drop=True)


def fit_predict_bootstrap(name, Xtr, ytr, Xall, n_boot=20, seed=0):
    """Bagged ensemble -> mean probability and spread (model uncertainty) for every cell."""
    rng = np.random.default_rng(seed)
    preds = []
    pos, neg = np.flatnonzero(ytr == 1), np.flatnonzero(ytr == 0)
    for b in range(n_boot):
        idx = np.concatenate([rng.choice(pos, len(pos)), rng.choice(neg, len(neg))])
        m = make_models(seed + b)[name]
        m.fit(Xtr[idx], ytr[idx])
        preds.append(m.predict_proba(Xall)[:, 1])
    P = np.vstack(preds)
    final = make_models(seed)[name].fit(Xtr, ytr)
    return P.mean(0), P.std(0), final


def shap_values(model, X: np.ndarray) -> np.ndarray:
    """Per-cell SHAP contributions (positive class) for tree models."""
    import shap
    explainer = shap.TreeExplainer(model)
    sv = explainer.shap_values(X)
    if isinstance(sv, list):
        sv = sv[1]
    sv = np.asarray(sv)
    if sv.ndim == 3:
        sv = sv[:, :, 1]
    return sv
