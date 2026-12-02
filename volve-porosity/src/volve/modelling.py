"""Phase 5: models and blind-well (leave-one-well-out) validation.

Never split rows at random: neighbouring samples in a well are nearly identical, so a random
split leaks the answer. `random_kfold_scores` exists only to *show* how optimistic that is.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression, RidgeCV
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, GroupKFold, KFold, LeaveOneGroupOut
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASELINE = "Baseline: linear on rel. AI"


def make_models(features: list[str], seed: int = 0, tune: bool = False) -> dict[str, tuple[object, list[str]]]:
    """name -> (estimator, feature list). The baseline uses relative impedance only."""
    from xgboost import XGBRegressor

    xgb = XGBRegressor(n_estimators=300, learning_rate=0.03, max_depth=3, subsample=0.8,
                       colsample_bytree=0.8, min_child_weight=3, reg_lambda=1.0, random_state=seed, n_jobs=2)
    rf = RandomForestRegressor(n_estimators=400, min_samples_leaf=3, max_features=0.5, random_state=seed, n_jobs=-1)
    if tune:
        # Inner grouped CV: hyper-parameters are chosen without ever seeing the blind well.
        xgb = GroupedSearch(xgb, {"max_depth": [2, 3, 4], "n_estimators": [150, 400], "min_child_weight": [3, 8]})
        rf = GroupedSearch(rf, {"min_samples_leaf": [2, 5, 10], "max_features": [0.33, 0.66]})
    return {
        BASELINE: (LinearRegression(), ["rel_ai"]),
        "Ridge (all features)": (make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-3, 3, 13))), features),
        "Random Forest": (rf, features),
        "XGBoost": (xgb, features),
    }


class GroupedSearch:
    """GridSearchCV with GroupKFold over wells, used inside the outer blind-well loop (nested CV)."""

    def __init__(self, estimator, grid, n_splits: int = 4):
        self.estimator, self.grid, self.n_splits = estimator, grid, n_splits

    def fit(self, X, y, groups=None):
        n = min(self.n_splits, len(np.unique(groups)))
        gs = GridSearchCV(self.estimator, self.grid, cv=GroupKFold(n), scoring="neg_root_mean_squared_error", n_jobs=-1)
        gs.fit(X, y, groups=groups)
        self.best_params_, self.model_ = gs.best_params_, gs.best_estimator_
        return self

    def predict(self, X):
        return self.model_.predict(X)

    def get_params(self, deep=False):
        return {"estimator": self.estimator, "grid": self.grid, "n_splits": self.n_splits}

    def set_params(self, **p):
        for k, v in p.items():
            setattr(self, k, v)
        return self


def _fit(model, X, y, groups):
    if isinstance(model, GroupedSearch):
        return model.fit(X, y, groups=groups)
    return model.fit(X, y)


def well_metrics(y, p) -> dict:
    y, p = np.asarray(y), np.asarray(p)
    return {
        "rmse_pu": float(np.sqrt(mean_squared_error(y, p)) * 100),  # porosity units (%)
        "r2": float(r2_score(y, p)) if len(y) > 2 else np.nan,
        "corr": float(np.corrcoef(y, p)[0, 1]) if len(y) > 2 and np.std(p) > 0 else np.nan,
        "n": int(len(y)),
    }


def blind_well_cv(table: pd.DataFrame, models: dict, label: str = "PHIE") -> tuple[pd.DataFrame, pd.DataFrame]:
    """Leave-one-well-out. Returns (metrics per model x blind well, out-of-fold predictions)."""
    groups = table["well"].to_numpy()
    y = table[label].to_numpy()
    logo = LeaveOneGroupOut()
    metrics, oof = [], table[["well", "twt", "md", label]].copy()
    for name, (est, feats) in models.items():
        X = table[feats].to_numpy()
        pred = np.full(len(y), np.nan)
        for tr, te in logo.split(X, y, groups):
            m = _fit(clone(est) if not isinstance(est, GroupedSearch) else GroupedSearch(clone(est.estimator), est.grid), X[tr], y[tr], groups[tr])
            pred[te] = m.predict(X[te])
            metrics.append({"model": name, "blind_well": groups[te][0], **well_metrics(y[te], pred[te])})
        oof[name] = pred
    return pd.DataFrame(metrics), oof


def summarise(metrics: pd.DataFrame, oof: pd.DataFrame | None = None, label: str = "PHIE") -> pd.DataFrame:
    """Mean and worst-well scores per model (the guide: report the worst well, not just the best).

    R2 *inside* one well is harsh: porosity varies little within a well, so a small offset
    makes it negative. `r2_pooled` scores all blind-well predictions together, which also
    rewards getting the differences *between* wells right.
    """
    g = metrics.groupby("model")
    out = pd.DataFrame({
        "rmse_mean_pu": g["rmse_pu"].mean(),
        "rmse_worst_pu": g["rmse_pu"].max(),
        "r2_mean": g["r2"].mean(),
        "r2_worst": g["r2"].min(),
        "corr_mean": g["corr"].mean(),
        "worst_well": g.apply(lambda d: d.loc[d["rmse_pu"].idxmax(), "blind_well"], include_groups=False),
    })
    if oof is not None:
        y = oof[label].to_numpy()
        out["r2_pooled"] = [float(r2_score(y, oof[m])) for m in out.index]
        out["corr_pooled"] = [float(np.corrcoef(y, oof[m])[0, 1]) for m in out.index]
    return out.sort_values("rmse_mean_pu")


def random_kfold_scores(table: pd.DataFrame, models: dict, label: str = "PHIE", k: int = 5, seed: int = 0) -> pd.DataFrame:
    """The WRONG way (random rows): shown only to quantify the leakage."""
    y = table[label].to_numpy()
    rows = []
    for name, (est, feats) in models.items():
        if isinstance(est, GroupedSearch):
            est = est.estimator
        X = table[feats].to_numpy()
        pred = np.zeros(len(y))
        for tr, te in KFold(k, shuffle=True, random_state=seed).split(X):
            pred[te] = clone(est).fit(X[tr], y[tr]).predict(X[te])
        rows.append({"model": name, **well_metrics(y, pred)})
    return pd.DataFrame(rows).set_index("model")


def importance(table: pd.DataFrame, est, feats, label="PHIE", seed=0) -> pd.Series:
    """Permutation importance, computed on each blind well with a model that never saw it."""
    groups = table["well"].to_numpy()
    X, y = table[feats].to_numpy(), table[label].to_numpy()
    imp = np.zeros(len(feats))
    if isinstance(est, GroupedSearch):
        est = est.estimator
    for tr, te in LeaveOneGroupOut().split(X, y, groups):
        m = clone(est).fit(X[tr], y[tr])
        r = permutation_importance(m, X[te], y[te], n_repeats=10, random_state=seed, scoring="neg_root_mean_squared_error")
        imp += r.importances_mean * len(te)
    return pd.Series(imp / len(y) * 100, index=feats).sort_values(ascending=False)  # in p.u. of RMSE increase


def shap_values(table: pd.DataFrame, est, feats, label="PHIE"):
    """SHAP values of a model fitted on all wells (tree models only). None if shap is missing."""
    try:
        import shap
    except ImportError:
        return None
    if isinstance(est, GroupedSearch):
        est = est.estimator
    m = clone(est).fit(table[feats].to_numpy(), table[label].to_numpy())
    explainer = shap.TreeExplainer(m)
    return explainer.shap_values(table[feats].to_numpy())
