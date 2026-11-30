"""Well-based cross-validation, hyperparameter tuning and feature importance.

Why wells, not rows: neighbouring samples are 0.5 ft apart and almost
identical, so a random row split puts near-copies of each test sample in the
training set and inflates every score. Real use means predicting facies in a
*new* well, so every evaluation here holds out complete wells.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.inspection import permutation_importance
from sklearn.metrics import f1_score
from sklearn.pipeline import Pipeline
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold

from . import config as C
from .evaluate import scores
from .models import PARAM_SPACES, make_pipeline


def lowo_splits(df: pd.DataFrame):
    """Leave-one-well-out folds. The pseudo-well is always kept in training."""
    wells = df[C.WELL_COL].to_numpy()
    for w in sorted(set(wells) - {C.PSEUDO_WELL}):
        yield np.where(wells != w)[0], np.where(wells == w)[0]


def lowo_predict(pipe, df: pd.DataFrame) -> np.ndarray:
    """Out-of-fold predictions; pseudo-well rows are returned as 0 (unscored)."""
    y = df[C.TARGET].to_numpy()
    pred = np.zeros(len(df), dtype=int)
    for tr, te in lowo_splits(df):
        pred[te] = clone(pipe).fit(df.iloc[tr], y[tr]).predict(df.iloc[te])
    return pred


def scored_mask(df: pd.DataFrame) -> np.ndarray:
    return (df[C.WELL_COL] != C.PSEUDO_WELL).to_numpy()


def random_kfold_predict(pipe, df: pd.DataFrame, k: int = 5) -> np.ndarray:
    """Random stratified row split - shown ONLY to quantify leakage optimism.

    Depth-window features are built on complete wells first (they use logs,
    not labels), then rows are split at random. Neighbouring 0.5 ft samples
    therefore land on both sides of the split - which is exactly the leak.
    """
    y = df[C.TARGET].to_numpy()
    prep = clone(pipe[:2]).fit(df, y)          # PE imputer + depth features
    X = prep.transform(df)
    head = Pipeline(clone(pipe).steps[2:])      # (scaler +) classifier
    pred = np.zeros(len(df), dtype=int)
    for tr, te in StratifiedKFold(k, shuffle=True, random_state=C.RANDOM_STATE).split(X, y):
        pred[te] = clone(head).fit(X.iloc[tr], y[tr]).predict(X.iloc[te])
    return pred


def tune(name: str, df: pd.DataFrame, n_iter: int = 20, n_jobs: int = 2):
    """Randomized search scored by macro F1 on leave-one-well-out folds."""
    space = PARAM_SPACES[name]
    n_combos = int(np.prod([len(v) for v in space.values()]))
    search = RandomizedSearchCV(
        make_pipeline(name), space, n_iter=min(n_iter, n_combos),
        scoring="f1_macro", cv=list(lowo_splits(df)), n_jobs=n_jobs,
        random_state=C.RANDOM_STATE, refit=True, error_score="raise",
    )
    search.fit(df, df[C.TARGET].to_numpy())
    return search


def feature_group(name: str) -> str:
    """Map an engineered feature back to the log it was derived from."""
    if name in ("GR_x_PE", "ILD_over_PHI"):
        return "log ratios"
    if name.startswith("FM_"):
        return "Formation"
    for src in ["ILD_log10", "DeltaPHI", "PHIND", "GR", "PE", "NM_M", "RELPOS"]:
        if name.startswith(src):
            return src
    return name


def permutation_ranking(pipe, df: pd.DataFrame, n_repeats: int = 10) -> pd.DataFrame:
    """Permutation importance (drop in macro F1) of each individual feature."""
    prep, clf = pipe[:-1], pipe[-1]
    X = prep.transform(df)
    names = list(pipe.named_steps["features"].get_feature_names_out())
    r = permutation_importance(clf, X, df[C.TARGET].to_numpy(), scoring="f1_macro",
                               n_repeats=n_repeats, random_state=C.RANDOM_STATE, n_jobs=-1)
    out = pd.DataFrame({"feature": names, "importance": r.importances_mean,
                        "std": r.importances_std})
    out["source_log"] = out["feature"].map(feature_group)
    return out.sort_values("importance", ascending=False).reset_index(drop=True)


def grouped_permutation_importance(pipe, df: pd.DataFrame, n_repeats: int = 10) -> pd.DataFrame:
    """Shuffle ALL features derived from one log together (same row order).

    Each log has ~10 correlated derived features; shuffling one at a time
    understates importance because its siblings still carry the signal.
    """
    prep, clf = pipe[:-1], pipe[-1]
    X = np.asarray(prep.transform(df))
    y = df[C.TARGET].to_numpy()
    names = list(pipe.named_steps["features"].get_feature_names_out())
    groups = pd.Series(names).map(feature_group)
    as_df = lambda a: pd.DataFrame(a, columns=names)  # noqa: E731
    base = f1_score(y, clf.predict(as_df(X)), average="macro")
    rng = np.random.default_rng(C.RANDOM_STATE)
    rows = []
    for g in groups.unique():
        cols = np.where(groups == g)[0]
        drops = []
        for _ in range(n_repeats):
            Xp = X.copy()
            Xp[:, cols] = X[rng.permutation(len(X))][:, cols]
            drops.append(base - f1_score(y, clf.predict(as_df(Xp)), average="macro"))
        rows.append({"feature": g, "importance": np.mean(drops), "std": np.std(drops),
                     "n_features": len(cols)})
    return pd.DataFrame(rows).sort_values("importance", ascending=False).reset_index(drop=True)


def model_importance(pipe) -> pd.DataFrame | None:
    clf = pipe[-1]
    if not hasattr(clf, "feature_importances_"):
        return None
    names = list(pipe.named_steps["features"].get_feature_names_out())
    return (pd.DataFrame({"feature": names, "importance": clf.feature_importances_})
            .sort_values("importance", ascending=False).reset_index(drop=True))


def summarise(y_true, y_pred) -> dict:
    return {k: round(float(v), 4) for k, v in scores(y_true, y_pred).items()}
