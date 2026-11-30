"""Leakage-safe preprocessing and feature engineering.

Everything that *learns* from data (the PE imputer, the scaler) is fitted only
on the training wells of each fold, because it lives inside a scikit-learn
Pipeline. Depth-window features are computed within each well, from log values
only (never from facies labels), so they cannot leak the target.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.ensemble import RandomForestRegressor

from . import config as C

PE_PREDICTORS = ["GR", "ILD_log10", "DeltaPHI", "PHIND", "NM_M", "RELPOS"]


class PEImputer(BaseEstimator, TransformerMixin):
    """Fill missing photoelectric-effect (PE) values with a regression model.

    PE is missing for two complete wells (ALEXANDER D, KIMZEY A), so a
    column mean would erase its signal. A random forest learns PE from the
    other logs on the training wells and predicts it where it is missing.
    """

    def __init__(self, n_estimators: int = 100, random_state: int = C.RANDOM_STATE):
        self.n_estimators = n_estimators
        self.random_state = random_state

    def fit(self, X: pd.DataFrame, y=None):
        known = X[X["PE"].notna()]
        self.model_ = RandomForestRegressor(
            n_estimators=self.n_estimators, min_samples_leaf=3,
            n_jobs=-1, random_state=self.random_state,
        ).fit(known[PE_PREDICTORS], known["PE"])
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        X = X.copy()
        miss = X["PE"].isna()
        X["PE_imputed"] = miss.astype(int)
        if miss.any():
            X.loc[miss, "PE"] = self.model_.predict(X.loc[miss, PE_PREDICTORS])
        return X


class WellLogFeatures(BaseEstimator, TransformerMixin):
    """Engineer depth-context features within each well.

    For each log: first derivative with depth, centred rolling mean / std over
    several windows, and values of the samples above and below (lags). These
    give the classifier the vertical context a geologist uses when reading a
    log ("GR is rising upward into a shale"). Also adds a few petrophysical
    ratios. Returns a purely numeric frame.
    """

    def __init__(self, windows=(3, 7), lags=(1,), use_formation: bool = False,
                 well_norm: bool = True, ratios: bool = True):
        self.windows = windows
        self.lags = lags
        self.use_formation = use_formation
        self.well_norm = well_norm
        self.ratios = ratios

    def fit(self, X, y=None):
        self.fitted_ = True
        if self.use_formation:
            self.formations_ = sorted(X["Formation"].unique())
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        out = {}
        for c in C.LOGS + C.GEO:
            out[c] = X[c].to_numpy()
        if "PE_imputed" in X:
            out["PE_imputed"] = X["PE_imputed"].to_numpy()

        # petrophysical combinations
        if self.ratios:
            out["GR_x_PE"] = (X["GR"] * X["PE"]).to_numpy()
            out["ILD_over_PHI"] = (X["ILD_log10"] / (X["PHIND"].abs() + 1)).to_numpy()

        g = X.groupby(C.WELL_COL, sort=False)
        for c in C.LOGS:
            s = g[c]
            out[f"{c}_grad"] = (s.diff().fillna(0) - s.diff(-1).fillna(0)).to_numpy() / 2
            for w in self.windows:
                out[f"{c}_mean{w}"] = s.transform(
                    lambda v: v.rolling(w, center=True, min_periods=1).mean()).to_numpy()
                out[f"{c}_std{w}"] = s.transform(
                    lambda v: v.rolling(w, center=True, min_periods=1).std().fillna(0)).to_numpy()
            for k in self.lags:
                out[f"{c}_up{k}"] = s.shift(k).fillna(X[c]).to_numpy()
                out[f"{c}_dn{k}"] = s.shift(-k).fillna(X[c]).to_numpy()
            # position of the sample relative to the whole well (z-score per well)
            if self.well_norm:
                out[f"{c}_wellz"] = s.transform(lambda v: (v - v.mean()) / (v.std() + 1e-9)).to_numpy()

        if self.use_formation:
            for f in self.formations_:
                out[f"FM_{f}"] = (X["Formation"] == f).astype(int).to_numpy()

        F = pd.DataFrame(out, index=X.index)
        self.feature_names_ = list(F.columns)
        return F

    def get_feature_names_out(self, input_features=None):
        return np.asarray(self.feature_names_)


class RawFeatures(BaseEstimator, TransformerMixin):
    """Baseline: only the 7 original numeric inputs (5 logs + 2 geologic)."""

    def fit(self, X, y=None):
        self.fitted_ = True
        return self

    def transform(self, X):
        cols = C.LOGS + C.GEO + (["PE_imputed"] if "PE_imputed" in X else [])
        self.feature_names_ = cols
        return X[cols].copy()

    def get_feature_names_out(self, input_features=None):
        return np.asarray(self.feature_names_)
